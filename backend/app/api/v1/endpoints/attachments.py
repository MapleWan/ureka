"""附件 API 端点。"""

import uuid

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.attachment import AttachmentResponse
from app.services import attachment_service

router = APIRouter(prefix="/attachments", tags=["attachments"])


@router.post("", status_code=201)
async def upload_attachment(
    file: UploadFile = File(..., description="要上传的文件"),
    note_id: str | None = Query(None, description="关联的笔记 ID"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """上传附件。

    接收 multipart/form-data 文件上传，存储到文件系统并创建 DB 记录。
    图片文件限制 10MB，其他文件限制 50MB。
    同用户上传相同 MD5 的文件会去重复用已有文件。
    """
    note_uuid = None
    if note_id:
        try:
            note_uuid = uuid.UUID(note_id)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail={"code": 40001, "message": "无效的 note_id 格式", "data": None},
            )

    try:
        attachment = await attachment_service.upload_attachment(
            db, current_user.id, file, note_uuid
        )
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail={"code": 40002, "message": str(e), "data": None},
        )

    data = AttachmentResponse.model_validate(attachment).model_dump(mode="json")
    return {"code": 0, "message": "ok", "data": data}


@router.get("/{attachment_id}/download")
async def download_attachment(
    attachment_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """下载附件（返回文件流）。"""
    try:
        aid = uuid.UUID(attachment_id)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail={"code": 40001, "message": "无效的 attachment_id 格式", "data": None},
        )

    path, original_name, mime_type = (
        await attachment_service.get_attachment_download_path(db, aid, current_user.id)
    )

    if path is None:
        raise HTTPException(
            status_code=404,
            detail={"code": 40401, "message": "附件不存在", "data": None},
        )

    return FileResponse(
        path=path,
        media_type=mime_type,
        filename=original_name,
        content_disposition_type="inline" if mime_type and mime_type.startswith("image/") else "attachment",
    )


@router.delete("/{attachment_id}")
async def delete_attachment(
    attachment_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """删除附件。"""
    try:
        aid = uuid.UUID(attachment_id)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail={"code": 40001, "message": "无效的 attachment_id 格式", "data": None},
        )

    deleted = await attachment_service.delete_attachment(db, aid, current_user.id)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail={"code": 40401, "message": "附件不存在", "data": None},
        )

    return {"code": 0, "message": "ok", "data": None}


@router.get("")
async def list_attachments(
    note_id: str | None = Query(None, description="按笔记 ID 过滤"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取附件列表，可按笔记 ID 过滤。"""
    note_uuid = None
    if note_id:
        try:
            note_uuid = uuid.UUID(note_id)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail={"code": 40001, "message": "无效的 note_id 格式", "data": None},
            )

    attachments = await attachment_service.list_attachments(
        db, current_user.id, note_uuid
    )

    items = [
        AttachmentResponse.model_validate(a).model_dump(mode="json")
        for a in attachments
    ]
    return {"code": 0, "message": "ok", "data": items}
