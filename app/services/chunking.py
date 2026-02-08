from typing import List, Dict
from app.config import CHUNK_SIZE, CHUNK_OVERLAP


def chunk_text(text: str, page_number: int) -> List[Dict[str, any]]:
    """
    Split text into overlapping chunks.
    
    Args:
        text: Text to chunk
        page_number: Page number for metadata
        
    Returns:
        List of chunk dictionaries with text, page_number, and chunk_index
    """
    # Normalize whitespace
    normalized_text = " ".join(text.split())
    
    if not normalized_text:
        return []
    
    chunks = []
    chunk_index = 0
    start = 0
    
    while start < len(normalized_text):
        # Extract chunk
        end = start + CHUNK_SIZE
        chunk_text = normalized_text[start:end]
        
        # Only add non-empty chunks
        if chunk_text.strip():
            chunks.append({
                "text": chunk_text,
                "page_number": page_number,
                "chunk_index": chunk_index
            })
            chunk_index += 1
        
        # Move start position with overlap
        start = end - CHUNK_OVERLAP
        
        # Prevent infinite loop
        if start >= len(normalized_text):
            break
    
    return chunks


def chunk_pages(pages_data: List[Dict[str, any]]) -> List[Dict[str, any]]:
    """
    Chunk all pages.
    
    Args:
        pages_data: List of page dictionaries with page_number and text
        
    Returns:
        List of all chunks from all pages
    """
    all_chunks = []
    
    for page_data in pages_data:
        page_chunks = chunk_text(page_data["text"], page_data["page_number"])
        all_chunks.extend(page_chunks)
    
    return all_chunks
