"""Tags CRUD and note-tag association endpoints."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.note import NoteResponse
from app.schemas.tag import TagCreate, TagResponse, TagUpdate
from app.services import note_service, tag_service

router = APIRouter(prefix="/tags", tags=["tags"])


async def _get_user_tag(
    db: AsyncSession, tag_id: uuid.UUID, user_id: uuid.UUID
) -> tag_service.Tag:
    """Fetch a tag with ownership check, or raise 404."""
    tag = await tag_service.get_tag(db, tag_id, user_id)
    if not tag:
        raise HTTPException(
            status_code=404,
            detail={"code": 40401, "message": "Tag not found", "data": None},
        )
    return tag


# ── Tag CRUD ───────────────────────────────────────────────────────


@router.post("", status_code=201)
async def create_tag(
    body: TagCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new tag."""
    # Check uniqueness
    exists = await tag_service.check_tag_name_exists(
        db, current_user.id, body.name
    )
    if exists:
        raise HTTPException(
            status_code=409,
            detail={"code": 40901, "message": "Tag name already exists", "data": None},
        )

    tag = await tag_service.create_tag(
        db,
        current_user.id,
        name=body.name,
        color=body.color,
        description=body.description,
    )
    return {
        "code": 0,
        "message": "ok",
        "data": TagResponse.model_validate(tag).model_dump(mode="json"),
    }


@router.get("")
async def list_tags(
    sort: str = Query("created_at", pattern=r"^(name|created_at|note_count)$"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all tags for the current user."""
    tags = await tag_service.list_tags(db, current_user.id, sort=sort)
    return {
        "code": 0,
        "message": "ok",
        "data": [
            TagResponse.model_validate(t).model_dump(mode="json")
            for t in tags
        ],
    }


@router.get("/{tag_id}")
async def get_tag(
    tag_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a single tag by ID."""
    tag = await _get_user_tag(db, tag_id, current_user.id)
    # Attach note_count
    notes = await tag_service.get_tags_for_note(db, tag_id)
    tag.note_count = len(notes)  # Fix: count actual note_tags
    return {
        "code": 0,
        "message": "ok",
        "data": TagResponse.model_validate(tag).model_dump(mode="json"),
    }


@router.put("/{tag_id}")
async def update_tag(
    tag_id: uuid.UUID,
    body: TagUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a tag (partial update)."""
    await _get_user_tag(db, tag_id, current_user.id)

    # Check name uniqueness if name is being changed
    if body.name is not None:
        exists = await tag_service.check_tag_name_exists(
            db, current_user.id, body.name, exclude_id=tag_id
        )
        if exists:
            raise HTTPException(
                status_code=409,
                detail={
                    "code": 40901,
                    "message": "Tag name already exists",
                    "data": None,
                },
            )

    update_data = body.model_dump(exclude_unset=True)
    tag = await tag_service.update_tag(
        db, tag_id, current_user.id, **update_data
    )
    return {
        "code": 0,
        "message": "ok",
        "data": TagResponse.model_validate(tag).model_dump(mode="json"),
    }


@router.delete("/{tag_id}")
async def delete_tag(
    tag_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a tag (cascade removes note_tag associations)."""
    await _get_user_tag(db, tag_id, current_user.id)
    await tag_service.delete_tag(db, tag_id, current_user.id)
    return {"code": 0, "message": "ok", "data": None}


# ── Note-Tag association endpoints (mounted under /notes/{id}/tags) ──
# These are defined separately and mounted via notes router


async def associate_note_tags(
    note_id: uuid.UUID,
    tag_ids: list[uuid.UUID],
    current_user: User,
    db: AsyncSession,
):
    """Associate tags with a note (batch, idempotent)."""
    note = await note_service.get_note(db, note_id, current_user.id)
    if not note:
        raise HTTPException(
            status_code=404,
            detail={"code": 40401, "message": "Note not found", "data": None},
        )

    await tag_service.add_note_tags(db, note_id, tag_ids, current_user.id)
    await db.commit()

    # Reload note with tags
    note = await note_service.get_note(db, note_id, current_user.id)
    return {
        "code": 0,
        "message": "ok",
        "data": NoteResponse.model_validate(note).model_dump(mode="json"),
    }


async def remove_note_tag(
    note_id: uuid.UUID,
    tag_id: uuid.UUID,
    current_user: User,
    db: AsyncSession,
):
    """Remove a tag association from a note."""
    note = await note_service.get_note(db, note_id, current_user.id)
    if not note:
        raise HTTPException(
            status_code=404,
            detail={"code": 40401, "message": "Note not found", "data": None},
        )

    removed = await tag_service.remove_note_tag(db, note_id, tag_id)
    if not removed:
        raise HTTPException(
            status_code=404,
            detail={
                "code": 40401,
                "message": "Tag association not found",
                "data": None,
            },
        )

    await db.commit()

    # Reload note with tags
    note = await note_service.get_note(db, note_id, current_user.id)
    return {
        "code": 0,
        "message": "ok",
        "data": NoteResponse.model_validate(note).model_dump(mode="json"),
    }
