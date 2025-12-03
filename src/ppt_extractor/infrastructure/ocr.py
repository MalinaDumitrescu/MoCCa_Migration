import pytesseract
from PIL import Image

from ..config import settings

# Configure Tesseract path (we don't ship tesseract, we just point to it)
pytesseract.pytesseract.tesseract_cmd = settings.tesseract_path


def ocr_image(image_path: str) -> str:
    """
    Run Tesseract OCR on a local image file and return text.
    """
    try:
        img = Image.open(image_path)
        text = pytesseract.image_to_string(img, lang="eng")  # adjust language if needed
        return text.strip()
    except Exception as e:
        print(f"[OCR] Error processing {image_path}: {e}")
        return ""
