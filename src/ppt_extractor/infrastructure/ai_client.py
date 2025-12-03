"""
AI client module for the Bosch PPT Product Extractor.

This module is responsible for:
- Building a prompt from extracted slide text
- Calling OpenAI / Azure OpenAI using the configured model
- Parsing the JSON response into domain-level ProductRow objects
- Normalizing and validating the "Category" field

It acts as the bridge between raw slide content (SlideData) and structured
product rows (ProductRow) used by the Excel writer.
"""

import json
from typing import List, Optional

from openai import OpenAI, AzureOpenAI

from ..config import settings
from ..domain.models import SlideData, ProductRow


def _build_slides_text(slides: List[SlideData]) -> str:
    """
    Build a formatted text representation of all slides for the prompt.

    Each slide is prefixed with a header line like:
        --- SLIDE 1 ---
        <text>

    Parameters
    ----------
    slides : List[SlideData]
        List of SlideData objects containing slide numbers and extracted text.

    Returns
    -------
    str
        A single string with all slides concatenated, ready to be inserted
        into the AI prompt.
    """
    parts = []
    for s in slides:
        parts.append(f"--- SLIDE {s.slide_number} ---\n{s.text}")
    return "\n\n".join(parts)


# Prompt template used to instruct the AI model how to structure the output.
# It defines the Excel columns, constraints, and the expected JSON format.
PROMPT_TEMPLATE = """
You are a data extraction assistant for Bosch.

I will give you text extracted from a PowerPoint presentation (slides with text and OCR from images).
The goal is to fill rows for an Excel table with the following columns:

- InternalProductname
- Marketing Name (from One pager)
- one-pager name
- Characteristics Name
- Display Name
- Description
- Category
- Value
- Unit
- Multiple values

Rules:
- One row corresponds to one characteristic or attribute of a product.
- "InternalProductname" is the internal Bosch product name (if available).
- "Marketing Name (from One pager)" is the external/marketing name from the one-pager.
- "one-pager name" is the title/name of the one-pager (if present).
- "Characteristics Name" is the technical or business name of the characteristic (e.g. "Voltage", "Power", "Operating temperature").
- "Display Name" is a user-facing label, often similar to "Characteristics Name", but can be more readable.
- "Description" is a short descriptive text explaining the characteristic or benefit.
- "Category" MUST be one of the following exact values (no others are allowed):
  - Customer Benefit
  - End Customer Benefit
  - Performance Characteristic
  - Attribute
  - USP
  - Long Description
  - Short Description
  - Technical Characteristic
- "Value" is the value of the characteristic (e.g. "400 V", "5 kW", "IP67").
- "Unit" is the measurement unit, if applicable (e.g. "V", "kW", "°C"). Leave null if no unit is relevant.
- "Multiple values" MUST ALWAYS be the string "No" for every row.
- If some fields are unknown or not clearly present, use null instead of inventing values.

You must return ONLY valid JSON in the following format:

{
  "rows": [
    {
      "InternalProductname": "string or null",
      "MarketingName": "string or null",
      "OnePagerName": "string or null",
      "CharacteristicsName": "string or null",
      "DisplayName": "string or null",
      "Description": "string or null",
      "Category": "one of the allowed category values or null",
      "Value": "string or null",
      "Unit": "string or null",
      "MultipleValues": "No",
      "SourceFile": "{source_file}",
      "SlideNumber": 3
    }
  ]
}

Text from slides:
----------
{slides_text}
----------
"""


def _get_client():
    """
    Create and return an OpenAI client based on the configured API type.

    The client can be:
    - AzureOpenAI, if `settings.openai_api_type` is "azure"
    - OpenAI, otherwise (public OpenAI API)

    Returns
    -------
    OpenAI | AzureOpenAI
        A configured client instance for calling the AI model.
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
    Call the AI model to extract structured ProductRow objects from slide text.

    This function:
    1. Builds a combined slide text representation for the prompt.
    2. Formats the PROMPT_TEMPLATE with the slide text and source file name.
    3. Calls the configured AI model using the Responses API.
    4. Parses the JSON response and converts it into ProductRow instances.
    5. Normalizes the "Category" field using ALLOWED_CATEGORIES.

    Parameters
    ----------
    slides : List[SlideData]
        List of slides (with text) extracted from a PPT/PPTX file.

    source_file : str
        The original filename of the PPT/PPTX file. Used for traceability
        and included in each returned ProductRow.

    Returns
    -------
    List[ProductRow]
        A list of ProductRow objects representing extracted product
        characteristics. Returns an empty list if parsing fails or if
        the model does not return any rows.

    Notes
    -----
    - The function prints diagnostic messages to stdout when the AI
      response cannot be parsed or is not valid JSON.
    - The model is expected to return a JSON object with a top-level
      "rows" key containing a list of row dictionaries.
    """
    slides_text = _build_slides_text(slides)
    prompt = PROMPT_TEMPLATE.format(slides_text=slides_text, source_file=source_file)

    client = _get_client()

    # Using Responses API (newer style). If your environment only supports
    # chat.completions, this call can be adapted accordingly.
    response = client.responses.create(
        model=settings.openai_model,
        input=prompt,
        max_output_tokens=2048,
        temperature=0.1,
    )

    # Extract plain text from response
    try:
        # Depending on the SDK version, you may need to adjust this indexing.
        result_text = response.output[0].content[0].text
    except Exception as e:
        print(f"[AI] Could not parse response structure: {e}")
        return []

    # Parse JSON payload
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
                internal_product_name=r.get("InternalProductname"),
                marketing_name=r.get("MarketingName"),
                one_pager_name=r.get("OnePagerName"),
                characteristics_name=r.get("CharacteristicsName"),
                display_name=r.get("DisplayName"),
                description=r.get("Description"),
                category=normalize_category(r.get("Category")),
                value=r.get("Value"),
                unit=r.get("Unit"),
                multiple_values=r.get("MultipleValues") or "No",
                source_file=r.get("SourceFile", source_file),
                slide_number=r.get("SlideNumber"),
            )
        )

    return product_rows


# Allowed category values and their canonical forms.
# The model may return variants like "performance characteristic" (lowercase),
# which are normalized to these exact strings.
ALLOWED_CATEGORIES = {
    "customer benefit": "Customer Benefit",
    "end customer benefit": "End Customer Benefit",
    "performance characteristic": "Performance Characteristic",
    "attribute": "Attribute",
    "usp": "USP",
    "long description": "Long Description",
    "short description": "Short Description",
    "technical characteristic": "Technical Characteristic",
}


def normalize_category(raw: Optional[str]) -> Optional[str]:
    """
    Normalize the raw category value returned by the AI model.

    The AI is instructed to use a fixed set of categories, but in practice
    it may vary in casing or spacing. This function:
    - Strips whitespace
    - Lowercases the value
    - Maps it to one of the allowed canonical categories, if possible

    Parameters
    ----------
    raw : Optional[str]
        Raw category string from the AI output.

    Returns
    -------
    Optional[str]
        Canonical category value (one of ALLOWED_CATEGORIES) if recognized,
        otherwise None.
    """
    if not raw:
        return None
    key = raw.strip().lower()
    return ALLOWED_CATEGORIES.get(key, None)
