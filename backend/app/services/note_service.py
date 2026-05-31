"""Note CRUD service."""

import logging
import re
import uuid
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.note import Note
from app.services.file_storage import write_note_file, delete_note_file

logger = logging.getLogger(__name__)


# ── Pure helpers ──────────────────────────────────────────────────


def extract_excerpt(content: str, max_length: int = 200) -> str:
    """Extract first N chars of content as plain-text excerpt.

    Strips common Markdown syntax characters and collapses whitespace.
    If the content exceeds max_length, truncates at the last complete
    word boundary and appends "...".
    """
    if not content:
        return ""

    # Strip markdown syntax characters
    plain = re.sub(r"[#*_`\[\]()!>|~\-]", "", content)
    # Collapse whitespace
    plain = re.sub(r"\s+", " ", plain).strip()

    if len(plain) <= max_length:
        return plain
    # Try to break at last space within limit
    truncated = plain[:max_length].rsplit(" ", 1)[0]
    return truncated + "..."


def count_words(content: str) -> int:
    """Count words in content.

    CJK characters count as 1 each (one character = one word).
    Non-CJK text is split by whitespace.
    """
    if not content:
        return 0

    cjk_pattern = re.compile(r"[一-鿿㐀-䶿豈-﫿]")
    cjk_count = len(cjk_pattern.findall(content))

    # Remove CJK chars, then split Latin words
    latin_text = cjk_pattern.sub(" ", content)
    latin_words = len(latin_text.split())

    return cjk_count + latin_words


# ── CRUD functions ───────────────────────────────────────────────


async def create_note(
    db: AsyncSession,
    user_id: uuid.UUID,
    title: str = "Untitled",
    content: str = "",
) -> Note:
    """Create a new note."""
    note = Note(
        user_id=user_id,
        title=title or "Untitled",
        content=content,
        excerpt=extract_excerpt(content),
        word_count=count_words(content),
    )
    db.add(note)
    await db.commit()
    await db.refresh(note)

    # Write markdown file (non-blocking for DB)
    try:
        write_note_file(user_id, note.id, content)
    except Exception as e:
        logger.warning("Failed to write note file for %s: %s", note.id, e)

    return note


async def get_note(
    db: AsyncSession,
    note_id: uuid.UUID,
    user_id: uuid.UUID,
) -> Note | None:
    """Get a single note by ID, with ownership check.

    Excludes soft-deleted notes.
    """
    result = await db.execute(
        select(Note).where(
            Note.id == note_id,
            Note.user_id == user_id,
            Note.deleted_at.is_(None),
        )
    )
    return result.scalar_one_or_none()


async def update_note(
    db: AsyncSession,
    note_id: uuid.UUID,
    user_id: uuid.UUID,
    **updates,
) -> Note | None:
    """Update a note with partial fields.

    Automatically recalculates excerpt and word_count when content changes.
    """
    note = await get_note(db, note_id, user_id)
    if not note:
        return None

    for field, value in updates.items():
        if value is not None and hasattr(note, field):
            setattr(note, field, value)

    # Recalculate derived fields if content changed
    if "content" in updates and updates["content"] is not None:
        note.excerpt = extract_excerpt(note.content)
        note.word_count = count_words(note.content)

    await db.commit()
    await db.refresh(note)

    # Sync markdown file
    try:
        write_note_file(user_id, note.id, note.content)
    except Exception as e:
        logger.warning("Failed to update note file for %s: %s", note.id, e)

    return note


async def delete_note(
    db: AsyncSession,
    note_id: uuid.UUID,
    user_id: uuid.UUID,
) -> bool:
    """Soft-delete a note (sets deleted_at)."""
    note = await get_note(db, note_id, user_id)
    if not note:
        return False

    note.deleted_at = datetime.now(timezone.utc)
    await db.commit()

    # Remove markdown file
    try:
        delete_note_file(user_id, note_id)
    except Exception as e:
        logger.warning("Failed to delete note file for %s: %s", note_id, e)

    return True


async def list_notes(
    db: AsyncSession,
    user_id: uuid.UUID,
    *,
    page: int = 1,
    page_size: int = 20,
    sort: str = "-updated_at",
    filter_pinned: bool | None = None,
    filter_archived: bool = False,
) -> tuple[list[Note], int]:
    """List notes with pagination, sorting, and filtering.

    Returns (notes, total_count).
    """
    # Base filters
    where_clauses = [
        Note.user_id == user_id,
        Note.deleted_at.is_(None),
        Note.is_archived == filter_archived,
    ]
    if filter_pinned is not None:
        where_clauses.append(Note.is_pinned == filter_pinned)

    # Count query
    count_query = select(func.count()).select_from(Note).where(*where_clauses)
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    # Sort
    if sort.startswith("-"):
        order_col = getattr(Note, sort[1:])
        order = order_col.desc()
    else:
        order_col = getattr(Note, sort)
        order = order_col.asc()

    # Pinned items always on top when sorting by time
    query = select(Note).where(*where_clauses)

    if sort in ("-updated_at", "-created_at"):
        query = query.order_by(Note.is_pinned.desc(), order)
    else:
        query = query.order_by(order)

    # Paginate
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)

    result = await db.execute(query)
    notes = list(result.scalars().all())

    return notes, total


async def toggle_pin(
    db: AsyncSession,
    note_id: uuid.UUID,
    user_id: uuid.UUID,
) -> Note | None:
    """Toggle is_pinned flag."""
    note = await get_note(db, note_id, user_id)
    if not note:
        return None

    note.is_pinned = not note.is_pinned
    await db.commit()
    await db.refresh(note)
    return note


async def toggle_archive(
    db: AsyncSession,
    note_id: uuid.UUID,
    user_id: uuid.UUID,
) -> Note | None:
    """Toggle is_archived flag."""
    note = await get_note(db, note_id, user_id)
    if not note:
        return None

    note.is_archived = not note.is_archived
    await db.commit()
    await db.refresh(note)
    return note
