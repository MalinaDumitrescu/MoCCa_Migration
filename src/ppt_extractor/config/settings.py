"""
Configuration module for the Bosch PPT Product Extractor.

This module loads and centralizes all configuration variables used across the
project, including filesystem paths, Tesseract configuration, and OpenAI /
Azure OpenAI API settings.

Environment variables are loaded automatically from a `.env` file if present
(using python-dotenv). Any variable not found in the environment falls back to
a predefined default.

The Settings dataclass provides a strongly typed, centralized configuration
object that the rest of the system imports via:

    from ..config.settings import settings

This ensures all modules use consistent paths and API settings.
"""

import os
from dataclasses import dataclass
from dotenv import load_dotenv

# Load environment variables from `.env` if present.
# The file is expected to be located at project's config/.env,
# but load_dotenv() searches automatically starting from the working directory.
load_dotenv()

# Compute base directory (project root).
# Example: /path/to/MoCCa_Migration
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))


@dataclass
class Settings:
    """
    Centralized application configuration.

    This class holds all path definitions, OCR settings, and OpenAI/Azure API
    configuration values. Values are loaded from environment variables when
    possible and fall back to default values defined below.

    Attributes
    ----------
    base_dir : str
        Absolute path to the project root directory.

    input_ppt_folder : str
        Directory where uploaded or local PPT/PPTX files are stored.

    output_folder : str
        Directory where generated Excel files are written.

    output_excel_path : str
        Full path to the main output Excel file (products_output.xlsx).

    tesseract_path : str
        Filesystem path to the Tesseract OCR executable.
        Loaded from `TESSERACT_PATH` environment variable, defaults to a
        Windows installation path.

    openai_api_key : str
        API key for OpenAI or Azure OpenAI, loaded from `OPENAI_API_KEY`.

    openai_api_base : str
        Base endpoint for Azure OpenAI deployments (`OPENAI_API_BASE`).
        Leave empty when using public OpenAI.

    openai_model : str
        Name of the model to call (e.g., "gpt-4.1-mini").

    openai_api_type : str
        Specifies backend provider:
        - "openai" for public OpenAI API
        - "azure" for Azure OpenAI deployments
    """

    # Paths
    base_dir: str = BASE_DIR
    input_ppt_folder: str = os.path.join(BASE_DIR, "data", "input_ppt")
    output_folder: str = os.path.join(BASE_DIR, "data", "output")
    output_excel_path: str = os.path.join(output_folder, "products_output.xlsx")

    # Tesseract configuration
    tesseract_path: str = os.getenv(
        "TESSERACT_PATH",
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    )

    # OpenAI / Azure OpenAI configuration
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_api_base: str = os.getenv("OPENAI_API_BASE", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    openai_api_type: str = os.getenv("OPENAI_API_TYPE", "openai")


# Export a single shared instance of Settings
settings = Settings()
