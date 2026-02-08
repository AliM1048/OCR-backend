import cv2
import numpy as np
from PIL import Image


def preprocess_image(image: Image.Image) -> np.ndarray:
    """
    Preprocess image for better OCR results.
    
    Steps:
    1. Convert to grayscale
    2. Denoise
    3. Enhance contrast (CLAHE)
    4. Binarization (adaptive threshold)
    5. Deskew
    
    Args:
        image: PIL Image object
        
    Returns:
        Preprocessed image as numpy array
    """
    # Convert PIL to OpenCV format
    img = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    
    # 1. Grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # 2. Rescale if image is too small (optional, but good for stability)
    # height, width = gray.shape[:2]
    # if height < 1000:
    #    gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)

    # 3. Simple thresholding (often better than adaptive for clean scans)
    # Use Otsu's binarization
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # Save debug image
    import time
    import os
    os.makedirs("debug_images", exist_ok=True)
    timestamp = int(time.time() * 1000)
    save_path = f"debug_images/debug_{timestamp}.png"
    print(f"Saving debug image to: {os.path.abspath(save_path)}")
    cv2.imwrite(save_path, binary)
    
    return binary


def deskew_image(image: np.ndarray) -> np.ndarray:
    """
    Deskew image by detecting and correcting rotation angle.
    
    Args:
        image: Binary image as numpy array
        
    Returns:
        Deskewed image
    """
    # Find all white pixels
    coords = np.column_stack(np.where(image > 0))
    
    if len(coords) == 0:
        return image
    
    # Get minimum area rectangle
    rect = cv2.minAreaRect(coords)
    angle = rect[-1]
    
    # Correct angle
    if angle < -45:
        angle = -(90 + angle)
    else:
        angle = -angle
    
    # Only deskew if angle is significant (> 0.5 degrees)
    if abs(angle) < 0.5:
        return image
    
    # Rotate image
    (h, w) = image.shape
    center = (w // 2, h // 2)
    M = cv2.getRotationMatrix2D(center, angle, 1.0)
    rotated = cv2.warpAffine(
        image,
        M,
        (w, h),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE
    )
    
    return rotated
