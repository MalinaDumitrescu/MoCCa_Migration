from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
import shutil
from typing import List

from ..config import settings
from ..infrastructure.excel_repository import ExcelRepository
from ..domain.services import process_ppt_file

app = FastAPI(title="Bosch PPT Product Extractor API")

# CORS (allows communication with the React frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production: restrict to approved domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    """
    Health-check endpoint.

    Returns
    -------
    dict
        A simple status dictionary indicating the API is running.
    """
    return {"status": "ok"}


@app.post("/process-files")
async def process_files(files: List[UploadFile] = File(...)):
    """
    Upload and process one or more PowerPoint files.

    This endpoint accepts multiple `.ppt` or `.pptx` files, saves them
    into the configured input folder, and triggers the extraction pipeline
    for each file. The pipeline includes:
    - PPT text extraction
    - OCR processing on images
    - AI-based interpretation
    - Writing standardized rows into the Excel output

    Parameters
    ----------
    files : List[UploadFile]
        A list of uploaded PowerPoint files from the client (React frontend).

    Returns
    -------
    dict
        A summary containing:
        - total_rows_added: int
          Total number of Excel rows generated across all files.
        - files: List[dict]
          Per-file information with filename and rows added.
        - output_excel: str
          Path to the generated Excel output file.

    Raises
    ------
    HTTPException
        If one of the uploaded files is not a `.ppt` or `.pptx`.
        If file saving or processing fails unexpectedly.
    """
    input_folder = settings.input_ppt_folder
    os.makedirs(input_folder, exist_ok=True)

    excel_repo = ExcelRepository()
    total_rows = 0
    processed_files = []

    for upload in files:
        filename = upload.filename

        # Validate file extension
        if not filename.lower().endswith((".ppt", ".pptx")):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type: {filename}. Expected .ppt or .pptx."
            )

        dest_path = os.path.join(input_folder, filename)

        # Save uploaded file to local disk
        with open(dest_path, "wb") as f:
            shutil.copyfileobj(upload.file, f)

        # Process the PPT through the pipeline
        rows_added = process_ppt_file(
            dest_path,
            source_file=filename,
            excel_repo=excel_repo
        )

        total_rows += rows_added
        processed_files.append({
            "file": filename,
            "rows_added": rows_added
        })

    return {
        "total_rows_added": total_rows,
        "files": processed_files,
        "output_excel": settings.output_excel_path,
    }


@app.get("/download-excel")
def download_excel():
    """
    Retrieve the path to the generated Excel file.

    This endpoint currently returns only the filesystem path of the
    output Excel file. In a production environment, you might instead:
    - Stream the file for download,
    - Upload it to SharePoint,
    - Serve it via a secure file server.

    Returns
    -------
    dict
        A dictionary containing `"excel_path"`.

    Raises
    ------
    HTTPException
        If the Excel output file does not yet exist.
    """
    if not os.path.exists(settings.output_excel_path):
        raise HTTPException(
            status_code=404,
            detail="Excel file not found."
        )

    return {"excel_path": settings.output_excel_path}
