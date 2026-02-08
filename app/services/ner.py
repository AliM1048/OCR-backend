import re
from typing import Dict, List
from app.config import ENABLE_NER

# Try to import spaCy, fall back to regex if not available
try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
    SPACY_AVAILABLE = True
except:
    SPACY_AVAILABLE = False


def extract_entities(text: str) -> Dict[str, List[str]]:
    """
    Extract named entities from text.
    
    Uses spaCy if available, otherwise falls back to regex patterns.
    
    Args:
        text: Text to extract entities from
        
    Returns:
        Dictionary with entity types and lists of entities
    """
    if not ENABLE_NER:
        return None
    
    if SPACY_AVAILABLE:
        return _extract_entities_spacy(text)
    else:
        return _extract_entities_regex(text)


def _extract_entities_spacy(text: str) -> Dict[str, List[str]]:
    """Extract entities using spaCy NLP"""
    doc = nlp(text)
    
    entities = {
        "persons": [],
        "orgs": [],
        "dates": [],
        "locations": []
    }
    
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            entities["persons"].append(ent.text)
        elif ent.label_ == "ORG":
            entities["orgs"].append(ent.text)
        elif ent.label_ in ["DATE", "TIME"]:
            entities["dates"].append(ent.text)
        elif ent.label_ in ["GPE", "LOC"]:
            entities["locations"].append(ent.text)
    
    # Remove duplicates while preserving order
    for key in entities:
        entities[key] = list(dict.fromkeys(entities[key]))
    
    return entities


def _extract_entities_regex(text: str) -> Dict[str, List[str]]:
    """Fallback entity extraction using regex patterns"""
    entities = {
        "persons": [],
        "orgs": [],
        "dates": [],
        "locations": []
    }
    
    # Date patterns (simple)
    date_patterns = [
        r'\b\d{1,2}/\d{1,2}/\d{2,4}\b',  # MM/DD/YYYY
        r'\b\d{4}-\d{2}-\d{2}\b',  # YYYY-MM-DD
        r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? \d{4}\b'  # Month DD, YYYY
    ]
    
    for pattern in date_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        entities["dates"].extend(matches)
    
    # Capitalized words (potential names/locations/orgs)
    # This is a very simple heuristic
    capitalized = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
    
    # Simple heuristic: if 2+ consecutive capitalized words, likely a name or org
    for i, word in enumerate(capitalized):
        if ' ' in word:  # Multi-word capitalized phrase
            # Could be person, org, or location - add to persons by default
            if len(word.split()) >= 2:
                entities["persons"].append(word)
    
    # Remove duplicates
    for key in entities:
        entities[key] = list(dict.fromkeys(entities[key]))
    
    return entities
