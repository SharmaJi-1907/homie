"""Saving and deleting photos on local disk."""

from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile

from app.config import Settings

CHUNK = 1024 * 1024


def _extension(head: bytes) -> str | None:
    """Pick the extension from the file's first bytes, not the phone's claim."""
    if head.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if head.startswith((b"GIF87a", b"GIF89a")):
        return ".gif"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return ".webp"
    return None


async def save_photo(upload: UploadFile, settings: Settings) -> str:
    """Store an uploaded image and return its file name."""
    data = await _read_limited(upload, settings.max_photo_bytes)
    extension = _extension(data[:16])
    if extension is None:
        raise HTTPException(415, "The photo must be a JPEG, PNG, WebP or GIF image.")
    name = f"{uuid4().hex}{extension}"
    # Write under a temporary name first, so a power cut never leaves half a photo.
    partial = settings.photo_dir / f".{name}.part"
    partial.write_bytes(data)
    partial.replace(settings.photo_dir / name)
    return name


async def _read_limited(upload: UploadFile, limit: int) -> bytes:
    chunks: list[bytes] = []
    size = 0
    while chunk := await upload.read(CHUNK):
        size += len(chunk)
        if size > limit:
            raise HTTPException(413, f"The photo is larger than {limit // (1024 * 1024)} MB.")
        chunks.append(chunk)
    return b"".join(chunks)


def delete_photo(name: str | None, settings: Settings) -> None:
    if name:
        (settings.photo_dir / Path(name).name).unlink(missing_ok=True)
