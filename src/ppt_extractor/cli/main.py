import os
import argparse

from ..config import settings
from ..domain.services import process_ppt_file
from ..infrastructure.excel_repository import ExcelRepository


def main():
    parser = argparse.ArgumentParser(description="Bosch PPT Product Extractor")
    parser.add_argument(
        "--input-folder",
        default=settings.input_ppt_folder,
        help="Folder containing PPT/PPTX files",
    )
    args = parser.parse_args()

    input_folder = args.input_folder

    if not os.path.exists(input_folder):
        print(f"[CLI] Input folder does not exist: {input_folder}")
        return

    ppt_files = [
        f for f in os.listdir(input_folder)
        if f.lower().endswith((".ppt", ".pptx"))
    ]

    if not ppt_files:
        print(f"[CLI] No PPT/PPTX files found in {input_folder}")
        return

    excel_repo = ExcelRepository()

    total_rows = 0
    for fname in ppt_files:
        full_path = os.path.join(input_folder, fname)
        print(f"\n=== Processing {fname} ===")
        rows_count = process_ppt_file(full_path, source_file=fname, excel_repo=excel_repo)
        print(f"[CLI] {fname}: appended {rows_count} rows.")
        total_rows += rows_count

    print(f"\n[CLI] Done. Total rows appended: {total_rows}")
