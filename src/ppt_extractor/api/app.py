from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
import shutil
from typing import List

from ..config import settings
from ..infrastructure.excel_repository import ExcelRepository
from ..domain.services import process_ppt_file

app = FastAPI(title="Bosch PPT Product Extractor API")

# CORS (so a React frontend at http://localhost:5173 can call this)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # in prod: restrict to your domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/process-files")
async def process_files(files: List[UploadFile] = File(...)):
    """
    Upload one or more PPT/PPTX files, process them, and return how many rows were added.
    """
    input_folder = settings.input_ppt_folder
    os.makedirs(input_folder, exist_ok=True)

    excel_repo = ExcelRepository()
    total_rows = 0
    processed_files = []

    for upload in files:
        filename = upload.filename
        if not filename.lower().endswith((".ppt", ".pptx")):
            raise HTTPException(status_code=400, detail=f"Invalid file type: {filename}")

        dest_path = os.path.join(input_folder, filename)

        # Save uploaded file to disk
        with open(dest_path, "wb") as f:
            shutil.copyfileobj(upload.file, f)

        # Run pipeline
        rows_added = process_ppt_file(dest_path, source_file=filename, excel_repo=excel_repo)
        total_rows += rows_added
        processed_files.append({"file": filename, "rows_added": rows_added})

    return {
        "total_rows_added": total_rows,
        "files": processed_files,
        "output_excel": settings.output_excel_path,
    }


@app.get("/download-excel")
def download_excel():
    """
    Just returns the path for now.
    In a real app you might stream the file or expose it via SharePoint.
    """
    if not os.path.exists(settings.output_excel_path):
        raise HTTPException(status_code=404, detail="Excel file not found.")
    return {"excel_path": settings.output_excel_path}
