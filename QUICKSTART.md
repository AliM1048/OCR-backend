# ✅ Installation Complete!

## What's Been Done

1. ✅ **Virtual environment created** at `venv/`
2. ✅ **All dependencies installed** including:
   - FastAPI & Uvicorn
   - ChromaDB (latest version with pre-built wheels)
   - pdf2image, OpenCV, pytesseract
   - sentence-transformers
   - spaCy
   - PostgreSQL drivers
   - All other requirements

3. ✅ **Configuration file** (`.env`) is ready

## Next Steps

### 1. Install System Dependencies

You still need to install these external tools:

**Poppler** (for PDF processing):

```powershell
choco install poppler
```

Or download from: https://github.com/oschwartz10612/poppler-windows/releases

**Tesseract OCR**:

```powershell
choco install tesseract
```

Or download from: https://github.com/UB-Mannheim/tesseract/wiki

**PostgreSQL** (if not already installed):

```powershell
choco install postgresql
```

Or use Docker:

```powershell
docker run --name pdf-postgres -e POSTGRES_PASSWORD=postgres -p 5432:5432 -d postgres:15
```

### 2. Create Database

```powershell
#Connect to PostgreSQL
psql -U postgres

# In psql, run:
CREATE DATABASE pdf_search_db;
\q
```

Or update the `.env` file with your existing PostgreSQL credentials.

### 3. (Optional) Install spaCy Model for NER

```powershell
# Activate virtual environment first
.\venv\Scripts\activate

# Download spaCy model
python -m spacy download en_core_web_sm
```

### 4. Run the Application

```powershell
# Make sure virtual environment is activated
.\venv\Scripts\activate

# Run the server
uvicorn app.main:app --reload --port 8000
```

The API will be available at:

- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Quick Test

Once running, test the API:

```powershell
# Health check
curl http://localhost:8000/health

# Upload a PDF (replace path)
curl -X POST "http://localhost:8000/api/ingest/upload" -F "file=@sample.pdf"
```

## Troubleshooting

If you get "Poppler not found" error:

- Add Poppler bin directory to PATH: `C:\Program Files\poppler\Library\bin`

If you get "Tesseract not found" error:

- Add Tesseract to PATH: `C:\Program Files\Tesseract-OCR`

For more details, see `README.md`
