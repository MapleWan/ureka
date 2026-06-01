"""发现引擎 API 端点。

提供四种发现模式：
- GET /rediscover — 今日重发现
- GET /resonate — 灵感共振
- GET /random — 随机邂逅
"""

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.services import discovery_service

router = APIRouter(prefix="/discovery", tags=["discovery"])


@router.get("/rediscover")
async def rediscover(
    count: int = Query(5, ge=3, le=5, description="返回数量（3-5）"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """今日重发现 — 返回时间衰减 + 混合加权推荐的笔记。

    推荐算法综合考虑遗忘时间、置顶状态、字数、标签丰富度。
    返回 3-5 篇你遗忘已久但仍值得回顾的笔记。
    """
    items = await discovery_service.rediscover_notes(
        db, current_user.id, count=count
    )

    return {
        "code": 0,
        "message": "ok",
        "data": {
            "items": items,
            "total": len(items),
        },
    }


@router.get("/resonate")
async def resonate(
    note_id: str = Query(..., description="源笔记 ID"),
    top_k: int = Query(5, ge=1, le=20, description="返回数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """灵感共振 — 返回与指定笔记语义相似的 Top-K 笔记。

    基于 embedding cosine 相似度，推荐语义相关的旧笔记，
    帮助你发现隐藏的知识关联。
    """
    try:
        nid = uuid.UUID(note_id)
    except ValueError:
        return {
            "code": 422,
            "message": "无效的笔记 ID 格式",
            "data": {"items": [], "total": 0},
        }

    items = await discovery_service.resonate_notes(
        db, current_user.id, nid, top_k=top_k
    )

    return {
        "code": 0,
        "message": "ok" if items else "Embedding 生成中，请稍后再试",
        "data": {
            "items": items,
            "total": len(items),
        },
    }


@router.get("/random")
async def random_encounter(
    count: int = Query(1, ge=1, le=5, description="返回数量"),
    exclude: str | None = Query(None, description="逗号分隔的排除 ID 列表"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """随机邂逅 — 返回加权随机的笔记。

    越久未编辑的笔记越容易被选中，帮你重新遇见遗忘的知识。
    可通过 exclude 参数排除近期已展示的笔记。
    """
    exclude_ids = exclude.split(",") if exclude else None

    items = await discovery_service.random_encounter(
        db, current_user.id, count=count, exclude_ids=exclude_ids
    )

    return {
        "code": 0,
        "message": "ok" if items else "知识库还是空的，快去写第一篇笔记吧！",
        "data": {
            "items": items,
            "total": len(items),
        },
    }
