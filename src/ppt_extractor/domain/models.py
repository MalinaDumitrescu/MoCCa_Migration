"""
Domain models used in the Bosch PPT Product Extractor.

This module defines the two main data structures used throughout the
extraction pipeline:

1. SlideData
   Represents a single slide's extracted text content (including OCR).

2. ProductRow
   Represents a single structured row to be written into the Excel output.
   Each row corresponds to one characteristic, attribute, benefit, or
   technical property of a product extracted from the one-pager or slide data.

These models are simple dataclasses that act as typed containers for the
pipeline.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class SlideData:
    """
    Represents the extracted textual content from a single PowerPoint slide.

    Parameters
    ----------
    slide_number : int
        The slide index within the PPT file (1-based numbering for clarity).

    text : str
        The combined text from the slide, including:
        - regular text shapes
        - extracted text from embedded images via OCR
        - cleaned formatting
    """
    slide_number: int
    text: str


@dataclass
class ProductRow:
    """
    Represents one structured Excel row generated from the AI extraction step.

    Each ProductRow corresponds to a single product characteristic or attribute
    extracted from a slide. The Excel pipeline writes these rows into the
    standardized output file with fixed column names.

    Parameters
    ----------
    internal_product_name : Optional[str]
        Internal Bosch product name. (Excel column: "InternalProductname")

    marketing_name : Optional[str]
        External marketing name from the one-pager.
        (Excel column: "Marketing Name (from One pager)")

    one_pager_name : Optional[str]
        The title or identifier of the one-pager, if present.
        (Excel column: "one-pager name")

    characteristics_name : Optional[str]
        Technical or descriptive name of the characteristic.
        (Excel column: "Characteristics Name")

    display_name : Optional[str]
        A user-facing label for the characteristic.
        Often similar to Characteristics Name but more readable.
        (Excel column: "Display Name")

    description : Optional[str]
        A short descriptive explanation of the characteristic.
        (Excel column: "Description")

    category : Optional[str]
        One of the allowed fixed categories:
            - Customer Benefit
            - End Customer Benefit
            - Performance Characteristic
            - Attribute
            - USP
            - Long Description
            - Short Description
            - Technical Characteristic

        (Excel column: "Category")

    value : Optional[str]
        Numeric or descriptive value (e.g. "400 V", "IP67", "5 kW").
        (Excel column: "Value")

    unit : Optional[str]
        Unit of measurement if applicable (e.g. "V", "kW", "°C").
        Null when not applicable.
        (Excel column: "Unit")

    multiple_values : str
        Always "No" for now.
        (Excel column: "Multiple values")

    source_file : str
        Name of the PPT/PPTX file from which the row was extracted.
        Used for traceability; not written to Excel unless configured.

    slide_number : Optional[int]
        Slide index where this characteristic was found.
        Useful for debugging and traceability.
    """
    internal_product_name: Optional[str]
    marketing_name: Optional[str]
    one_pager_name: Optional[str]
    characteristics_name: Optional[str]
    display_name: Optional[str]
    description: Optional[str]
    category: Optional[str]
    value: Optional[str]
    unit: Optional[str]
    multiple_values: str
    source_file: str
    slide_number: Optional[int]
