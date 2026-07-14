from io import BytesIO
from pathlib import Path
from PIL import Image, UnidentifiedImageError
from app.config import settings

ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/bmp"}

def validate_extension(filename: str) -> str:
    suffixes = Path(filename).suffixes
    if len(suffixes) != 1:
        raise ValueError("Double-extension or invalid filename detected")
    ext = suffixes[0].lower().lstrip(".")
    if ext not in settings.allowed_extensions:
        raise ValueError("Unsupported image file extension")
    return ext

def validate_image_content(data: bytes) -> tuple[str, int, int]:
    if len(data) > settings.max_upload_size_mb * 1024 * 1024:
        raise ValueError(f"File exceeds {settings.max_upload_size_mb} MB limit")
    try:
        with Image.open(BytesIO(data)) as image:
            image.verify()
        with Image.open(BytesIO(data)) as image:
            fmt = (image.format or "").upper()
            width, height = image.size
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("Corrupted or invalid image file") from exc
    if fmt not in {"JPEG", "PNG", "BMP"}:
        raise ValueError("Unsupported image content format")
    if width < 32 or height < 32 or width > 10000 or height > 10000:
        raise ValueError("Image dimensions are outside the supported range")
    return fmt, width, height
