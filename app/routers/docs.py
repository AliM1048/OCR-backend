from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Document, Page
from app.schemas import DocumentList, DocumentDetail, PageFull
from app.services.ner import extract_entities
from app.services.embedding_store import embedding_store
from app.config import UPLOAD_DIR
import os

router = APIRouter(prefix="/api/docs", tags=["documents"])


@router.get("", response_model=List[DocumentList])
async def list_documents(db: Session = Depends(get_db)):
    """List all documents"""
    documents = db.query(Document).order_by(Document.uploaded_at.desc()).all()
    
    # Map Document model to DocumentList schema
    return [
        DocumentList(
            document_id=doc.id,
            filename=doc.filename,
            pages_count=doc.pages_count,
            uploaded_at=doc.uploaded_at
        )
        for doc in documents
    ]


@router.get("/{document_id}", response_model=DocumentDetail)
async def get_document(
    document_id: UUID,
    db: Session = Depends(get_db)
):
    """Get document details with all pages"""
    # Get document
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Get all pages
    pages = db.query(Page).filter(Page.document_id == document_id).order_by(Page.page_number).all()
    
    # Format pages with entities
    pages_full = []
    for page in pages:
        page_full = PageFull(
            page_number=page.page_number,
            text=page.text,
            entities=extract_entities(page.text)
        )
        pages_full.append(page_full)
    
    return DocumentDetail(
        document_id=document.id,
        filename=document.filename,
        pages=pages_full
    )


@router.delete("/{document_id}", status_code=204)
async def delete_document(
    document_id: UUID,
    db: Session = Depends(get_db)
):
    """Delete a document and all associated data"""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # 1. Delete from Vector Store (ChromaDB)
    try:
        embedding_store.delete_document_chunks(str(document_id))
    except Exception as e:
        print(f"Error deleting from vector store: {e}")
        # Continue with deletion even if vector store fails

    # 2. Delete file from filesystem
    file_path = os.path.join(UPLOAD_DIR, document.filename)
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
        except Exception as e:
            print(f"Error deleting file {file_path}: {e}")

    # 3. Delete from Database (Cascade will handle Pages and Chunks)
    try:
        db.delete(document)
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete document: {e}")
    
    return None
