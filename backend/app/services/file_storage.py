"""Markdown file storage service.

Stores note content as .md files on the filesystem for portability.
File path pattern: /data/notes/<user_id>/<note_id>.md
"""

import logging
import os
import uuid
from pathlib import Path

logger = logging.getLogger(__name__)

NOTES_DATA_DIR = Path(os.environ.get("NOTES_DATA_DIR", "/data/notes"))
ATTACHMENTS_DATA_DIR = Path(
    os.environ.get("ATTACHMENTS_DATA_DIR", "/data/attachments")
)


def _ensure_data_dir() -> None:
    """Ensure the notes data directory exists."""
    NOTES_DATA_DIR.mkdir(parents=True, exist_ok=True)


def _get_note_path(user_id: uuid.UUID, note_id: uuid.UUID) -> Path:
    """Return the file path for a note."""
    return NOTES_DATA_DIR / str(user_id) / f"{note_id}.md"


def write_note_file(
    user_id: uuid.UUID, note_id: uuid.UUID, content: str
) -> None:
    """Write note content to a .md file.

    Creates parent directories as needed.
    """
    path = _get_note_path(user_id, note_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    logger.debug("Written note file: %s", path)


def read_note_file(
    user_id: uuid.UUID, note_id: uuid.UUID
) -> str | None:
    """Read note content from a .md file.

    Returns None if the file does not exist.
    """
    path = _get_note_path(user_id, note_id)
    if not path.exists():
        return None
    return path.read_text(encoding="utf-8")


def delete_note_file(
    user_id: uuid.UUID, note_id: uuid.UUID
) -> bool:
    """Delete a note's .md file.

    Returns True if the file existed and was deleted, False otherwise.
    Raises no exception on missing files.
    """
    path = _get_note_path(user_id, note_id)
    try:
        path.unlink(missing_ok=True)
        return True
    except Exception as e:
        logger.warning("Failed to delete note file %s: %s", path, e)
        return False


def init_notes_storage() -> None:
    """Initialize notes storage directory on app startup."""
    _ensure_data_dir()
    logger.info("Notes data directory ready: %s", NOTES_DATA_DIR)


# ═══════════════════════════════════════════════════════════════════
# Attachment file storage
# ═══════════════════════════════════════════════════════════════════


def _ensure_attachments_data_dir() -> None:
    """Ensure the attachments data directory exists."""
    ATTACHMENTS_DATA_DIR.mkdir(parents=True, exist_ok=True)


def _get_attachment_path(user_id: uuid.UUID, filename: str) -> Path:
    """Return the file path for an attachment."""
    return ATTACHMENTS_DATA_DIR / str(user_id) / filename


def write_attachment_file(
    user_id: uuid.UUID, filename: str, content: bytes
) -> Path:
    """Write attachment binary content to a file.

    Creates parent directories as needed.
    Returns the file path.
    """
    path = _get_attachment_path(user_id, filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    logger.debug("Written attachment file: %s", path)
    return path


def read_attachment_file(
    user_id: uuid.UUID, filename: str
) -> bytes | None:
    """Read attachment binary content from a file.

    Returns None if the file does not exist.
    """
    path = _get_attachment_path(user_id, filename)
    if not path.exists():
        return None
    return path.read_bytes()


def delete_attachment_file(
    user_id: uuid.UUID, filename: str
) -> bool:
    """Delete an attachment file.

    Returns True if the file existed and was deleted, False otherwise.
    Raises no exception on missing files.
    """
    path = _get_attachment_path(user_id, filename)
    try:
        path.unlink(missing_ok=True)
        return True
    except Exception as e:
        logger.warning("Failed to delete attachment file %s: %s", path, e)
        return False


def init_attachments_storage() -> None:
    """Initialize attachments storage directory on app startup."""
    _ensure_attachments_data_dir()
    logger.info("Attachments data directory ready: %s", ATTACHMENTS_DATA_DIR)
