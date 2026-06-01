"""RAG 对话 API 端点。

提供对话会话 CRUD、WebSocket 流式对话、历史消息管理。
"""

import json
import uuid

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    WebSocket,
    WebSocketDisconnect,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.chat import (
    ChatSessionCreate,
    ChatSessionDetailResponse,
    ChatSessionResponse,
    ChatMessageResponse,
    ChatMessageListResponse,
    ChatSendRequest,
)
from app.services import chat_service

router = APIRouter(prefix="/chat", tags=["chat"])


# ── Session CRUD ──────────────────────────────────────────────────────────


@router.post("/sessions", status_code=201)
async def create_session(
    body: ChatSessionCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """创建新的对话会话。"""
    session = await chat_service.create_session(
        db, current_user.id, title=body.title
    )

    return {
        "code": 0,
        "message": "ok",
        "data": {
            "id": str(session.id),
            "title": session.title,
            "model": session.model,
            "message_count": 0,
            "created_at": session.created_at,
            "updated_at": session.updated_at,
        },
    }


@router.get("/sessions")
async def list_sessions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取当前用户的所有对话会话列表。"""
    items = await chat_service.list_sessions(db, current_user.id)

    return {
        "code": 0,
        "message": "ok",
        "data": {"items": items, "total": len(items)},
    }


@router.get("/sessions/{session_id}")
async def get_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取对话会话详情。"""
    try:
        sid = uuid.UUID(session_id)
    except ValueError:
        raise HTTPException(
            status_code=422,
            detail={"code": 42201, "message": "无效的会话 ID", "data": None},
        )

    session = await chat_service.get_session(db, sid, current_user.id)
    if not session:
        raise HTTPException(
            status_code=404,
            detail={"code": 40401, "message": "会话不存在", "data": None},
        )

    # 获取消息数量
    from sqlalchemy import func, select
    from app.models.chat_message import ChatMessage

    count_result = await db.execute(
        select(func.count(ChatMessage.id)).where(
            ChatMessage.session_id == session.id
        )
    )
    msg_count = count_result.scalar() or 0

    return {
        "code": 0,
        "message": "ok",
        "data": {
            "id": str(session.id),
            "title": session.title,
            "model": session.model,
            "message_count": msg_count,
            "created_at": session.created_at,
            "updated_at": session.updated_at,
        },
    }


@router.delete("/sessions/{session_id}")
async def delete_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """删除对话会话及其所有消息。"""
    try:
        sid = uuid.UUID(session_id)
    except ValueError:
        raise HTTPException(
            status_code=422,
            detail={"code": 42201, "message": "无效的会话 ID", "data": None},
        )

    deleted = await chat_service.delete_session(db, sid, current_user.id)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail={"code": 40401, "message": "会话不存在", "data": None},
        )

    return {
        "code": 0,
        "message": "ok",
        "data": None,
    }


# ── Messages ──────────────────────────────────────────────────────────────


@router.get("/sessions/{session_id}/messages")
async def get_messages(
    session_id: str,
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(50, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """分页获取对话历史消息。"""
    try:
        sid = uuid.UUID(session_id)
    except ValueError:
        raise HTTPException(
            status_code=422,
            detail={"code": 42201, "message": "无效的会话 ID", "data": None},
        )

    messages, total = await chat_service.get_messages(
        db, sid, current_user.id, page=page, page_size=page_size
    )

    items = []
    for msg in messages:
        items.append({
            "id": str(msg.id),
            "session_id": str(msg.session_id),
            "role": msg.role,
            "content": msg.content,
            "references": msg.references,
            "token_count": msg.token_count,
            "created_at": msg.created_at,
        })

    return {
        "code": 0,
        "message": "ok",
        "data": {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
        },
    }


# ── WebSocket 流式对话 ────────────────────────────────────────────────────


@router.websocket("/sessions/{session_id}/stream")
async def stream_chat(
    websocket: WebSocket,
    session_id: str,
    token: str = Query(...),
):
    """WebSocket 流式对话端点。

    通过 token 查询参数进行认证，支持流式 token 推送和笔记引用返回。

    消息协议：
    - 客户端 → 服务端: {"content": "用户消息"}
    - 服务端 → 客户端: {"type": "token", "content": "..."}
    - 服务端 → 客户端: {"type": "done", "references": [...]}
    - 服务端 → 客户端: {"type": "error", "message": "..."}
    """
    # 认证
    from app.database import async_session_factory
    from app.services.auth_service import decode_token

    try:
        payload = decode_token(token)
        if payload.get("type") != "access":
            await websocket.accept()
            await websocket.send_json({
                "type": "error",
                "message": "认证失败：无效的 token 类型",
            })
            await websocket.close()
            return

        from app.services.auth_service import get_user_by_id

        async with async_session_factory() as db:
            user = await get_user_by_id(db, payload["sub"])
            if not user or not user.is_active:
                await websocket.accept()
                await websocket.send_json({
                    "type": "error",
                    "message": "认证失败：用户不存在或已禁用",
                })
                await websocket.close()
                return

    except Exception:
        await websocket.accept()
        await websocket.send_json({
            "type": "error",
            "message": "认证失败：token 无效或已过期",
        })
        await websocket.close()
        return

    await websocket.accept()

    try:
        sid = uuid.UUID(session_id)
    except ValueError:
        await websocket.send_json({
            "type": "error",
            "message": "无效的会话 ID",
        })
        await websocket.close()
        return

    try:
        while True:
            # 接收客户端消息
            raw = await websocket.receive_text()
            try:
                data = json.loads(raw)
                user_message = data.get("content", "").strip()
            except json.JSONDecodeError:
                await websocket.send_json({
                    "type": "error",
                    "message": "消息格式错误，请发送 JSON: {\"content\": \"...\"}",
                })
                continue

            if not user_message:
                await websocket.send_json({
                    "type": "error",
                    "message": "消息内容不能为空",
                })
                continue

            # 流式生成回复
            async with async_session_factory() as db:
                async for chunk in chat_service.stream_chat_response(
                    db, sid, user.id, user_message
                ):
                    await websocket.send_json(chunk)

    except WebSocketDisconnect:
        pass
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error("WebSocket 对话异常: %s", e)
        try:
            await websocket.send_json({
                "type": "error",
                "message": "服务器内部错误",
            })
        except Exception:
            pass
