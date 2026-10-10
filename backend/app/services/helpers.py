from datetime import datetime, timezone
from bson import ObjectId

def formatar_iso_z(dt):
    if isinstance(dt, datetime):
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return dt

def validar_object_id(id_str: str):
    try:
        return ObjectId(id_str)
    except Exception:
        return None