from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import SearchResponse, SearchResult
from app.services.keyword_search import keyword_search
from app.services.embedding_store import embedding_store
from app.utils.snippets import extract_snippet

router = APIRouter(prefix="/api/search", tags=["search"])


@router.get("", response_model=SearchResponse)
async def search(
    q: str = Query(..., description="Search query"),
    k: int = Query(5, ge=1, le=50, description="Number of results"),
    mode: str = Query("semantic", regex="^(semantic|keyword|hybrid)$"),
    db: Session = Depends(get_db)
):
    """
    Search for documents.
    
    Modes:
    - semantic: Vector similarity search
    - keyword: SQL text search
    - hybrid: Combine both methods
    """
    results = []
    
    if mode == "semantic":
        results = _semantic_search(q, k)
    elif mode == "keyword":
        results = _keyword_search(db, q, k)
    elif mode == "hybrid":
        results = _hybrid_search(db, q, k)
    
    # Format results
    formatted_results = []
    for result in results:
        search_result = SearchResult(
            document_id=result["document_id"],
            filename=result["filename"],
            page_number=result["page_number"],
            chunk_index=result["chunk_index"],
            snippet=extract_snippet(result["text"], 200),
            score=result["score"]
        )
        formatted_results.append(search_result)
    
    return SearchResponse(
        query=q,
        mode=mode,
        results=formatted_results
    )


def _semantic_search(query: str, k: int) -> List[dict]:
    """Perform semantic search using embeddings"""
    results = embedding_store.query_similar(query, k)
    
    # Convert distance to similarity score (1 - distance for cosine)
    for result in results:
        result["score"] = 1.0 - result.pop("distance", 0.0)
    
    return results


def _keyword_search(db: Session, query: str, k: int) -> List[dict]:
    """Perform keyword search"""
    return keyword_search(db, query, k)


def _hybrid_search(db: Session, query: str, k: int) -> List[dict]:
    """
    Perform hybrid search combining semantic and keyword approaches.
    
    Strategy:
    1. Get results from both methods
    2. Merge and deduplicate by chunk ID
    3. Average scores for duplicates
    4. Sort by combined score
    """
    # Get results from both methods (request more to account for deduplication)
    semantic_results = _semantic_search(query, k * 2)
    keyword_results = _keyword_search(db, query, k * 2)
    
    # Merge results by chunk identifier
    merged = {}
    
    for result in semantic_results:
        chunk_id = f"{result['document_id']}:{result['page_number']}:{result['chunk_index']}"
        merged[chunk_id] = result
        merged[chunk_id]["scores"] = [result["score"]]
    
    for result in keyword_results:
        chunk_id = f"{result['document_id']}:{result['page_number']}:{result['chunk_index']}"
        if chunk_id in merged:
            # Average scores
            merged[chunk_id]["scores"].append(result["score"])
        else:
            merged[chunk_id] = result
            merged[chunk_id]["scores"] = [result["score"]]
    
    # Calculate final scores (average of available scores, with bonus for appearing in both)
    for chunk_id in merged:
        scores = merged[chunk_id]["scores"]
        avg_score = sum(scores) / len(scores)
        
        # Bonus if found by both methods
        bonus = 0.2 if len(scores) > 1 else 0.0
        
        merged[chunk_id]["score"] = min(1.0, avg_score + bonus)
        del merged[chunk_id]["scores"]
    
    # Sort by score and return top k
    results = sorted(merged.values(), key=lambda x: x["score"], reverse=True)
    return results[:k]
