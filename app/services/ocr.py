import pytesseract
import numpy as np
from app.config import TESSERACT_CONFIG


def perform_ocr(image: np.ndarray) -> str:
    """
    Perform OCR on preprocessed image.
    
    Args:
        image: Preprocessed image as numpy array
        
    Returns:
        Extracted text
    """
    try:
        # Perform OCR with specified configuration
        text = pytesseract.image_to_string(image, config=TESSERACT_CONFIG)
        return text.strip()
    except Exception as e:
        raise RuntimeError(f"OCR failed: {str(e)}")
