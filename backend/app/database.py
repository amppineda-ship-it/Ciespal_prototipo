import os
import json
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional

DB_FILE = os.path.join(os.path.dirname(__file__), "..", "storage", "records_db.json")

def _ensure_storage_dir():
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)

def get_all_records() -> List[Dict[str, Any]]:
    _ensure_storage_dir()
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def get_record_by_id(record_id: str) -> Optional[Dict[str, Any]]:
    records = get_all_records()
    for r in records:
        if r.get("id") == record_id:
            return r
    return None

def save_record(record_data: Dict[str, Any]) -> Dict[str, Any]:
    _ensure_storage_dir()
    records = get_all_records()
    
    if "id" not in record_data or not record_data["id"]:
        record_data["id"] = f"CIESPAL-DOC-{uuid.uuid4().hex[:8].upper()}"
    if "created_at" not in record_data:
        record_data["created_at"] = datetime.now().isoformat()
    if "is_verified" not in record_data:
        record_data["is_verified"] = False

    records.append(record_data)
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)
    return record_data

def update_record(record_id: str, update_fields: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    _ensure_storage_dir()
    records = get_all_records()
    updated_record = None

    for i, r in enumerate(records):
        if r.get("id") == record_id:
            # Apply non-null updates
            for k, v in update_fields.items():
                if v is not None:
                    r[k] = v
            r["updated_at"] = datetime.now().isoformat()
            records[i] = r
            updated_record = r
            break

    if updated_record:
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)

    return updated_record

def delete_record(record_id: str) -> bool:
    _ensure_storage_dir()
    records = get_all_records()
    new_records = [r for r in records if r.get("id") != record_id]
    if len(new_records) < len(records):
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(new_records, f, ensure_ascii=False, indent=2)
        return True
    return False
