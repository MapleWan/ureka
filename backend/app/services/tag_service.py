"""Tag CRUD service."""

import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.tag import Tag
from app.models.note_tag import NoteTag


async def create_tag(
    db: AsyncSession,
    user_id: uuid.UUID,
    name: str,
    color: str = "#3B82F6",
    description: str | None = None,
) -> Tag:
    """Create a new tag."""
    tag = Tag(
        user_id=user_id,
        name=name,
        color=color,
        description=description,
    )
    db.add(tag)
    await db.commit()
    await db.refresh(tag)
    return tag


async def get_tag(
    db: AsyncSession,
    tag_id: uuid.UUID,
    user_id: uuid.UUID,
) -> Tag | None:
    """Get a single tag by ID, with ownership check."""
    result = await db.execute(
        select(Tag).where(
            Tag.id == tag_id,
            Tag.user_id == user_id,
        )
    )
    return result.scalar_one_or_none()


async def list_tags(
    db: AsyncSession,
    user_id: uuid.UUID,
    sort: str = "created_at",
) -> list[Tag]:
    """List all tags for a user, each with note_count."""
    query = select(Tag).where(Tag.user_id == user_id)

    if sort == "name":
        query = query.order_by(Tag.name.asc())
    elif sort == "note_count":
        query = query.order_by(Tag.name.asc())  # Will sort in Python after counting
    else:
        query = query.order_by(Tag.created_at.desc())

    result = await db.execute(query)
    tags = list(result.scalars().all())

    # Attach note_count for each tag
    for tag in tags:
        count_query = (
            select(func.count())
            .select_from(NoteTag)
            .where(NoteTag.tag_id == tag.id)
        )
        count_result = await db.execute(count_query)
        tag.note_count = count_result.scalar() or 0

    if sort == "note_count":
        tags.sort(key=lambda t: t.note_count, reverse=True)

    return tags


async def update_tag(
    db: AsyncSession,
    tag_id: uuid.UUID,
    user_id: uuid.UUID,
    **updates,
) -> Tag | None:
    """Update a tag with partial fields."""
    tag = await get_tag(db, tag_id, user_id)
    if not tag:
        return None

    for field, value in updates.items():
        if value is not None and hasattr(tag, field):
            setattr(tag, field, value)

    await db.commit()
    await db.refresh(tag)
    return tag


async def delete_tag(
    db: AsyncSession,
    tag_id: uuid.UUID,
    user_id: uuid.UUID,
) -> bool:
    """Delete a tag (cascade deletes note_tags associations)."""
    tag = await get_tag(db, tag_id, user_id)
    if not tag:
        return False

    await db.delete(tag)
    await db.commit()
    return True


async def check_tag_name_exists(
    db: AsyncSession,
    user_id: uuid.UUID,
    name: str,
    exclude_id: uuid.UUID | None = None,
) -> bool:
    """Check if a tag name already exists for the user."""
    query = select(Tag).where(
        Tag.user_id == user_id,
        Tag.name == name,
    )
    if exclude_id:
        query = query.where(Tag.id != exclude_id)

    result = await db.execute(query)
    return result.scalar_one_or_none() is not None


async def set_note_tags(
    db: AsyncSession,
    note_id: uuid.UUID,
    tag_ids: list[uuid.UUID],
    user_id: uuid.UUID,
) -> None:
    """Replace all tag associations for a note (batch set)."""
    # Remove existing associations
    delete_query = select(NoteTag).where(NoteTag.note_id == note_id)
    result = await db.execute(delete_query)
    existing = result.scalars().all()
    for nt in existing:
        await db.delete(nt)

    # Add new associations
    for tag_id in tag_ids:
        # Verify tag belongs to user
        tag = await get_tag(db, tag_id, user_id)
        if tag:
            nt = NoteTag(note_id=note_id, tag_id=tag_id)
            db.add(nt)


async def add_note_tags(
    db: AsyncSession,
    note_id: uuid.UUID,
    tag_ids: list[uuid.UUID],
    user_id: uuid.UUID,
) -> None:
    """Add tag associations to a note (idempotent — skips existing)."""
    for tag_id in tag_ids:
        # Verify tag belongs to user
        tag = await get_tag(db, tag_id, user_id)
        if not tag:
            continue
        # Skip if already associated
        existing_check = await db.execute(
            select(NoteTag).where(
                NoteTag.note_id == note_id,
                NoteTag.tag_id == tag_id,
            )
        )
        if existing_check.scalar_one_or_none():
            continue
        nt = NoteTag(note_id=note_id, tag_id=tag_id)
        db.add(nt)


async def remove_note_tag(
    db: AsyncSession,
    note_id: uuid.UUID,
    tag_id: uuid.UUID,
) -> bool:
    """Remove a single tag association from a note."""
    result = await db.execute(
        select(NoteTag).where(
            NoteTag.note_id == note_id,
            NoteTag.tag_id == tag_id,
        )
    )
    nt = result.scalar_one_or_none()
    if not nt:
        return False
    await db.delete(nt)
    return True


async def get_tags_for_note(
    db: AsyncSession,
    note_id: uuid.UUID,
) -> list[Tag]:
    """Get all tags associated with a note."""
    result = await db.execute(
        select(Tag)
        .join(NoteTag, NoteTag.tag_id == Tag.id)
        .where(NoteTag.note_id == note_id)
        .order_by(Tag.name)
    )
    return list(result.scalars().all())
