import os
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException, Request
from app.schemas import OCRScanResponse, MARC21RecordResponse
from app.services.ocr_service import process_image_ocr
from app.services.nlp_service import parse_raw_text_to_marc21
from app.database import save_record

router = APIRouter(prefix="/api/v1", tags=["Scan & OCR"])

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "storage", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/scan", response_model=OCRScanResponse)
async def scan_document(request: Request, file: UploadFile = File(...)):
    """
    Asynchronous endpoint to receive a scanned document or photograph.
    Validates format, saves file temporarily, executes pytesseract OCR,
    parses MARC21 fields, and returns structured record.
    """
    if not file.content_type.startswith(('image/', 'application/pdf')):
        raise HTTPException(status_code=400, detail="Formato no soportado. Debe ser una imagen (JPG, PNG) o PDF.")

    try:
        content = await file.read()
        
        # Save file locally
        ext = os.path.splitext(file.filename)[1] or ".jpg"
        unique_filename = f"scan_{uuid.uuid4().hex[:10]}{ext}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        
        with open(file_path, "wb") as f:
            f.write(content)

        # Build accessible document URL
        base_url = str(request.base_url).rstrip('/')
        doc_url = f"{base_url}/storage/uploads/{unique_filename}"

        # 1. OCR processing
        raw_ocr_text = process_image_ocr(content, filename=file.filename)

        # 2. NLP / Regex MARC21 metadata parsing
        parsed_metadata = parse_raw_text_to_marc21(raw_ocr_text, file_url=doc_url)
        parsed_metadata["raw_ocr_text"] = raw_ocr_text

        # 3. Save to storage DB
        record = save_record(parsed_metadata)

        return OCRScanResponse(
            success=True,
            message="Documento procesado correctamente mediante OCR y estructurado en MARC21.",
            record=MARC21RecordResponse(**record),
            raw_text=raw_ocr_text
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error durante el escaneo y OCR: {str(e)}")
