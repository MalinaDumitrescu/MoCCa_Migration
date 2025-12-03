from ppt_extractor.infrastructure.ai_client import _build_slides_text
from ppt_extractor.domain.models import SlideData


def test_build_slides_text():
    slides = [
        SlideData(slide_number=1, text="Hello"),
        SlideData(slide_number=2, text="World"),
    ]
    text = _build_slides_text(slides)
    assert "--- SLIDE 1 ---" in text
    assert "Hello" in text
    assert "--- SLIDE 2 ---" in text
    assert "World" in text
