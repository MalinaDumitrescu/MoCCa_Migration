"""
OCR (Optical Character Recognition) utilities for the Bosch PPT Product Extractor.

This module provides a simple wrapper around Tesseract OCR via the pytesseract
library. It is responsible for extracting text from images embedded in PPT
slides—typically screenshots, diagrams, or images that contain written content.

The OCR output is later merged with slide text and sent to the AI model for
interpretation.

Notes
-----
- The application does not bundle Tesseract; it must be installed on the system.
- The Tesseract executable path is loaded from `settings.tesseract_path`.
- OCR quality depends on image sharpness and clarity.
"""

import pytesseract
from PIL import Image

from ..config import settings

# Configure Tesseract path based on environment settings.
# This project does not ship Tesseract; we only point pytesseract to an installed executable.
pytesseract.pytesseract.tesseract_cmd = settings.tesseract_path


def ocr_image(image_path: str) -> str:
    """
    Perform OCR on a given image file using Tesseract and return extracted text.

    Parameters
    ----------
    image_path : str
        Absolute or relative path to a local image file. Supported formats
        depend on Pillow (e.g., PNG, JPG).

    Returns
    -------
    str
        The extracted text as a clean, stripped string. Returns an empty string
        on failure or if no text is detected.

    Behavior
    --------
    - Opens the image with Pillow
    - Passes it through pytesseract using the English language model
    - Strips whitespace from the output
    - Logs an error message if OCR fails for any reason

    Notes
    -----
    - Language can be adjusted by modifying the `lang=` parameter.
    - OCR quality varies significantly depending on image quality.
    """
    try:
        img = Image.open(image_path)
        text = pytesseract.image_to_string(img, lang="eng")  # adjust language if needed
        return text.strip()
    except Exception as e:
        print(f"[OCR] Error processing {image_path}: {e}")
        return ""
