from typing import List
from .models import SlideData, ProductRow
from ..infrastructure.ppt_reader import read_slides_from_ppt
from ..infrastructure.ai_client import extract_rows_from_slides
from ..infrastructure.excel_repository import ExcelRepository


def process_ppt_file(
    ppt_path: str,
    source_file: str,
    excel_repo: ExcelRepository,
) -> int:
    """
    High-level pipeline for one PPT:
    1. Read slides + OCR
    2. Call AI to get ProductRow list
    3. Append rows to Excel

    Returns number of rows appended.
    """
    slides: List[SlideData] = read_slides_from_ppt(ppt_path)
    if not slides:
        print(f"[Pipeline] No slides extracted for {source_file}")
        return 0

    rows: List[ProductRow] = extract_rows_from_slides(slides, source_file)
    if not rows:
        print(f"[Pipeline] AI returned no rows for {source_file}")
        return 0

    excel_repo.append_rows(rows)
    return len(rows)
