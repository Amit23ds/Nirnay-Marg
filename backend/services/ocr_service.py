from PIL import Image
import numpy as np


class OCRService:
    """Helper class for image preprocessing for OCR"""

    @staticmethod
    def preprocess_image(image: Image.Image) -> Image.Image:
        """Preprocess image for better OCR results"""
        # Convert to grayscale
        image_np = np.array(image.convert('L'))
        
        # Apply thresholding for better contrast
        threshold = 150
        binary_image = np.where(image_np > threshold, 255, 0).astype(np.uint8)
        
        # Apply morphological operations if needed
        # For now, just convert back to PIL
        return Image.fromarray(binary_image)

    @staticmethod
    def enhance_contrast(image: Image.Image) -> Image.Image:
        """Enhance contrast for scanned documents"""
        from PIL import ImageEnhance
        enhancer = ImageEnhance.Contrast(image)
        return enhancer.enhance(1.5)

    @staticmethod
    def deskew_image(image: Image.Image) -> Image.Image:
        """Deskew image for better OCR accuracy"""
        # Basic implementation - more sophisticated algorithms exist
        return image
