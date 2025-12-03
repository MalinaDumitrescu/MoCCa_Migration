import json
from typing import List

from openai import OpenAI, AzureOpenAI

from ..config import settings
from ..domain.models import SlideData, ProductRow


def _build_slides_text(slides: List[SlideData]) -> str:
    parts = []
    for s in slides:
        parts.append(f"--- SLIDE {s.slide_number} ---\n{s.text}")
    return "\n\n".join(parts)


PROMPT_TEMPLATE = """
You are a data extraction assistant for Bosch.

I will give you text extracted from a PowerPoint presentation.
The text may include descriptions for multiple products and projects.

Your task:
- Identify products and their attributes.
- Output data as rows for an Excel sheet with the columns:

  - ProductID (if present, else null)
  - ProductName (if present)
  - ProjectName (if present)
  - AttributeType (short name like Voltage, Power, Country, Segment, LifecycleStatus, ApplicationNote, etc.)
  - AttributeValue (the value as string)
  - SourceFile (use exactly: "{source_file}")
  - SlideNumber (if you can infer it from the markers like "--- SLIDE X ---", else null)

Rules:
- One row = one attribute for a product.
- If a product has multiple attributes, create multiple rows with the same ProductID/ProductName.
- If something is unknown, use null instead of guessing.
- Return ONLY valid JSON in the following format:

{{
  "rows": [
    {{
      "ProductID": "string or null",
      "ProductName": "string or null",
      "ProjectName": "string or null",
      "AttributeType": "string or null",
      "AttributeValue": "string or null",
      "SourceFile": "string",
      "SlideNumber": 3
    }}
  ]
}}

Text from slides:
----------
{slides_text}
----------
"""


def _get_client():
    """
    Returns an OpenAI client configured for either Azure or public OpenAI.
    """
    if settings.openai_api_type.lower() == "azure":
        return AzureOpenAI(
            api_key=settings.openai_api_key,
            azure_endpoint=settings.openai_api_base,
        )
    else:
        return OpenAI(api_key=settings.openai_api_key)


def extract_rows_from_slides(slides: List[SlideData], source_file: str) -> List[ProductRow]:
    """
    Calls the AI model and returns a list of ProductRow objects.
    """
    slides_text = _build_slides_text(slides)
    prompt = PROMPT_TEMPLATE.format(slides_text=slides_text, source_file=source_file)

    client = _get_client()

    # Using Responses API (newer style). If your environment only supports
    # chat.completions, you can adapt this to that API instead.
    response = client.responses.create(
        model=settings.openai_model,
        input=prompt,
        max_output_tokens=2048,
        temperature=0.1,
    )

    # Extract plain text from response
    try:
        result_text = response.output[0].content[0].text
    except Exception as e:
        print(f"[AI] Could not parse response structure: {e}")
        return []

    try:
        data = json.loads(result_text)
    except json.JSONDecodeError:
        print("[AI] Failed to parse JSON. Raw response was:")
        print(result_text)
        return []

    rows_json = data.get("rows", [])
    product_rows: List[ProductRow] = []

    for r in rows_json:
        product_rows.append(
            ProductRow(
                product_id=r.get("ProductID"),
                product_name=r.get("ProductName"),
                project_name=r.get("ProjectName"),
                attribute_type=r.get("AttributeType"),
                attribute_value=r.get("AttributeValue"),
                source_file=r.get("SourceFile", source_file),
                slide_number=r.get("SlideNumber"),
            )
        )

    return product_rows
