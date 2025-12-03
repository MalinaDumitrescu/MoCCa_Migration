"""
Service layer for the Bosch PPT Product Extractor.

This module defines the high-level processing pipeline responsible for
extracting structured product information from a PowerPoint file.

The pipeline consists of three major steps:

1. Reading slides using the PPT reader (including OCR extraction)
2. Calling the AI client to interpret slide text and generate ProductRow objects
3. Writing the resulting rows to the Excel output file

The process is orchestrated by the `process_ppt_file` function, which is used
by both the FastAPI backend and the CLI interface.
"""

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
    Execute the full extraction pipeline for a single PowerPoint file.

    This function orchestrates the complete data extraction workflow:
    1. Reads all slides from the PPT/PPTX file (including OCR text extraction)
    2. Passes the extracted slide data to the AI model for interpretation
    3. Converts AI output into `ProductRow` objects
    4. Appends all extracted rows to the Excel output via the repository

    Parameters
    ----------
    ppt_path : str
        Absolute or relative path to the PowerPoint file (.ppt or .pptx).

    source_file : str
        File name of the PowerPoint file. This value is recorded in each
        `ProductRow` for traceability.

    excel_repo : ExcelRepository
        Repository responsible for writing structured rows into the
        output Excel file.

    Returns
    -------
    int
        Number of `ProductRow` entries appended to the Excel output file.
        Returns 0 if no slides were extracted or if the AI produced no output.

    Behavior
    --------
    - If the PPT file contains no slides → returns 0 and prints a warning.
    - If the AI returns an empty list → returns 0 and prints a warning.
    - If rows exist → appends them to Excel and returns the count.

    Notes
    -----
    This function does not handle exceptions thrown by the PPT reader,
    AI client, or Excel writer. Upstream callers (FastAPI/CLI) are expected
    to manage error reporting.
    """
    # Read slides (including OCR text)
    slides: List[SlideData] = read_slides_from_ppt(ppt_path)
    if not slides:
        print(f"[Pipeline] No slides extracted for {source_file}")
        return 0

    # Extract structured rows using the AI model
    rows: List[ProductRow] = extract_rows_from_slides(slides, source_file)
    if not rows:
        print(f"[Pipeline] AI returned no rows for {source_file}")
        return 0

    # Append output rows to Excel
    excel_repo.append_rows(rows)
    return len(rows)
