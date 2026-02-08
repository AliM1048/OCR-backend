from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel
from uuid import UUID


class PageBase(BaseModel):
    page_number: int
    text: str


class PagePreview(BaseModel):
    page_number: int
    text_preview: str
    entities: Optional[dict] = None


class PageFull(BaseModel):
    page_number: int
    text: str
    entities: Optional[dict] = None


class DocumentBase(BaseModel):
    document_id: UUID
    filename: str
    pages_count: int


class DocumentList(DocumentBase):
    uploaded_at: datetime

    class Config:
        from_attributes = True


class DocumentDetail(BaseModel):
    document_id: UUID
    filename: str
    pages: List[PageFull]


class IngestResponse(BaseModel):
    document_id: UUID
    filename: str
    pages_count: int
    total_chunks: int
    pages_preview: List[PagePreview]


class SearchResult(BaseModel):
    document_id: UUID
    filename: str
    page_number: int
    chunk_index: int
    snippet: str
    score: float


class SearchResponse(BaseModel):
    query: str
    mode: str
    results: List[SearchResult]
