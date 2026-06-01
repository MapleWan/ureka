"""搜索 API 端点。"""

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.note import NoteListItem
from app.schemas.search import SearchResponse
from app.services import search_service

router = APIRouter(prefix="/search", tags=["search"])


@router.get("")
async def search(
    q: str = Query(..., min_length=1, max_length=200, description="搜索关键词"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    type: str = Query("fulltext", description="搜索类型（预留扩展）"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """全文搜索笔记。

    使用 PostgreSQL tsvector + jieba 中文分词进行搜索，
    按相关性（ts_rank）排序，返回高亮摘要。
    """
    notes, total = await search_service.search_notes(
        db,
        current_user.id,
        q,
        page=page,
        page_size=page_size,
    )

    if not notes:
        return {
            "code": 0,
            "message": "ok",
            "data": SearchResponse(
                items=[],
                total=0,
                page=page,
                page_size=page_size,
            ).model_dump(mode="json"),
        }

    # 构建结果项（带高亮摘要）
    items = []
    for note in notes:
        # 对每篇笔记生成高亮摘要
        highlighted_excerpt = search_service.highlight_excerpt(
            note.content, q
        ) or note.excerpt

        item = NoteListItem(
            id=str(note.id),
            title=note.title,
            excerpt=highlighted_excerpt,
            word_count=note.word_count,
            is_pinned=note.is_pinned,
            is_archived=note.is_archived,
            tags=note.tags,
            category=(
                note.category
                if note.category
                else None
            ),
            created_at=note.created_at,
            updated_at=note.updated_at,
        )
        items.append(item.model_dump(mode="json"))

    return {
        "code": 0,
        "message": "ok",
        "data": SearchResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
        ).model_dump(mode="json"),
    }
