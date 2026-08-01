from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class MARC21RecordBase(BaseModel):
    # Standard Identifier: 020 $a / 022 $a (ISBN / ISSN / DOI)
    marc_020a_isbn: Optional[str] = Field(default="", description="ISBN / ISSN / DOI (MARC 020a/022a)")
    
    # Title & Subtitle: 245 $a / 245 $b
    marc_245a_title: str = Field(default="", description="Título Principal (MARC 245a)")
    marc_245b_subtitle: Optional[str] = Field(default="", description="Subtítulo (MARC 245b)")
    
    # Main Author & Co-Authors: 100 $a / 700 $a
    marc_100a_author_main: Optional[str] = Field(default="", description="Autor Principal (MARC 100a)")
    marc_700a_authors_sec: Optional[str] = Field(default="", description="Autores Secundarios (MARC 700a)")
    
    # Publication Details: 264 $a / $b / $c (or 260)
    marc_264a_place: Optional[str] = Field(default="", description="Lugar de Publicación (MARC 264a)")
    marc_264b_publisher: Optional[str] = Field(default="", description="Editorial (MARC 264b)")
    marc_264c_year: Optional[str] = Field(default="", description="Año de Publicación (MARC 264c)")
    
    # Physical Extent: 300 $a
    marc_300a_pages: Optional[str] = Field(default="", description="Número de Páginas (MARC 300a)")
    
    # Keywords / Subjects: 650 $a
    marc_650a_keywords: Optional[str] = Field(default="", description="Palabras Clave (MARC 650a)")
    
    # Abstract / Summary: 520 $a
    marc_520a_abstract: Optional[str] = Field(default="", description="Resumen / Abstract (MARC 520a)")
    
    # Document URL: 856 $u
    marc_856u_url: Optional[str] = Field(default="", description="Enlace al Documento (MARC 856u)")
    
    # Status
    is_verified: bool = Field(default=False, description="Flag de validación Human-in-the-loop")

class MARC21RecordCreate(MARC21RecordBase):
    pass

class MARC21RecordUpdate(BaseModel):
    marc_020a_isbn: Optional[str] = None
    marc_245a_title: Optional[str] = None
    marc_245b_subtitle: Optional[str] = None
    marc_100a_author_main: Optional[str] = None
    marc_700a_authors_sec: Optional[str] = None
    marc_264a_place: Optional[str] = None
    marc_264b_publisher: Optional[str] = None
    marc_264c_year: Optional[str] = None
    marc_300a_pages: Optional[str] = None
    marc_650a_keywords: Optional[str] = None
    marc_520a_abstract: Optional[str] = None
    marc_856u_url: Optional[str] = None
    is_verified: Optional[bool] = None

class MARC21RecordResponse(MARC21RecordBase):
    id: str
    raw_ocr_text: str
    created_at: str

class OCRScanResponse(BaseModel):
    success: bool
    message: str
    record: MARC21RecordResponse
    raw_text: str
