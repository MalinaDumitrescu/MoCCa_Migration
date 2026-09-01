# MoCCa Migration – PPT Product Extractor

> **MoCCa Migration** is a backend–frontend system that automatically extracts product information from PowerPoint presentations (including text inside images) and converts it into a structured Excel file.  
> It is designed to replace repetitive, partially manual workflows in a Bosch production environment.

---

## Overview

MoCCa Migration automates the following steps:

- Reading multiple PPT/PPTX files  
- Extracting text from slides  
- Running OCR (Optical Character Recognition) on images inside slides  
- Sending the extracted content to an AI model (OpenAI / Azure OpenAI)  
- Writing standardized rows into an Excel file  
- Providing a simple web interface for uploading files and viewing results  

The system consists of:

- **Backend:** FastAPI (Python)  
- **Extraction pipeline:** PPT parsing, OCR, AI extraction, Excel writer  
- **Frontend:** React + Vite web application  

---

## Architecture

### High-Level Flow

```text
User → React Frontend → FastAPI Backend → OCR + AI Pipeline → Excel Output
```
## Main Components

- ppt_reader.py – extracts text and images from PPT slides

- ocr.py – performs OCR on extracted images using a local Tesseract installation

- ai_client.py – sends processed text to OpenAI / Azure OpenAI

- models.py – defines SlideData and ProductRow domain objects

- services.py – orchestrates the product extraction workflow

- excel_repository.py – writes product rows into the final Excel file

- api/app.py – FastAPI server exposing /process-files, /download-excel, /health

- React frontend – UI for uploading files and initiating processing

---

## Backend Setup
1. Create and activate a virtual environment
```text
python -m venv .venv
venv\Scripts\activate
```
3. Install backend dependencies (fastapi, uvicorn, python-multipart, python-pptx, pytesseract, Pillow, openpyxl, openai, python-dotenv)
```text
pip install -e .
```
3. Configure environment variables
Go to the config folder:
```text
cd config
```
Copy the example configuration:
```text
copy .env.ex .env     
```
Open config/.env and configure:
```text
TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe

OPENAI_API_KEY=your-key
OPENAI_API_BASE=https://your-azure-resource.openai.azure.com
OPENAI_MODEL=gpt-4.1-mini
OPENAI_API_TYPE=azure
```
## Running the Backend

Start the FastAPI server with:
```text
uvicorn ppt_extractor.api.app:app --reload --port 8000
```

Verify it is running:
```text
http://127.0.0.1:8000/health
```
Expected output:
```text
{"status": "ok"}
```
## Frontend Setup (React + Vite)
1. Install dependencies

From the project root:
```text
cd frontend
npm install
```
2. Run the frontend development server
```text
npm run dev
```
Open the UI:
```text
http://localhost:5173/
```

### This interface allows users to:

- Upload multiple PPT/PPTX files

- Process files through the AI pipeline

- View how many rows were extracted

- Display the output Excel file location

## How to Run the Project (Full Workflow)
1. Start the Backend

From the project root:
```text
uvicorn ppt_extractor.api.app:app --reload --port 8000
```
(Keep this terminal open)

2. Start the Frontend

Open a new terminal:
```text
cd frontend
npm run dev
```
3. Open the Application

Navigate to:
```text
http://localhost:5173/
```
4. Upload PPT/PPTX Files

### The application will:
```text
- Save files into data/input_ppt/ -> Extract slide text -> Perform OCR on images -> Send content to the AI model -> Append structured rows into the Excel output -> View the Generated Excel File
````
The output file is created at:
```text
data/output/products_output.xlsx
```

### !!! You can also request the path via the UI by clicking Show Excel Location !!!

- File Locations
- Purpose	Path
- Uploaded PPT files	data/input_ppt/
- Generated Excel file	data/output/products_output.xlsx
- Environment variables	config/.env
- Optional: Command-Line Execution

### A CLI script is defined in pyproject.toml:
```text
[project.scripts]
ppt-extractor = "ppt_extractor.cli.main:main"
```

### Run processing without the frontend:
```text
ppt-extractor --input-folder data/input_ppt
```
## !!! Security Considerations !!!

- Tesseract OCR runs locally; no slide images are uploaded externally

- AI calls send extracted text only, not the original PPT files

- .env must not be committed to version control

- Restrict CORS settings in production

- Logs should not contain sensitive slide content

## !!! Potential Improvements !!!

- Dockerization

- SharePoint integration

- Excel preview in UI

- Authentication

- Background job processing
