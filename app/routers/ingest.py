import os
import shutil
from uuid import UUID
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Document, Page, Chunk
from app.schemas import IngestResponse, PagePreview
from app.config import UPLOAD_DIR
from app.utils.hashing import compute_file_hash
from app.utils.snippets import extract_snippet
from app.services.pdf_to_images import pdf_to_images
from app.services.preprocess import preprocess_image
from app.services.ocr import perform_ocr
from app.services.chunking import chunk_pages
from app.services.embedding_store import embedding_store
from app.services.ner import extract_entities

router = APIRouter(prefix="/api/ingest", tags=["ingest"])


@router.post("/upload", response_model=IngestResponse)
async def upload_pdf(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload and process a PDF document.
    
    Pipeline:
    1. Save file
    2. Check for duplicates (SHA256)
    3. Convert PDF to images
    4. Preprocess images
    5. Perform OCR
    6. Store pages in database
    7. Chunk text
    8. Generate embeddings and store in vector DB
    9. Return summary
    """
    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Save uploaded file
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")
    
    # Compute file hash
    try:
        file_hash = compute_file_hash(file_path)
    except Exception as e:
        os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Failed to compute file hash: {str(e)}")
    
    # Check for duplicates
    existing_doc = db.query(Document).filter(Document.sha256 == file_hash).first()
    if existing_doc:
        # Return existing document summary
        pages = db.query(Page).filter(Page.document_id == existing_doc.id).order_by(Page.page_number).all()
        chunks_count = db.query(Chunk).filter(Chunk.document_id == existing_doc.id).count()
        
        pages_preview = []
        for page in pages[:3]:  # First 3 pages
            preview = PagePreview(
                page_number=page.page_number,
                text_preview=extract_snippet(page.text, 200),
                entities=extract_entities(page.text)
            )
            pages_preview.append(preview)
        
        return IngestResponse(
            document_id=existing_doc.id,
            filename=existing_doc.filename,
            pages_count=existing_doc.pages_count,
            total_chunks=chunks_count,
            pages_preview=pages_preview
        )
    
    # Convert PDF to images
    try:
        images = pdf_to_images(file_path)
    except Exception as e:
        os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"PDF conversion failed: {str(e)}")
    
    # Process each page: preprocess + OCR
    pages_data = []
    for page_num, image in enumerate(images, start=1):
        try:
            # Preprocess image
            preprocessed = preprocess_image(image)
            
            # Perform OCR
            text = perform_ocr(preprocessed)
            
            pages_data.append({
                "page_number": page_num,
                "text": text
            })
        except Exception as e:
            os.remove(file_path)
            raise HTTPException(
                status_code=500,
                detail=f"OCR failed on page {page_num}: {str(e)}"
            )
    
    # Create document record
    document = Document(
        filename=file.filename,
        sha256=file_hash,
        pages_count=len(images)
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    
    # Store pages
    for page_data in pages_data:
        page = Page(
            document_id=document.id,
            page_number=page_data["page_number"],
            text=page_data["text"]
        )
        db.add(page)
    
    db.commit()
    
    # Chunk text
    chunks_data = chunk_pages(pages_data)
    
    # Store chunks in database
    for chunk_data in chunks_data:
        chunk = Chunk(
            document_id=document.id,
            page_number=chunk_data["page_number"],
            chunk_index=chunk_data["chunk_index"],
            text=chunk_data["text"]
        )
        db.add(chunk)
    
    db.commit()
    
    # Generate embeddings and store in vector DB
    try:
        embedding_store.add_chunks(chunks_data, str(document.id), document.filename)
    except Exception as e:
        # Rollback database changes if vector storage fails
        db.delete(document)
        db.commit()
        os.remove(file_path)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to store embeddings: {str(e)}"
        )
    
    # Prepare response with preview
    pages_preview = []
    for page_data in pages_data[:3]:  # First 3 pages
        preview = PagePreview(
            page_number=page_data["page_number"],
            text_preview=extract_snippet(page_data["text"], 200),
            entities=extract_entities(page_data["text"])
        )
        pages_preview.append(preview)
    
    return IngestResponse(
        document_id=document.id,
        filename=document.filename,
        pages_count=document.pages_count,
        total_chunks=len(chunks_data),
        pages_preview=pages_preview
    )
