import os
import tempfile
from typing import List

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

from .ocr import ocr_image
from ..domain.models import SlideData


def read_slides_from_ppt(ppt_path: str) -> List[SlideData]:
    """
    Extract text from PPT slides, including:
      - Text from shapes
      - OCR from images

    Returns list of SlideData.
    """
    if not os.path.exists(ppt_path):
        print(f"[PPT] File not found: {ppt_path}")
        return []

    prs = Presentation(ppt_path)
    slides: List[SlideData] = []

    for i, slide in enumerate(prs.slides, start=1):
        text_chunks = []

        # 1) Text from shapes
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text:
                t = shape.text.strip()
                if t:
                    text_chunks.append(t)

        # 2) Text from images (OCR)
        for shape in slide.shapes:
            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                image = shape.image
                with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
                    tmp.write(image.blob)
                    tmp_path = tmp.name

                ocr_text = ocr_image(tmp_path)
                if ocr_text:
                    text_chunks.append(f"(From image) {ocr_text}")

                try:
                    os.remove(tmp_path)
                except OSError:
                    pass

        slides.append(
            SlideData(
                slide_number=i,
                text="\n".join(text_chunks),
            )
        )

    return slides
