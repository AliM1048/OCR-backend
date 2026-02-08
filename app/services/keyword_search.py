from typing import List, Dict
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.models import Chunk, Document


def keyword_search(
    db: Session,
    query: str,
    k: int = 5
) -> List[Dict[str, any]]:
    """
    Perform keyword search on chunks.
    
    Args:
        db: Database session
        query: Search query
        k: Number of results to return
        
    Returns:
        List of matching chunks with metadata
    """
    # Search for chunks containing the query (case-insensitive)
    results = (
        db.query(Chunk, Document.filename)
        .join(Document, Chunk.document_id == Document.id)
        .filter(Chunk.text.ilike(f"%{query}%"))
        .limit(k)
        .all()
    )
    
    formatted_results = []
    for chunk, filename in results:
        formatted_results.append({
            "document_id": str(chunk.document_id),
            "filename": filename,
            "page_number": chunk.page_number,
            "chunk_index": chunk.chunk_index,
            "text": chunk.text,
            "score": 1.0  # Keyword search doesn't have a relevance score
        })
    
    return formatted_results
