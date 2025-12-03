import os
from typing import List

from openpyxl import Workbook, load_workbook

from ..config import settings
from ..domain.models import ProductRow

COLUMNS = [
    "ProductID",
    "ProductName",
    "ProjectName",
    "AttributeType",
    "AttributeValue",
    "SourceFile",
    "SlideNumber",
]


class ExcelRepository:
    def __init__(self, path: str | None = None):
        self.path = path or settings.output_excel_path
        os.makedirs(os.path.dirname(self.path), exist_ok=True)

    def _ensure_file(self):
        if not os.path.exists(self.path):
            wb = Workbook()
            ws = wb.active
            ws.title = "Data"
            ws.append(COLUMNS)
            wb.save(self.path)

    def append_rows(self, rows: List[ProductRow]):
        if not rows:
            return

        self._ensure_file()
        wb = load_workbook(self.path)
        ws = wb.active

        for r in rows:
            ws.append([
                r.product_id,
                r.product_name,
                r.project_name,
                r.attribute_type,
                r.attribute_value,
                r.source_file,
                r.slide_number,
            ])

        wb.save(self.path)
        print(f"[Excel] Appended {len(rows)} rows to {self.path}")
