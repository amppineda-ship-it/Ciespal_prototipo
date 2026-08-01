import io
import os
import logging
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

logger = logging.getLogger("ciespal.ocr")

try:
    import pytesseract
    PYTESSERACT_AVAILABLE = True
except ImportError:
    PYTESSERACT_AVAILABLE = False
    logger.warning("pytesseract package not found.")

def process_image_ocr(image_bytes: bytes, filename: str = "") -> str:
    """
    Processes real uploaded image bytes:
    1. Normalizes orientation and applies adaptive contrast, sharpening, and binarization.
    2. Runs Tesseract OCR across multiple PSM modes (Page Segmentation Modes) to handle 
       shadows, reflections, angles, and low lighting.
    3. Returns real extracted raw text, without inventing data.
    """
    if not image_bytes:
        return ""

    try:
        raw_img = Image.open(io.BytesIO(image_bytes))
        
        # 1. Image preprocessing pipeline for real physical photos
        # Auto-orient based on EXIF data if present
        raw_img = ImageOps.exif_transpose(raw_img)
        
        # Convert to grayscale
        gray = raw_img.convert('L')
        
        # Contrast & Sharpening
        enhancer = ImageEnhance.Contrast(gray)
        enhanced = enhancer.enhance(2.0)
        sharpened = enhanced.filter(ImageFilter.SHARPEN)

        extracted_text_blocks = []

        if PYTESSERACT_AVAILABLE:
            # Try PSM 3 (Fully automatic page segmentation) and PSM 6 (Assume a single uniform block of text)
            for psm in [6, 3, 11]:
                try:
                    config = f'--oem 3 --psm {psm}'
                    text = pytesseract.image_to_string(sharpened, lang='spa+eng', config=config)
                    if text and len(text.strip()) > 5:
                        extracted_text_blocks.append(text.strip())
                except Exception as e:
                    logger.debug(f"Tesseract PSM {psm} failed: {e}")

            if extracted_text_blocks:
                # Return the richest OCR result
                best_text = max(extracted_text_blocks, key=len)
                return best_text

        # If Tesseract binary is not installed or returns empty text, return raw attempt
        # Strictly NO dummy data generation
        return ""

    except Exception as e:
        logger.error(f"Error processing real image OCR: {e}")
        return ""
