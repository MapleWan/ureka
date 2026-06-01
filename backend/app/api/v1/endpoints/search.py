"""搜索 API 端点。

支持三种搜索模式：
- fulltext: PostgreSQL tsvector 全文搜索（默认）
- semantic: pgvector cosine 语义搜索
- hybrid: 全文 + 语义 RRF 融合排序
"""

import uuid

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.search import SearchResponse
from app.services import search_service

router = APIRouter(prefix="/search", tags=["search"])


class SemanticSearchRequest(BaseModel):
    """语义搜索请求体。"""

    query: str = Field(..., min_length=1, max_length=500, description="搜索查询文本")
    top_k: int = Field(default=10, ge=1, le=50, description="返回结果数")


class HybridSearchRequest(BaseModel):
    """混合搜索请求体。"""

    query: str = Field(..., min_length=1, max_length=500, description="搜索查询文本")
    page: int = Field(default=1, ge=1, description="页码")
    page_size: int = Field(default=20, ge=1, le=100, description="每页数量")


@router.get("")
async def search(
    q: str = Query(..., min_length=1, max_length=500, description="搜索关键词"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    type: str = Query("fulltext", description="搜索类型：fulltext / semantic / hybrid"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """统一搜索端点。

    根据 type 参数路由到全文搜索、语义搜索或混合搜索。
    """
    items, total = await search_service.search(
        db,
        current_user.id,
        q,
        type=type,
        page=page,
        page_size=page_size,
    )

    # 构建高亮摘要（仅全文搜索有高亮）
    if type == "fulltext":
        for item in items:
            item["excerpt"] = search_service.highlight_excerpt(
                item.get("excerpt", ""), q
            ) or item.get("excerpt", "")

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


@router.post("/semantic")
async def semantic_search_endpoint(
    body: SemanticSearchRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """语义搜索 — 基于 pgvector cosine 相似度。

    将查询文本向量化后检索 Top-K 语义最相似的笔记。
    """
    items, total = await search_service.search(
        db,
        current_user.id,
        body.query,
        type="semantic",
        page=1,
        page_size=body.top_k,
    )

    return {
        "code": 0,
        "message": "ok",
        "data": {
            "items": items,
            "total": total,
            "page": 1,
            "page_size": body.top_k,
        },
    }


@router.post("/hybrid")
async def hybrid_search_endpoint(
    body: HybridSearchRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """混合搜索 — 全文搜索 + 语义搜索 RRF 融合排序。

    并行执行全文和语义搜索，使用 Reciprocal Rank Fusion 合并排序。
    """
    items, total = await search_service.search(
        db,
        current_user.id,
        body.query,
        type="hybrid",
        page=body.page,
        page_size=body.page_size,
    )

    return {
        "code": 0,
        "message": "ok",
        "data": {
            "items": items,
            "total": total,
            "page": body.page,
            "page_size": body.page_size,
        },
    }
