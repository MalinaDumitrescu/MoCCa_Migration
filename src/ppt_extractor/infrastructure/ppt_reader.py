"""
PPT reader module for the Bosch PPT Product Extractor.

This module is responsible for parsing PowerPoint (.ppt / .pptx) files
and extracting all textual content from each slide, including:

1. Text inside shapes (text boxes, placeholders, titles)
2. Text extracted via OCR from embedded images (pictures)

The result is returned as a list of SlideData objects, one per slide.
This combined slide text is later passed to the AI model.
"""

import os
import tempfile
from typing import List

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

from .ocr import ocr_image
from ..domain.models import SlideData


def read_slides_from_ppt(ppt_path: str) -> List[SlideData]:
    """
    Read and extract text content from a PowerPoint file (*.ppt or *.pptx).

    This function extracts:
        - Text from text shapes (placeholders, text boxes, titles)
        - OCR text from images (pictures embedded in slides)

    Each slide becomes a SlideData object containing:
        - slide_number (1-based index)
        - combined text from shapes and OCR

    Parameters
    ----------
    ppt_path : str
        Path to the PowerPoint file to process.

    Returns
    -------
    List[SlideData]
        A list of SlideData objects representing all slides in the PPT.
        Returns an empty list if the file does not exist or cannot be parsed.

    Behavior
    --------
    For each slide:
        1. Collect text from all shapes with a `.text` attribute.
        2. For every PICTURE shape:
            - Extract the raw image blob.
            - Save it temporarily to disk.
            - Run Tesseract OCR on the saved file.
            - Append the OCR text (prefixed with "(From image)") if present.
        3. Clean and concatenate text blocks into the slide's final text.

    Notes
    -----
    - Temporary image files are created for OCR and deleted afterward.
    - pptx library handles .pptx files natively; .ppt may require conversion.
    - OCR quality may vary depending on image sharpness.
    """
    if not os.path.exists(ppt_path):
        print(f"[PPT] File not found: {ppt_path}")
        return []

    prs = Presentation(ppt_path)
    slides: List[SlideData] = []

    for i, slide in enumerate(prs.slides, start=1):
        text_chunks = []

        # 1) Extract text from shapes
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text:
                t = shape.text.strip()
                if t:
                    text_chunks.append(t)

        # 2) Extract and OCR text from images
        for shape in slide.shapes:
            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                image = shape.image

                # Save embedded image to a temporary file
                with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
                    tmp.write(image.blob)
                    tmp_path = tmp.name

                # Run OCR
                ocr_text = ocr_image(tmp_path)
                if ocr_text:
                    text_chunks.append(f"(From image) {ocr_text}")

                # Clean up temp files
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass

        # Construct SlideData entry
        slides.append(
            SlideData(
                slide_number=i,
                text="\n".join(text_chunks),
            )
        )

    return slides
