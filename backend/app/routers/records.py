from typing import List
from fastapi import APIRouter, HTTPException, Path
from app.schemas import MARC21RecordResponse, MARC21RecordUpdate
from app.database import get_all_records, get_record_by_id, update_record, delete_record

router = APIRouter(prefix="/api/v1/records", tags=["Records & Human-in-the-loop"])

@router.get("", response_model=List[MARC21RecordResponse])
async def list_records():
    """Retrieve all cataloged MARC21 document records."""
    records = get_all_records()
    return records

@router.get("/{record_id}", response_model=MARC21RecordResponse)
async def get_record(record_id: str = Path(..., description="ID del registro MARC21")):
    """Get a single record by ID."""
    record = get_record_by_id(record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Registro no encontrado.")
    return record

@router.put("/{record_id}", response_model=MARC21RecordResponse)
@router.patch("/{record_id}", response_model=MARC21RecordResponse)
async def edit_record(
    update_data: MARC21RecordUpdate,
    record_id: str = Path(..., description="ID del registro a editar")
):
    """
    Human-in-the-loop review endpoint. Allows manual edition and verification 
    of OCR-extracted MARC21 fields.
    """
    existing = get_record_by_id(record_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Registro no encontrado.")

    # Convert pydantic model to dict filtering unset values
    fields_to_update = update_data.model_dump(exclude_unset=True)
    
    # Mark as verified when manually edited if not explicitly set
    if "is_verified" not in fields_to_update:
        fields_to_update["is_verified"] = True

    updated = update_record(record_id, fields_to_update)
    return updated

@router.delete("/{record_id}")
async def remove_record(record_id: str = Path(...)):
    """Delete a record."""
    success = delete_record(record_id)
    if not success:
        raise HTTPException(status_code=404, detail="Registro no encontrado.")
    return {"message": "Registro eliminado con éxito."}
