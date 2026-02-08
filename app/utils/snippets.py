def extract_snippet(text: str, max_length: int = 200) -> str:
    """
    Extract a snippet from text, normalizing whitespace.
    
    Args:
        text: The text to extract snippet from
        max_length: Maximum length of the snippet
        
    Returns:
        Cleaned and truncated snippet
    """
    # Normalize whitespace
    cleaned = " ".join(text.split())
    
    # Truncate if needed
    if len(cleaned) <= max_length:
        return cleaned
    
    # Try to break at word boundary
    snippet = cleaned[:max_length]
    last_space = snippet.rfind(" ")
    
    if last_space > max_length * 0.8:  # Only break at space if it's not too far back
        snippet = snippet[:last_space]
    
    return snippet + "..."
