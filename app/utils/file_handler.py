import uuid
from pathlib import Path
from fastapi import UploadFile
from app.config import BASE_DIR
from app.utils.validators import ALLOWED_MIME_TYPES, validate_extension, validate_image_content

UPLOAD_DIR = BASE_DIR / "app" / "static" / "uploads" / "ct_scans"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

async def save_upload(upload: UploadFile) -> dict:
    ext = validate_extension(upload.filename or "")
    if upload.content_type not in ALLOWED_MIME_TYPES:
        raise ValueError("Unsupported MIME type")
    data = await upload.read()
    _, width, height = validate_image_content(data)
    stored = f"{uuid.uuid4().hex}.{ext}"
    path = UPLOAD_DIR / stored
    path.write_bytes(data)
    return {"original_filename": upload.filename or "scan", "stored_filename": stored, "file_path": str(path), "mime_type": upload.content_type, "file_size": len(data), "image_width": width, "image_height": height}

def delete_file(path: str) -> None:
    p = Path(path)
    if p.exists() and p.is_file():
        p.unlink()
