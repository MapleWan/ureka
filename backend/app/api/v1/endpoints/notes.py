"""Notes CRUD endpoints."""

import uuid

from fastapi import APIRouter, Body, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.note import (
    NoteCreate,
    NoteListItem,
    NoteListResponse,
    NoteResponse,
    NoteUpdate,
)
from app.services import note_service
from app.api.v1.endpoints.tags import associate_note_tags, remove_note_tag
from app.services import attachment_service
from app.schemas.attachment import AttachmentResponse

router = APIRouter(prefix="/notes", tags=["notes"])


async def _get_user_note(
    db: AsyncSession, note_id: uuid.UUID, user_id: uuid.UUID
) -> note_service.Note:
    """Fetch a note with ownership check, or raise 404."""
    note = await note_service.get_note(db, note_id, user_id)
    if not note:
        raise HTTPException(
            status_code=404,
            detail={"code": 40401, "message": "Note not found", "data": None},
        )
    return note


# ── CRUD ──────────────────────────────────────────────────────────


@router.post("", status_code=201)
async def create_note(
    body: NoteCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new note."""
    tag_ids = (
        [uuid.UUID(tid) for tid in body.tag_ids]
        if body.tag_ids
        else None
    )
    category_id = (
        uuid.UUID(body.category_id)
        if body.category_id
        else None
    )
    # 保存 ID（create_note 内部 commit/rollback 会 expire 整个 session 的 ORM 对象）
    uid = current_user.id
    note = await note_service.create_note(
        db, uid, title=body.title, content=body.content,
        tag_ids=tag_ids, category_id=category_id,
        is_indexed=body.is_indexed,
    )
    note_id = note.id
    note = await note_service.get_note(db, note_id, uid)
    return {
        "code": 0,
        "message": "ok",
        "data": NoteResponse.model_validate(note).model_dump(mode="json"),
    }


@router.get("")
async def list_notes(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort: str = Query(
        "-updated_at",
        pattern=r"^-?(updated_at|created_at|title)$",
    ),
    pinned: str | None = Query(None, pattern=r"^(pinned|unpinned)$"),
    archived: bool = Query(False),
    tag_id: str | None = Query(None),
    category_id: str | None = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List notes with pagination, sorting, and filtering."""
    filter_pinned = None
    if pinned == "pinned":
        filter_pinned = True
    elif pinned == "unpinned":
        filter_pinned = False

    filter_tag_id = uuid.UUID(tag_id) if tag_id else None
    filter_category_id = uuid.UUID(category_id) if category_id else None

    notes, total = await note_service.list_notes(
        db,
        current_user.id,
        page=page,
        page_size=page_size,
        sort=sort,
        filter_pinned=filter_pinned,
        filter_archived=archived,
        filter_tag_id=filter_tag_id,
        filter_category_id=filter_category_id,
    )

    return {
        "code": 0,
        "message": "ok",
        "data": NoteListResponse(
            items=[
                NoteListItem.model_validate(n).model_dump(mode="json")
                for n in notes
            ],
            total=total,
            page=page,
            page_size=page_size,
        ).model_dump(),
    }


@router.get("/{note_id}")
async def get_note(
    note_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a single note by ID (includes full content)."""
    note = await _get_user_note(db, note_id, current_user.id)
    return {
        "code": 0,
        "message": "ok",
        "data": NoteResponse.model_validate(note).model_dump(mode="json"),
    }


@router.put("/{note_id}")
async def update_note(
    note_id: uuid.UUID,
    body: NoteUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a note (partial update)."""
    # 保存用户 ID，避免服务层 rollback 后 ORM 对象过期触发异步懒加载。
    user_id = current_user.id
    await _get_user_note(db, note_id, user_id)  # existence check
    update_data = body.model_dump(exclude_unset=True)
    # Convert tag_ids strings to UUIDs
    if "tag_ids" in update_data and update_data["tag_ids"] is not None:
        update_data["tag_ids"] = [uuid.UUID(tid) for tid in update_data["tag_ids"]]
    if "category_id" in update_data and update_data["category_id"] is not None:
        update_data["category_id"] = uuid.UUID(update_data["category_id"])
    note = await note_service.update_note(
        db, note_id, user_id, **update_data
    )
    # Re-fetch with relationships loaded
    note = await note_service.get_note(db, note_id, user_id)
    return {
        "code": 0,
        "message": "ok",
        "data": NoteResponse.model_validate(note).model_dump(mode="json"),
    }


@router.delete("/{note_id}")
async def delete_note(
    note_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Soft-delete a note."""
    await _get_user_note(db, note_id, current_user.id)  # existence check
    await note_service.delete_note(db, note_id, current_user.id)
    return {"code": 0, "message": "ok", "data": None}


# ── Toggle actions ────────────────────────────────────────────────


@router.post("/{note_id}/pin")
async def toggle_pin(
    note_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Toggle pin status of a note."""
    await _get_user_note(db, note_id, current_user.id)
    note = await note_service.toggle_pin(db, note_id, current_user.id)
    return {
        "code": 0,
        "message": "ok",
        "data": NoteResponse.model_validate(note).model_dump(mode="json"),
    }


@router.post("/{note_id}/archive")
async def toggle_archive(
    note_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Toggle archive status of a note."""
    await _get_user_note(db, note_id, current_user.id)
    note = await note_service.toggle_archive(db, note_id, current_user.id)
    return {
        "code": 0,
        "message": "ok",
        "data": NoteResponse.model_validate(note).model_dump(mode="json"),
    }


# ── Tag associations ───────────────────────────────────────────────


@router.post("/{note_id}/tags")
async def add_tags_to_note(
    note_id: uuid.UUID,
    body: dict = Body(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Associate tags with a note (batch, idempotent)."""
    tag_ids = [uuid.UUID(tid) for tid in body.get("tag_ids", [])]
    return await associate_note_tags(note_id, tag_ids, current_user, db)


@router.delete("/{note_id}/tags/{tag_id}")
async def delete_tag_from_note(
    note_id: uuid.UUID,
    tag_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Remove a tag association from a note."""
    return await remove_note_tag(note_id, tag_id, current_user, db)


@router.get("/{note_id}/attachments")
async def list_note_attachments(
    note_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取笔记关联的附件列表。"""
    # Verify note ownership
    await _get_user_note(db, note_id, current_user.id)

    attachments = await attachment_service.list_attachments(
        db, current_user.id, note_id
    )

    items = [
        AttachmentResponse.model_validate(a).model_dump(mode="json")
        for a in attachments
    ]
    return {"code": 0, "message": "ok", "data": items}
