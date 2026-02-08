import os
from typing import List
from pdf2image import convert_from_path
from PIL import Image


def pdf_to_images(pdf_path: str, dpi: int = 400) -> List[Image.Image]:
    """
    Convert PDF to list of PIL images.
    
    Args:
        pdf_path: Path to PDF file
        dpi: Resolution for conversion (default 300)
        
    Returns:
        List of PIL Image objects, one per page
    """
    # Try to find Poppler in common Windows installation locations
    poppler_path = None
    
    # Common Chocolatey installation paths
    possible_paths = [
        r"C:\poppler\poppler-25.12.0\Library\bin",
        r"C:\ProgramData\chocolatey\lib\poppler\tools\poppler-26.02.0\Library\bin",
        r"C:\ProgramData\chocolatey\lib\poppler\tools\poppler-26.2.0\Library\bin",
        r"C:\ProgramData\chocolatey\lib\poppler\tools\Library\bin",
        r"C:\Program Files\poppler\Library\bin",
        r"C:\poppler\Library\bin",
    ]
    
    # Check if any of these paths exist
    for path in possible_paths:
        if os.path.exists(path) and os.path.exists(os.path.join(path, "pdftoppm.exe")):
            poppler_path = path
            break
    
    try:
        if poppler_path:
            images = convert_from_path(pdf_path, dpi=dpi, poppler_path=poppler_path)
        else:
            # Try without specifying path (will use PATH environment variable)
            images = convert_from_path(pdf_path, dpi=dpi)
        return images
    except Exception as e:
        error_msg = f"Failed to convert PDF to images: {str(e)}"
        if "poppler" in str(e).lower() or "pdftoppm" in str(e).lower():
            error_msg += "\n\nPoppler is not installed or not found in PATH. Please ensure Poppler is installed."
            if not poppler_path:
                error_msg += f"\n\nSearched in: {', '.join(possible_paths)}"
        raise RuntimeError(error_msg)
