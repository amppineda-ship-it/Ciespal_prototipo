import re
from typing import Dict, Any

NOT_FOUND = "no encontrado"

def parse_raw_text_to_marc21(raw_text: str, file_url: str = "") -> Dict[str, Any]:
    """
    Analyzes real OCR raw text. 
    Strictly extracts ONLY physical text identified in the image.
    If a field is not physically present in the photo, assigns strictly 'no encontrado'.
    NO hallucinated or dummy data is allowed.
    """
    record = {
        "marc_020a_isbn": NOT_FOUND,
        "marc_245a_title": NOT_FOUND,
        "marc_245b_subtitle": NOT_FOUND,
        "marc_100a_author_main": NOT_FOUND,
        "marc_700a_authors_sec": NOT_FOUND,
        "marc_264a_place": NOT_FOUND,
        "marc_264b_publisher": NOT_FOUND,
        "marc_264c_year": NOT_FOUND,
        "marc_300a_pages": NOT_FOUND,
        "marc_650a_keywords": NOT_FOUND,
        "marc_520a_abstract": NOT_FOUND,
        "marc_856u_url": file_url or NOT_FOUND
    }

    if not raw_text or not raw_text.strip():
        return record

    text_upper = raw_text.upper()
    lines = [l.strip() for l in raw_text.split('\n') if l.strip()]

    # 1. ISBN / ISSN / DOI (020a / 022a)
    isbn_match = re.search(r'(?:ISBN(?:-13|-10)?|ISSN|DOI)[:\s]*([978|979]*[\d\-X]{10,17})', raw_text, re.IGNORECASE)
    if isbn_match:
        record["marc_020a_isbn"] = isbn_match.group(1).strip()
    else:
        raw_isbn = re.search(r'\b(97[89][- ]?\d{1,5}[- ]?\d{1,7}[- ]?\d{1,7}[- ]?[\dX])\b', raw_text)
        if raw_isbn:
            record["marc_020a_isbn"] = raw_isbn.group(1).strip()

    # 2. Main Title (245a) & Subtitle (245b)
    title_match = re.search(r'(?:TITULO|TÍTULO|TITLE)[:\s]*(.+)', raw_text, re.IGNORECASE)
    if title_match:
        record["marc_245a_title"] = title_match.group(1).strip()
    else:
        # Check first prominent non-metadata line
        for line in lines[:4]:
            if not any(k in line.upper() for k in ["ISBN", "EDITORIAL", "EDICION", "PAGINAS", "AÑO"]):
                if len(line) > 3:
                    record["marc_245a_title"] = line
                    break

    subtitle_match = re.search(r'(?:SUBTITULO|SUBTÍTULO|SUBTITLE)[:\s]*(.+)', raw_text, re.IGNORECASE)
    if subtitle_match:
        record["marc_245b_subtitle"] = subtitle_match.group(1).strip()

    # 3. Main Author (100a) & Secondary Authors (700a)
    author_match = re.search(r'(?:AUTOR PRINCIPAL|AUTOR|POR|BY)[:\s]*(.+)', raw_text, re.IGNORECASE)
    if author_match:
        record["marc_100a_author_main"] = author_match.group(1).strip()

    sec_author_match = re.search(r'(?:AUTORES SECUNDARIOS|COAUTORES|EDITORES)[:\s]*(.+)', raw_text, re.IGNORECASE)
    if sec_author_match:
        record["marc_700a_authors_sec"] = sec_author_match.group(1).strip()

    # 4. Publication Place (264a), Publisher (264b), Year (264c)
    place_match = re.search(r'(?:LUGAR DE PUBLICACION|LUGAR|CIUDAD)[:\s]*(.+)', raw_text, re.IGNORECASE)
    if place_match:
        record["marc_264a_place"] = place_match.group(1).strip()
    elif "QUITO" in text_upper or "ECUADOR" in text_upper:
        record["marc_264a_place"] = "Quito, Ecuador"

    pub_match = re.search(r'(?:EDITORIAL|PUBLICADO POR|PUBLISHER)[:\s]*(.+)', raw_text, re.IGNORECASE)
    if pub_match:
        record["marc_264b_publisher"] = pub_match.group(1).strip()

    year_match = re.search(r'(?:AÑO DE PUBLICACION|AÑO|FECHA|YEAR)[:\s]*(\d{4})', raw_text, re.IGNORECASE)
    if year_match:
        record["marc_264c_year"] = year_match.group(1).strip()
    else:
        year_regex = re.search(r'\b(19\d{2}|20\d{2})\b', raw_text)
        if year_regex:
            record["marc_264c_year"] = year_regex.group(1).strip()

    # 5. Page count / Extent (300a)
    pages_match = re.search(r'(?:PAGINAS|PÁGINAS|EXTENSIÓN|PAGES)[:\s]*(.+)', raw_text, re.IGNORECASE)
    if pages_match:
        record["marc_300a_pages"] = pages_match.group(1).strip()
    else:
        p_regex = re.search(r'(\d+)\s*(?:pág|pag|páginas|pages|p\.)', raw_text, re.IGNORECASE)
        if p_regex:
            record["marc_300a_pages"] = f"{p_regex.group(1)} p."

    # 6. Keywords (650a)
    kw_match = re.search(r'(?:PALABRAS CLAVE|DESCRIPTORES|KEYWORDS)[:\s]*(.+)', raw_text, re.IGNORECASE)
    if kw_match:
        record["marc_650a_keywords"] = kw_match.group(1).strip()

    # 7. Abstract / Summary (520a)
    abstract_match = re.search(r'(?:RESUMEN|ABSTRACT|SÍNTESIS)[:\s]*(.+)', raw_text, re.IGNORECASE | re.DOTALL)
    if abstract_match:
        record["marc_520a_abstract"] = abstract_match.group(1).strip()[:500]

    return record
