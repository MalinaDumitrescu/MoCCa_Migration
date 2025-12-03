from dataclasses import dataclass
from typing import Optional


@dataclass
class SlideData:
    slide_number: int
    text: str


@dataclass
class ProductRow:
    product_id: Optional[str]
    product_name: Optional[str]
    project_name: Optional[str]
    attribute_type: Optional[str]
    attribute_value: Optional[str]
    source_file: str
    slide_number: Optional[int]
