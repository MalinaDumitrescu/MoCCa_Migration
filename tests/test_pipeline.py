from ppt_extractor.domain.models import ProductRow
from ppt_extractor.domain.services import process_ppt_file
from ppt_extractor.infrastructure.excel_repository import ExcelRepository


class DummyExcelRepo(ExcelRepository):
    def __init__(self):
        self.rows = []

    def append_rows(self, rows):
        self.rows.extend(rows)


def test_process_ppt_file_empty(monkeypatch, tmp_path):
    # monkeypatch ppt_reader to return no slides
    from ppt_extractor import infrastructure

    def fake_read_slides(path):
        return []

    monkeypatch.setattr(
        "ppt_extractor.infrastructure.ppt_reader.read_slides_from_ppt",
        fake_read_slides,
    )

    repo = DummyExcelRepo()
    count = process_ppt_file("something.pptx", "something.pptx", repo)
    assert count == 0
