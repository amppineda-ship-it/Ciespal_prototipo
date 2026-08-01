import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.routers import scan, records, export
from app.database import get_all_records, save_record

app = FastAPI(
    title="Mediateca CIESPAL - API de Digitalización & MARC21",
    description="Backend en Python FastAPI para extracción de texto por OCR (pytesseract), estructuración MARC21/ISBD y exportación para Koha.",
    version="1.0.0"
)

# Enable CORS for Mobile App / Web Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure uploads directory exists and mount as static file server
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "storage", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/storage/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# Include Routers
app.include_router(scan.router)
app.include_router(records.router)
app.include_router(export.router)

@app.on_event("startup")
def startup_seed_demo_data():
    """Seeds sample CIESPAL MARC21 document if database is empty."""
    existing = get_all_records()
    if not existing:
        save_record({
            "id": "CIESPAL-DOC-0001",
            "marc_020a_isbn": "978-9978-55-194-4",
            "marc_245a_title": "La Comunicación Popular y Comunitaria en el Siglo XXI",
            "marc_245b_subtitle": "Memorias y prospectiva de la mediación social en América Latina",
            "marc_100a_author_main": "Beltrán, Luis Ramiro",
            "marc_700a_authors_sec": "Kaplún, Mario; Pasquali, Antonio",
            "marc_264a_place": "Quito, Ecuador",
            "marc_264b_publisher": "Ediciones CIESPAL",
            "marc_264c_year": "2021",
            "marc_300a_pages": "284 p. : il. ; 24 cm",
            "marc_650a_keywords": "Comunicación Popular; Mediateca CIESPAL; Periodismo; América Latina",
            "marc_520a_abstract": "Estudio analítico integral sobre la evolución de la comunicación comunitaria e industrias culturales en la región andina. Contiene síntesis histórica de las publicaciones de CIESPAL entre 1960 y 2020.",
            "marc_856u_url": "http://localhost:8000/storage/uploads/sample_ciespal_doc.pdf",
            "raw_ocr_text": "CENTRO INTERNACIONAL DE ESTUDIOS SUPERIORES DE COMUNICACION PARA AMERICA LATINA...",
            "is_verified": True
        })

@app.get("/")
def root():
    return {
        "status": "online",
        "system": "Mediateca CIESPAL OCR/MARC21 Digitization Engine",
        "documentation": "/docs",
        "endpoints": {
            "scan": "POST /api/v1/scan",
            "records": "GET /api/v1/records",
            "edit_record": "PUT /api/v1/records/{id}",
            "export_csv": "POST /api/v1/export/csv"
        }
    }
