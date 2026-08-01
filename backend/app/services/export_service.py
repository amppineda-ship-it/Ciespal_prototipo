import csv
import io
from typing import List, Dict, Any

def generate_koha_marc21_csv(records: List[Dict[str, Any]]) -> str:
    """
    Generates a Koha-compatible CSV string with standard MARC21 field tag headers.
    Headers match exact MARC21 subfields required by Koha bulk importer:
    245a, 245b, 100a, 700a, 020a, 260a, 260b, 260c, 300a, 650a, 520a, 856u
    """
    output = io.StringIO()
    
    # Exact MARC21 headers required by Koha
    fieldnames = [
        "020a",  # ISBN / ISSN
        "245a",  # Title
        "245b",  # Subtitle
        "100a",  # Main Author
        "700a",  # Secondary Authors
        "260a",  # Place of Publication (264a / 260a)
        "260b",  # Publisher (264b / 260b)
        "260c",  # Publication Year (264c / 260c)
        "300a",  # Physical Description / Pages
        "650a",  # Topical Subject / Keywords
        "520a",  # Summary / Abstract
        "856u"   # Electronic Location / URL
    ]

    writer = csv.DictWriter(output, fieldnames=fieldnames, quoting=csv.QUOTE_ALL)
    writer.writeheader()

    for r in records:
        writer.writerow({
            "020a": r.get("marc_020a_isbn", ""),
            "245a": r.get("marc_245a_title", ""),
            "245b": r.get("marc_245b_subtitle", ""),
            "100a": r.get("marc_100a_author_main", ""),
            "700a": r.get("marc_700a_authors_sec", ""),
            "260a": r.get("marc_264a_place", ""),
            "260b": r.get("marc_264b_publisher", ""),
            "260c": r.get("marc_264c_year", ""),
            "300a": r.get("marc_300a_pages", ""),
            "650a": r.get("marc_650a_keywords", ""),
            "520a": r.get("marc_520a_abstract", ""),
            "856u": r.get("marc_856u_url", "")
        })

    return output.getvalue()
