import fitz  # PyMuPDF
from pdf2image import convert_from_path
import pytesseract
from PIL import Image
import numpy as np
import re
from pathlib import Path


class PDFParserService:
    def __init__(self):
        self.min_text_density = 100  # chars per page for digital PDF detection

    async def parse_pdf(self, file_path: str) -> dict:
        """Main entry point for PDF parsing"""
        try:
            # First try with PyMuPDF
            result = self._extract_with_pymupdf(file_path)
            
            # Determine if scanned based on text density
            is_scanned = self._is_scanned_pdf(result["text"], result["page_count"])
            result["is_scanned"] = is_scanned
            
            # If scanned or low text extraction, use OCR
            if is_scanned and len(result["text"].strip()) < 500:
                ocr_result = await self._extract_with_ocr(file_path)
                result["text"] = ocr_result["text"]
                result["pages"] = ocr_result["pages"]
                result["extraction_method"] = "tesseract"
            else:
                result["extraction_method"] = "pymupdf"
            
            return result
        except Exception as e:
            raise Exception(f"PDF parsing failed: {str(e)}")

    def _extract_with_pymupdf(self, file_path: str) -> dict:
        """Extract text using PyMuPDF"""
        doc = fitz.open(file_path)
        full_text = ""
        pages = []
        metadata = doc.metadata

        for page_num, page in enumerate(doc):
            text = page.get_text()
            full_text += f"\n--- PAGE {page_num + 1} ---\n{text}"
            pages.append(text)

        doc.close()
        
        return {
            "text": full_text,
            "pages": pages,
            "page_count": len(pages),
            "metadata": metadata,
            "is_scanned": False
        }

    def _is_scanned_pdf(self, text: str, page_count: int) -> bool:
        """Check if PDF is scanned based on text density"""
        if page_count == 0:
            return True
        avg_chars_per_page = len(text) / page_count
        return avg_chars_per_page < self.min_text_density

    async def _extract_with_ocr(self, file_path: str) -> dict:
        """Extract text using Tesseract OCR"""
        try:
            images = convert_from_path(file_path, dpi=150)
            full_text = ""
            pages = []

            for page_num, image in enumerate(images):
                # Preprocess image
                processed_img = self._preprocess_image(image)
                
                # OCR
                text = pytesseract.image_to_string(processed_img, config="--oem 3 --psm 6")
                full_text += f"\n--- PAGE {page_num + 1} ---\n{text}"
                pages.append(text)

            return {
                "text": full_text,
                "pages": pages,
                "page_count": len(pages)
            }
        except Exception as e:
            raise Exception(f"OCR extraction failed: {str(e)}")

    def _preprocess_image(self, image: Image.Image) -> Image.Image:
        """Preprocess image for better OCR results"""
        # Convert to grayscale
        image_np = np.array(image.convert('L'))
        
        # Apply thresholding
        threshold = 150
        binary_image = np.where(image_np > threshold, 255, 0).astype(np.uint8)
        
        # Convert back to PIL Image
        return Image.fromarray(binary_image)
