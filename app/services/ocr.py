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
        # Configure Tesseract Path explicitly
        import sys
        import cv2
        import time
        import os
        
        # Set path to the one we know works
        pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        
        # Log version
        try:
            version = pytesseract.get_tesseract_version()
            print(f"OCR using Tesseract version: {version}")
        except:
            print("Could not get Tesseract version")

        # Save the image being OCR'd to verify it matches our test
        os.makedirs("debug_ocr", exist_ok=True)
        timestamp = int(time.time() * 1000)
        debug_path = f"debug_ocr/ocr_input_{timestamp}.png"
        cv2.imwrite(debug_path, image)
        print(f"Saved OCR input to: {os.path.abspath(debug_path)}")

        # Perform OCR with specified configuration
        text = pytesseract.image_to_string(image, config=TESSERACT_CONFIG)
        return text.strip()
    except Exception as e:
        raise RuntimeError(f"OCR failed: {str(e)}")
