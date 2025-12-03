from ppt_extractor.infrastructure.ppt_reader import read_slides_from_ppt
import os


def test_read_slides_nonexistent():
    slides = read_slides_from_ppt("does_not_exist.pptx")
    assert slides == []
