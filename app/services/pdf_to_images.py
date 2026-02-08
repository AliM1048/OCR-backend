from typing import List
from pdf2image import convert_from_path
from PIL import Image


def pdf_to_images(pdf_path: str, dpi: int = 300) -> List[Image.Image]:
    """
    Convert PDF to list of PIL images.
    
    Args:
        pdf_path: Path to PDF file
        dpi: Resolution for conversion (default 300)
        
    Returns:
        List of PIL Image objects, one per page
    """
    try:
        images = convert_from_path(pdf_path, dpi=dpi)
        return images
    except Exception as e:
        raise RuntimeError(f"Failed to convert PDF to images: {str(e)}")
