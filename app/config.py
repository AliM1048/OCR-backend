import os
from dotenv import load_dotenv

load_dotenv()

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://postgres:Noooo4321@localhost:5432/pdf_search_db")

# Vector DB
CHROMA_PATH = os.getenv("CHROMA_PATH", "./data/chroma")

# File Storage
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./data/uploads")

# Features
ENABLE_NER = os.getenv("ENABLE_NER", "true").lower() == "true"

# CORS
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

# Embedding Model
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Chunking
CHUNK_SIZE = 900
CHUNK_OVERLAP = 150

# OCR
TESSERACT_CONFIG = "--oem 3 --psm 1"

# Ensure directories exist
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(CHROMA_PATH, exist_ok=True)
