"""
Command-line interface (CLI) module for the Bosch PPT Product Extractor.

This module provides a command-line entry point that processes all PowerPoint
files (.ppt and .pptx) inside a given folder. For each file, the system:

1. Extracts text from slides
2. Performs OCR on embedded images
3. Sends the extracted content to an AI model
4. Converts interpreted information into standardized Excel rows
5. Appends all rows to the final Excel output file

The CLI is equivalent to what the FastAPI endpoint does, but operates locally
on a directory of files without requiring the web interface.
"""

import os
import argparse

from ..config import settings
from ..domain.services import process_ppt_file
from ..infrastructure.excel_repository import ExcelRepository


def main():
    """
    Command-line interface entry point for the Bosch PPT Product Extractor.

    This CLI command processes all `.ppt` and `.pptx` files in a specified input
    folder (or the default folder configured in `settings.input_ppt_folder`).
    It runs the complete extraction pipeline for each file and appends the
    resulting rows into the final Excel output file.

    The processing pipeline includes:
        - Reading PPT/PPTX files
        - Extracting text content
        - Performing OCR on images
        - Using an AI model to interpret and structure product information
        - Writing standardized rows into the Excel output file

    The CLI prints progress messages for each processed file and a final summary.

    Usage
    -----
    Run with an explicit folder:
        ppt-extractor --input-folder path/to/folder

    Or run using the default folder from settings:
        ppt-extractor

    Parameters
    ----------
    --input-folder : str, optional
        Directory containing PPT/PPTX files. If omitted, the value from
        `settings.input_ppt_folder` is used.

    Behavior
    --------
    - If the folder does not exist → prints an error and exits.
    - If the folder contains no PPT/PPTX files → prints a warning and exits.
    - For each file:
        * Processes the file through the extraction pipeline
        * Appends rows to the Excel output file
        * Prints per-file row counts
    - Prints a final summary of total rows appended across all files.

    Returns
    -------
    None
        The function outputs progress information to stdout and does not
        return a value.
    """
    parser = argparse.ArgumentParser(description="Bosch PPT Product Extractor")
    parser.add_argument(
        "--input-folder",
        default=settings.input_ppt_folder,
        help="Folder containing PPT/PPTX files",
    )
    args = parser.parse_args()

    input_folder = args.input_folder

    # Validate input folder
    if not os.path.exists(input_folder):
        print(f"[CLI] Input folder does not exist: {input_folder}")
        return

    # Discover PPT/PPTX files
    ppt_files = [
        f for f in os.listdir(input_folder)
        if f.lower().endswith((".ppt", ".pptx"))
    ]

    if not ppt_files:
        print(f"[CLI] No PPT/PPTX files found in {input_folder}")
        return

    excel_repo = ExcelRepository()
    total_rows = 0

    # Process each PowerPoint file
    for fname in ppt_files:
        full_path = os.path.join(input_folder, fname)
        print(f"\n=== Processing {fname} ===")

        rows_count = process_ppt_file(
            full_path,
            source_file=fname,
            excel_repo=excel_repo
        )

        print(f"[CLI] {fname}: appended {rows_count} rows.")
        total_rows += rows_count

    print(f"\n[CLI] Done. Total rows appended: {total_rows}")
