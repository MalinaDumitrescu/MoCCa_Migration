import os
from dataclasses import dataclass
from dotenv import load_dotenv

# Load .env.ex from project root / config/.env.ex if present
load_dotenv()

# Compute base dir: src/ppt_extractor/../..
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))


@dataclass
class Settings:
    # Paths
    base_dir: str = BASE_DIR
    input_ppt_folder: str = os.path.join(BASE_DIR, "data", "input_ppt")
    output_folder: str = os.path.join(BASE_DIR, "data", "output")
    output_excel_path: str = os.path.join(output_folder, "products_output.xlsx")

    # Tesseract
    tesseract_path: str = os.getenv(
        "TESSERACT_PATH",
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",  # default for Windows
    )

    # OpenAI / Azure OpenAI
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_api_base: str = os.getenv("OPENAI_API_BASE", "")  # Azure endpoint or empty
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    openai_api_type: str = os.getenv("OPENAI_API_TYPE", "openai")  # "openai" or "azure"


settings = Settings()
