"""Attachment upload/download/delete service."""

import hashlib
import logging
import uuid
from typing import BinaryIO

from fastapi import UploadFile
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.attachment import Attachment
from app.services.file_storage import (
    write_attachment_file,
    read_attachment_file,
    delete_attachment_file,
)

logger = logging.getLogger(__name__)

# ── Constants ──────────────────────────────────────────────────────

# Allowed MIME type prefixes for uploads
ALLOWED_MIME_PREFIXES = frozenset({
    "image/",
    "application/pdf",
    "text/plain",
    "text/markdown",
    "text/csv",
    "application/zip",
    "application/gzip",
    "application/x-tar",
    "application/json",
    "application/xml",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.",
    "application/vnd.ms-",
})

# Max file sizes in bytes
MAX_IMAGE_SIZE = 10 * 1024 * 1024       # 10 MB
MAX_OTHER_SIZE = 50 * 1024 * 1024       # 50 MB


# ── Helpers ─────────────────────────────────────────────────────────


def _is_image(mime_type: str) -> bool:
    """Check if the MIME type is an image."""
    return mime_type.startswith("image/")


def _is_allowed_mime(mime_type: str) -> bool:
    """Check if the MIME type is in the allowed list."""
    if mime_type.startswith("image/"):
        return True
    return any(mime_type.startswith(prefix) for prefix in ALLOWED_MIME_PREFIXES)


def _get_max_size(mime_type: str) -> int:
    """Return max allowed size for a given MIME type."""
    return MAX_IMAGE_SIZE if _is_image(mime_type) else MAX_OTHER_SIZE


def _compute_md5(data: bytes) -> str:
    """Compute MD5 hex digest of binary data."""
    return hashlib.md5(data).hexdigest()  # noqa: S324 — used for dedup only


def _generate_filename(ext: str) -> str:
    """Generate a unique storage filename with the given extension."""
    return f"{uuid.uuid4()}{ext}"


# ── Service layer ───────────────────────────────────────────────────


async def upload_attachment(
    db: AsyncSession,
    user_id: uuid.UUID,
    file: UploadFile,
    note_id: uuid.UUID | None = None,
) -> Attachment:
    """Upload a file, validate it, and store it.

    Returns the created Attachment DB record.

    Raises ValueError for invalid files (wrong type, too large).
    """
    if not file.filename:
        raise ValueError("文件名为空")

    # Validate MIME type
    mime_type = file.content_type or "application/octet-stream"
    if not _is_allowed_mime(mime_type):
        raise ValueError(f"不支持的文件类型: {mime_type}")

    # Read file content
    content = await file.read()

    # Validate size
    max_size = _get_max_size(mime_type)
    if len(content) > max_size:
        size_mb = len(content) / (1024 * 1024)
        limit_mb = max_size / (1024 * 1024)
        raise ValueError(
            f"文件过大 ({size_mb:.1f}MB)，"
            f"{'图片' if _is_image(mime_type) else '文件'}上限 {limit_mb:.0f}MB"
        )

    md5_hash = _compute_md5(content)

    # Check for duplicate (same user, same MD5)
    existing = await db.execute(
        select(Attachment).where(
            Attachment.user_id == user_id,
            Attachment.md5_hash == md5_hash,
        ).limit(1)
    )
    existing_attachment = existing.scalar_one_or_none()

    if existing_attachment:
        # Reuse existing file, create new DB record
        logger.info(
            "Duplicate file detected (md5=%s), reusing existing storage file %s",
            md5_hash, existing_attachment.filename,
        )
        filename = existing_attachment.filename
    else:
        # Extract extension from original filename
        ext = ""
        if "." in file.filename:
            ext = "." + file.filename.rsplit(".", 1)[1].lower()
        filename = _generate_filename(ext)
        write_attachment_file(user_id, filename, content)
        logger.info(
            "Stored attachment file: %s/%s (%d bytes)",
            user_id, filename, len(content),
        )

    # Create DB record
    attachment = Attachment(
        user_id=user_id,
        note_id=note_id,
        filename=filename,
        original_name=file.filename,
        mime_type=mime_type,
        size=len(content),
        md5_hash=md5_hash,
    )
    db.add(attachment)
    await db.commit()
    await db.refresh(attachment)

    return attachment


async def get_attachment(
    db: AsyncSession,
    attachment_id: uuid.UUID,
    user_id: uuid.UUID,
) -> Attachment | None:
    """Get a single attachment by ID, verifying ownership."""
    result = await db.execute(
        select(Attachment).where(
            Attachment.id == attachment_id,
            Attachment.user_id == user_id,
        )
    )
    return result.scalar_one_or_none()


async def get_attachment_public(
    db: AsyncSession,
    attachment_id: uuid.UUID,
) -> Attachment | None:
    """Get a single attachment by ID without user check (用于静态资源直链)."""
    result = await db.execute(
        select(Attachment).where(Attachment.id == attachment_id)
    )
    return result.scalar_one_or_none()


async def list_attachments(
    db: AsyncSession,
    user_id: uuid.UUID,
    note_id: uuid.UUID | None = None,
) -> list[Attachment]:
    """List attachments for the current user, optionally filtered by note."""
    stmt = select(Attachment).where(Attachment.user_id == user_id)
    if note_id is not None:
        stmt = stmt.where(Attachment.note_id == note_id)
    stmt = stmt.order_by(Attachment.created_at.desc())
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def delete_attachment(
    db: AsyncSession,
    attachment_id: uuid.UUID,
    user_id: uuid.UUID,
) -> bool:
    """Delete an attachment DB record.

    If no other records reference the same file, delete the file from disk.
    Returns True if deleted, False if not found.
    """
    attachment = await get_attachment(db, attachment_id, user_id)
    if not attachment:
        return False

    # Check if other records reference the same file
    result = await db.execute(
        select(func.count(Attachment.id)).where(
            Attachment.filename == attachment.filename,
            Attachment.user_id == user_id,
            Attachment.id != attachment_id,
        )
    )
    ref_count = result.scalar() or 0

    if ref_count == 0:
        # No other references — delete the physical file
        delete_attachment_file(user_id, attachment.filename)

    await db.delete(attachment)
    await db.commit()
    return True


async def get_attachment_download_path(
    db: AsyncSession,
    attachment_id: uuid.UUID,
    user_id: uuid.UUID,
) -> tuple[str | None, str | None, str | None]:
    """Get the file path, original name, and MIME type for download.

    Returns (file_path, original_name, mime_type) or (None, None, None).
    """
    attachment = await get_attachment(db, attachment_id, user_id)
    if not attachment:
        return None, None, None

    content = read_attachment_file(user_id, attachment.filename)
    if content is None:
        return None, None, None

    # Write to a temp path to read bytes (we'll return the path for FileResponse)
    # Actually we need to return bytes-like or a path. Let's use the file path directly.
    from app.services.file_storage import _get_attachment_path
    path = str(_get_attachment_path(user_id, attachment.filename))
    return path, attachment.original_name, attachment.mime_type
