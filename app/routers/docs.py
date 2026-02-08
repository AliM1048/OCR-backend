from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Document, Page
from app.schemas import DocumentList, DocumentDetail, PageFull
from app.services.ner import extract_entities

router = APIRouter(prefix="/api/docs", tags=["documents"])


@router.get("", response_model=List[DocumentList])
async def list_documents(db: Session = Depends(get_db)):
    """List all documents"""
    documents = db.query(Document).order_by(Document.uploaded_at.desc()).all()
    return documents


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
