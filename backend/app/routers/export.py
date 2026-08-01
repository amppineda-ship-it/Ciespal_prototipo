from typing import List, Optional
from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel
from app.database import get_all_records, get_record_by_id
from app.services.export_service import generate_koha_marc21_csv

router = APIRouter(prefix="/api/v1/export", tags=["Koha MARC21 Export"])

class ExportBatchRequest(BaseModel):
    record_ids: Optional[List[str]] = None

@router.post("/csv")
async def export_batch_csv(body: ExportBatchRequest = ExportBatchRequest()):
    """
    Generates a Koha-compatible MARC21 CSV batch file.
    Includes exact field tags as column headers (020a, 245a, 245b, 100a, 700a, 260a, 260b, 260c, 300a, 650a, 520a, 856u).
    """
    all_records = get_all_records()
    if not all_records:
        raise HTTPException(status_code=400, detail="No existen registros en el sistema para exportar.")

    if body.record_ids:
        selected_records = [r for r in all_records if r.get("id") in body.record_ids]
    else:
        selected_records = all_records

    if not selected_records:
        raise HTTPException(status_code=404, detail="No se encontraron registros para los IDs seleccionados.")

    csv_content = generate_koha_marc21_csv(selected_records)

    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=lote_ciespal_koha_marc21.csv"
        }
    )
