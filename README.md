# PDF Document Intelligence & Search Backend

A complete backend system for PDF document processing with OCR, text extraction, named entity recognition, and semantic search capabilities.

## Features

- **PDF Upload & Processing**: Automated pipeline for PDF ingestion
- **Image Preprocessing**: Advanced OpenCV-based image enhancement (grayscale, denoising, CLAHE, binarization, deskewing)
- **OCR**: High-quality text extraction using Tesseract
- **Named Entity Recognition**: Extract persons, organizations, dates, and locations (optional)
- **Text Chunking**: Intelligent text segmentation with overlap
- **Semantic Search**: Vector-based similarity search using sentence transformers
- **Keyword Search**: Traditional SQL-based text search
- **Hybrid Search**: Combined semantic and keyword search with intelligent result merging
- **Duplicate Detection**: SHA256-based file deduplication
- **PostgreSQL Storage**: Relational database for structured data
- **ChromaDB Vector Store**: Efficient vector similarity search

## Tech Stack

- **Python 3.11+**
- **FastAPI + Uvicorn**: High-performance async web framework
- **pdf2image**: PDF to image conversion (requires Poppler)
- **OpenCV**: Image preprocessing
- **pytesseract**: OCR engine (requires Tesseract)
- **sentence-transformers**: Embedding generation (all-MiniLM-L6-v2)
- **ChromaDB**: Persistent vector database
- **PostgreSQL**: Relational database
- **SQLAlchemy**: ORM
- **spaCy**: Optional NER (en_core_web_sm)

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration management
│   ├── database.py          # Database connection
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── ingest.py        # PDF upload & processing
│   │   ├── docs.py          # Document management
│   │   └── search.py        # Search endpoints
│   ├── services/
│   │   ├── __init__.py
│   │   ├── pdf_to_images.py
│   │   ├── preprocess.py
│   │   ├── ocr.py
│   │   ├── chunking.py
│   │   ├── embedding_store.py
│   │   ├── keyword_search.py
│   │   └── ner.py
│   └── utils/
│       ├── __init__.py
│       ├── hashing.py
│       └── snippets.py
├── data/
│   ├── uploads/             # Uploaded PDF files
│   └── chroma/              # ChromaDB persistent storage
├── requirements.txt
├── .env.example
└── README.md
```

## Prerequisites

### 1. Python 3.11+

Ensure Python 3.11 or higher is installed:

```bash
python --version
```

### 2. PostgreSQL

#### Windows

Download and install PostgreSQL from [postgresql.org](https://www.postgresql.org/download/windows/)

Or use Chocolatey:

```powershell
choco install postgresql
```

#### Linux (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
```

#### macOS

```bash
brew install postgresql@15
brew services start postgresql@15
```

#### Docker (All Platforms)

```bash
docker run --name pdf-postgres -e POSTGRES_PASSWORD=postgres -p 5432:5432 -d postgres:15
```

### 3. Poppler (for pdf2image)

#### Windows

1. Download Poppler for Windows: [oschwartz10612/poppler-windows](https://github.com/oschwartz10612/poppler-windows/releases)
2. Extract to `C:\Program Files\poppler`
3. Add `C:\Program Files\poppler\Library\bin` to your PATH

Or use Chocolatey:

```powershell
choco install poppler
```

#### Linux (Ubuntu/Debian)

```bash
sudo apt install poppler-utils
```

#### macOS

```bash
brew install poppler
```

### 4. Tesseract OCR

#### Windows

Download installer from [UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki)

Or use Chocolatey:

```powershell
choco install tesseract
```

Add Tesseract to PATH or set `TESSDATA_PREFIX` environment variable.

#### Linux (Ubuntu/Debian)

```bash
sudo apt install tesseract-ocr
```

#### macOS

```bash
brew install tesseract
```

## Installation

### 1. Clone or Navigate to Project

```bash
cd backend
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

Activate:

**Windows:**

```powershell
.\venv\Scripts\activate
```

**Linux/macOS:**

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Optional: Install spaCy Model for NER

If you want to use Named Entity Recognition:

```bash
python -m spacy download en_core_web_sm
```

### 5. Create Database

Connect to PostgreSQL and create the database:

**Using psql:**

```bash
psql -U postgres
```

In psql:

```sql
CREATE DATABASE pdf_search_db;
\q
```

**Or use Docker:**

```bash
docker exec -it pdf-postgres psql -U postgres -c "CREATE DATABASE pdf_search_db;"
```

### 6. Configure Environment

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Edit `.env` and update the database connection string if needed:

```env
DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/pdf_search_db
CHROMA_PATH=./data/chroma
UPLOAD_DIR=./data/uploads
ENABLE_NER=true
CORS_ORIGINS=http://localhost:5173
```

### 7. Initialize Database

The database tables will be created automatically on first run. To manually verify:

```bash
python -c "from app.database import init_db; init_db(); print('Database initialized')"
```

## Running the Application

### Development Mode

```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at:

- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Production Mode

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Endpoints

### 1. Upload PDF

**Endpoint:** `POST /api/ingest/upload`

**Description:** Upload and process a PDF document. Performs OCR, text extraction, chunking, and embedding generation.

**Example:**

```bash
curl -X POST "http://localhost:8000/api/ingest/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@sample.pdf"
```

**Response:**

```json
{
  "document_id": "550e8400-e29b-41d4-a716-446655440000",
  "filename": "sample.pdf",
  "pages_count": 10,
  "total_chunks": 42,
  "pages_preview": [
    {
      "page_number": 1,
      "text_preview": "This is the first page content...",
      "entities": {
        "persons": ["John Doe"],
        "orgs": ["Acme Corp"],
        "dates": ["2024-01-15"],
        "locations": ["New York"]
      }
    }
  ]
}
```

### 2. List Documents

**Endpoint:** `GET /api/docs`

**Description:** Retrieve all uploaded documents.

**Example:**

```bash
curl -X GET "http://localhost:8000/api/docs" \
  -H "accept: application/json"
```

**Response:**

```json
[
  {
    "document_id": "550e8400-e29b-41d4-a716-446655440000",
    "filename": "sample.pdf",
    "pages_count": 10,
    "uploaded_at": "2024-02-08T09:30:00"
  }
]
```

### 3. Get Document Details

**Endpoint:** `GET /api/docs/{document_id}`

**Description:** Retrieve full document with all pages and entities.

**Example:**

```bash
curl -X GET "http://localhost:8000/api/docs/550e8400-e29b-41d4-a716-446655440000" \
  -H "accept: application/json"
```

**Response:**

```json
{
  "document_id": "550e8400-e29b-41d4-a716-446655440000",
  "filename": "sample.pdf",
  "pages": [
    {
      "page_number": 1,
      "text": "Full page text content...",
      "entities": {
        "persons": ["John Doe"],
        "orgs": ["Acme Corp"],
        "dates": ["2024-01-15"],
        "locations": ["New York"]
      }
    }
  ]
}
```

### 4. Search

**Endpoint:** `GET /api/search`

**Description:** Search documents using keyword, semantic, or hybrid mode.

**Parameters:**

- `q` (required): Search query
- `k` (optional, default=5): Number of results (1-50)
- `mode` (optional, default=semantic): Search mode (`semantic`, `keyword`, or `hybrid`)

**Examples:**

**Semantic Search:**

```bash
curl -X GET "http://localhost:8000/api/search?q=artificial%20intelligence&k=5&mode=semantic" \
  -H "accept: application/json"
```

**Keyword Search:**

```bash
curl -X GET "http://localhost:8000/api/search?q=John%20Doe&mode=keyword" \
  -H "accept: application/json"
```

**Hybrid Search:**

```bash
curl -X GET "http://localhost:8000/api/search?q=machine%20learning&k=10&mode=hybrid" \
  -H "accept: application/json"
```

**Response:**

```json
{
  "query": "artificial intelligence",
  "mode": "semantic",
  "results": [
    {
      "document_id": "550e8400-e29b-41d4-a716-446655440000",
      "filename": "sample.pdf",
      "page_number": 3,
      "chunk_index": 2,
      "snippet": "Artificial intelligence and machine learning have revolutionized...",
      "score": 0.92
    }
  ]
}
```

## Search Modes

### Semantic Search

- Uses vector embeddings and cosine similarity
- Understands context and meaning
- Best for conceptual queries

### Keyword Search

- SQL-based exact/partial text matching
- Fast for specific terms
- Case-insensitive

### Hybrid Search

- Combines both semantic and keyword approaches
- Merges and deduplicates results
- Boosts items found by both methods
- Best overall performance

## Configuration

All configuration is managed through environment variables in `.env`:

| Variable       | Description                            | Default                                                                |
| -------------- | -------------------------------------- | ---------------------------------------------------------------------- |
| `DATABASE_URL` | PostgreSQL connection string           | `postgresql+psycopg2://postgres:postgres@localhost:5432/pdf_search_db` |
| `CHROMA_PATH`  | ChromaDB storage directory             | `./data/chroma`                                                        |
| `UPLOAD_DIR`   | Uploaded files directory               | `./data/uploads`                                                       |
| `ENABLE_NER`   | Enable Named Entity Recognition        | `true`                                                                 |
| `CORS_ORIGINS` | Allowed CORS origins (comma-separated) | `http://localhost:5173`                                                |

## Database Schema

### Documents Table

| Column        | Type     | Description        |
| ------------- | -------- | ------------------ |
| `id`          | UUID     | Primary key        |
| `filename`    | String   | Original filename  |
| `sha256`      | String   | File hash (unique) |
| `uploaded_at` | DateTime | Upload timestamp   |
| `pages_count` | Integer  | Number of pages    |

### Pages Table

| Column        | Type    | Description              |
| ------------- | ------- | ------------------------ |
| `id`          | UUID    | Primary key              |
| `document_id` | UUID    | Foreign key to documents |
| `page_number` | Integer | Page number              |
| `text`        | Text    | Extracted text           |

### Chunks Table

| Column        | Type    | Description              |
| ------------- | ------- | ------------------------ |
| `id`          | UUID    | Primary key              |
| `document_id` | UUID    | Foreign key to documents |
| `page_number` | Integer | Source page number       |
| `chunk_index` | Integer | Chunk index within page  |
| `text`        | Text    | Chunk text               |

### Vector Database (ChromaDB)

- **Collection**: `pdf_chunks`
- **ID Format**: `{document_id}:{page_number}:{chunk_index}`
- **Metadata**: `document_id`, `filename`, `page_number`, `chunk_index`
- **Embeddings**: Generated using `all-MiniLM-L6-v2`

## Image Preprocessing Pipeline

The system applies the following preprocessing steps to improve OCR accuracy:

1. **Grayscale Conversion**: Reduces complexity
2. **Denoising**: Removes noise using `fastNlMeansDenoising`
3. **Contrast Enhancement**: CLAHE (Contrast Limited Adaptive Histogram Equalization)
4. **Binarization**: Adaptive thresholding for clear text separation
5. **Deskewing**: Automatic rotation correction using minimum area rectangle detection

## Troubleshooting

### Poppler Not Found

If you get an error about Poppler:

**Windows:**

- Ensure Poppler bin directory is in PATH
- Or set manually in code: `poppler_path = r'C:\Program Files\poppler\Library\bin'`

**Linux/macOS:**

```bash
which pdftoppm  # Should return path
```

### Tesseract Not Found

**Windows:**

- Add Tesseract to PATH
- Or set in code: `pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'`

**Linux/macOS:**

```bash
which tesseract  # Should return path
```

### Database Connection Error

Verify PostgreSQL is running:

```bash
# Check PostgreSQL status
# Windows (if installed as service):
sc query postgresql-x64-15

# Linux:
sudo systemctl status postgresql

# Docker:
docker ps | grep postgres
```

Test connection:

```bash
psql -U postgres -h localhost -d pdf_search_db
```

### ChromaDB Persistence Issues

Ensure the `data/chroma` directory has write permissions:

```bash
# Linux/macOS
chmod -R 755 data/chroma

# Windows (PowerShell)
icacls data\chroma /grant Everyone:F /T
```

## Performance Tips

1. **Use SSD**: Store ChromaDB on SSD for faster vector search
2. **Increase Workers**: For production, use multiple uvicorn workers
3. **Optimize Chunk Size**: Adjust `CHUNK_SIZE` (default 900) based on your documents
4. **GPU Acceleration**: Use GPU-enabled sentence-transformers for faster embedding generation
5. **Database Indexing**: PostgreSQL automatically indexes foreign keys, but you can add text search indexes:

```sql
CREATE INDEX idx_chunks_text ON chunks USING gin(to_tsvector('english', text));
```

## License

MIT License - Feel free to use in your projects!

## Contributing

Contributions welcome! Please submit issues and pull requests.

## Support

For issues and questions, please open a GitHub issue or contact the maintainer.
