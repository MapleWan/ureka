"""全文搜索服务。

使用 jieba 中文分词 + PostgreSQL tsvector 实现全文搜索。
"""

import logging
import re
import uuid

import jieba
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.note import Note
from app.models.note_tag import NoteTag
from app.models.tag import Tag

logger = logging.getLogger(__name__)

# ── 中文分词 ─────────────────────────────────────────────────────────


def tokenize_for_search(text_str: str) -> str:
    """对文本进行 jieba 分词，返回空格分隔的 token 字符串。

    对英文保留原始词汇，对中文进行分词，混合文本同时处理。
    """
    if not text_str:
        return ""
    # jieba.cut 返回分词后的列表，用空格连接
    tokens = jieba.cut(text_str)
    return " ".join(tokens)


# ── tsvector 生成 ────────────────────────────────────────────────────


def build_search_vector(title: str, excerpt: str, content: str) -> str:
    """构建加权 tsvector 字符串。

    标题权重 3×，摘要权重 2×，正文权重 1×。
    通过重复 token 来实现 A 值加权。
    使用 setweight 为不同字段赋予不同权重：
      - title → 'A' (权重最高)
      - excerpt → 'B'
      - content → 'C' (权重最低)

    返回可直接用于 to_tsvector 的表达式字符串。
    """
    # 对三个字段分别分词
    title_tokens = tokenize_for_search(title)
    excerpt_tokens = tokenize_for_search(excerpt)
    content_tokens = tokenize_for_search(content)

    parts = []
    if title_tokens.strip():
        parts.append(
            f"setweight(to_tsvector('simple', '{_escape_sql(title_tokens)}'), 'A')"
        )
    if excerpt_tokens.strip():
        parts.append(
            f"setweight(to_tsvector('simple', '{_escape_sql(excerpt_tokens)}'), 'B')"
        )
    if content_tokens.strip():
        parts.append(
            f"setweight(to_tsvector('simple', '{_escape_sql(content_tokens)}'), 'C')"
        )

    if not parts:
        return ""

    return " || ".join(parts)


def _escape_sql(value: str) -> str:
    """转义 SQL 字符串中的单引号。"""
    return value.replace("'", "''")


def build_search_vector_value(title: str, excerpt: str, content: str) -> str:
    """构建用于 PostgreSQL 的 tsvector 文本表达式。

    采用 A 值加权方案：标题 token 重复 3 遍，摘要 2 遍，正文 1 遍。
    使用 to_tsvector('simple', ...) 以保留所有 jieba 分词结果。
    """
    title_tokens = tokenize_for_search(title)
    excerpt_tokens = tokenize_for_search(excerpt)
    content_tokens = tokenize_for_search(content)

    weighted_parts = []
    if title_tokens.strip():
        # 标题 token 重复 3 遍以增加权重
        repeated = " ".join([title_tokens] * 3)
        weighted_parts.append(repeated)
    if excerpt_tokens.strip():
        # 摘要 token 重复 2 遍
        repeated = " ".join([excerpt_tokens] * 2)
        weighted_parts.append(repeated)
    if content_tokens.strip():
        weighted_parts.append(content_tokens)

    if not weighted_parts:
        return ""

    combined = " ".join(weighted_parts)
    return combined


# ── 查询构建与执行 ────────────────────────────────────────────────────


async def search_notes(
    db: AsyncSession,
    user_id: uuid.UUID,
    query: str,
    *,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[Note], int]:
    """全文搜索笔记。

    使用 plainto_tsquery + ts_rank 进行排序，
    过滤已删除和归档笔记，并限定为当前用户。
    """
    if not query or not query.strip():
        return [], 0

    # 对查询词进行 jieba 分词
    tokenized_query = tokenize_for_search(query.strip())
    if not tokenized_query:
        return [], 0

    # 构建 tsquery（使用 simple 配置以匹配 jieba 分词）
    tsquery_expr = func.plainto_tsquery(text("'simple'"), tokenized_query)

    # 构建基础查询条件
    base_conditions = [
        Note.user_id == user_id,
        Note.deleted_at.is_(None),
        Note.is_archived == False,  # noqa: E712
        Note.search_vector != None,  # noqa: E711
    ]

    # 计数查询
    count_query = (
        select(func.count())
        .select_from(Note)
        .where(*base_conditions)
        .where(Note.search_vector.op("@@")(tsquery_expr))
    )
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    if total == 0:
        return [], 0

    # 搜索结果查询（带相关性排序和关联预加载）
    rank_expr = func.ts_rank(Note.search_vector, tsquery_expr)

    search_query = (
        select(Note, rank_expr.label("rank"))
        .options(
            selectinload(Note.note_tags).selectinload(NoteTag.tag),
            selectinload(Note.category),
        )
        .where(*base_conditions)
        .where(Note.search_vector.op("@@")(tsquery_expr))
        .order_by(rank_expr.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    result = await db.execute(search_query)
    rows = result.all()

    # 提取 Note 对象（已预加载 tags 和 category）
    notes = [row[0] for row in rows]

    return notes, total


async def update_note_search_vector(
    db: AsyncSession, note_id: uuid.UUID, title: str, excerpt: str, content: str
) -> None:
    """更新笔记的 search_vector 列。

    使用原生 SQL 以支持 to_tsvector 函数调用。
    """
    weighted_text = build_search_vector_value(title, excerpt, content)

    if weighted_text:
        stmt = text(
            """
            UPDATE notes
            SET search_vector = to_tsvector('simple', :weighted_text)
            WHERE id = :note_id
            """
        )
        await db.execute(
            stmt,
            {"weighted_text": weighted_text, "note_id": note_id},
        )
    else:
        # 无内容时设为 NULL
        stmt = text(
            """
            UPDATE notes
            SET search_vector = NULL
            WHERE id = :note_id
            """
        )
        await db.execute(stmt, {"note_id": note_id})

    await db.commit()


# ── 高亮摘要 ─────────────────────────────────────────────────────────


# ── 语义搜索 ──────────────────────────────────────────────────────────


def _format_vector_param(vector: list[float]) -> str:
    """将向量格式化为 pgvector raw SQL 参数。"""
    return "[" + ",".join(str(float(v)) for v in vector) + "]"


async def semantic_search(
    db: AsyncSession,
    user_id: uuid.UUID,
    query: str,
    *,
    top_k: int = 10,
    provider_name: str = "",
    api_key: str = "",
    base_url: str = "",
    model: str = "",
) -> list[tuple["Note", float]]:
    """语义搜索：查询向量化 → pgvector cosine 相似度检索。

    对 query 生成 embedding，在 note_embeddings 表中做 cosine 相似度搜索，
    返回 Top-K 笔记及其相似度分数。仅检索 is_indexed=True 的笔记。

    Args:
        db: 数据库 session。
        user_id: 当前用户 ID。
        query: 搜索查询文本。
        top_k: 返回结果数上限。
        provider_name: Embedding provider 名称，留空使用全局配置。
        api_key: API Key，留空使用全局配置或用户偏好。
        base_url: 自定义端点，留空使用默认。
        model: Embedding 模型，留空使用默认。

    Returns:
        list of (Note, similarity_score)，按相似度降序排列。
    """
    from app.services.ai_service import get_embed_provider

    if not query or not query.strip():
        return []

    try:
        provider = get_embed_provider(
            provider_name=provider_name,
            api_key=api_key,
            base_url=base_url,
            model=model,
        )
        embedding_result = await provider.embed([query.strip()])
        query_vector = embedding_result[0]
        query_dim = len(query_vector)
    except Exception as e:
        logger.error("语义搜索 query embedding 生成失败: %s", e)
        return []

    # pgvector cosine 相似度检索（仅检索开启索引的笔记）
    from sqlalchemy import text

    sql = text(
        """
        SELECT
            n.id,
            n.title,
            n.excerpt,
            n.word_count,
            n.is_pinned,
            n.is_archived,
            n.created_at,
            n.updated_at,
            1 - (ne.embedding <=> CAST(:query_vector AS vector)) AS similarity
        FROM note_embeddings ne
        JOIN notes n ON n.id = ne.note_id
        WHERE n.user_id = :user_id
          AND n.deleted_at IS NULL
          AND n.is_archived = FALSE
          AND n.is_indexed = TRUE
          AND vector_dims(ne.embedding) = :query_dim
        ORDER BY similarity DESC
        LIMIT :top_k
        """
    )

    result = await db.execute(
        sql,
        {
            "query_vector": _format_vector_param(query_vector),
            "query_dim": query_dim,
            "user_id": user_id,
            "top_k": top_k,
        },
    )
    rows = result.all()

    if not rows:
        return []

    # 去重：同一篇笔记的多个 chunk 只保留最高分
    seen: set[uuid.UUID] = set()
    deduped: list[tuple["Note", float]] = []
    for row in rows:
        note_id = row.id
        if note_id in seen:
            continue
        seen.add(note_id)

        from app.models.note import Note

        note = Note(
            id=note_id,
            title=row.title,
            excerpt=row.excerpt,
            word_count=row.word_count,
            is_pinned=row.is_pinned,
            is_archived=row.is_archived,
            created_at=row.created_at,
            updated_at=row.updated_at,
        )
        deduped.append((note, float(row.similarity)))

    return deduped


# ── 混合搜索 ──────────────────────────────────────────────────────────


async def hybrid_search(
    db: AsyncSession,
    user_id: uuid.UUID,
    query: str,
    *,
    page: int = 1,
    page_size: int = 20,
    rrf_k: int = 60,
) -> tuple[list[dict], int]:
    """混合搜索：全文搜索 + 语义搜索，RRF 融合排序。

    并行执行全文搜索和语义搜索，使用 Reciprocal Rank Fusion
    合并两个结果列表，返回融合排序后的结果。

    Args:
        db: 数据库 session。
        user_id: 当前用户 ID。
        query: 搜索查询文本。
        page: 页码。
        page_size: 每页数量。
        rrf_k: RRF 平滑参数（默认 60）。

    Returns:
        (items, total) — items 为结果字典列表，total 为总数。
    """
    import asyncio

    # 并行执行两种搜索
    fulltext_result: tuple[list, int] = ([], 0)
    semantic_result: list = []

    async def _fulltext():
        nonlocal fulltext_result
        try:
            fulltext_result = await search_notes(
                db, user_id, query, page=1, page_size=100
            )
        except Exception as e:
            logger.warning("混合搜索 — 全文搜索失败: %s", e)

    async def _semantic():
        nonlocal semantic_result
        try:
            semantic_result = await semantic_search(
                db, user_id, query, top_k=50
            )
        except Exception as e:
            logger.warning("混合搜索 — 语义搜索失败: %s", e)

    await asyncio.gather(_fulltext(), _semantic())

    ft_notes, ft_total = fulltext_result

    # RRF 融合
    # rank 从 1 开始
    ft_ranks: dict[uuid.UUID, int] = {}
    for i, note in enumerate(ft_notes):
        ft_ranks[note.id] = i + 1

    sem_ranks: dict[uuid.UUID, int] = {}
    for i, (note, _score) in enumerate(semantic_result):
        sem_ranks[note.id] = i + 1

    # 计算 RRF 分数
    all_note_ids = set(ft_ranks.keys()) | set(sem_ranks.keys())
    rrf_scores: dict[uuid.UUID, float] = {}
    for nid in all_note_ids:
        ft_rank = ft_ranks.get(nid, len(ft_notes) + 1)
        sem_rank = sem_ranks.get(nid, len(semantic_result) + 1)
        rrf_scores[nid] = (1.0 / (rrf_k + ft_rank)) + (1.0 / (rrf_k + sem_rank))

    # 按 RRF 分数降序排列
    sorted_ids = sorted(rrf_scores.keys(), key=lambda x: rrf_scores[x], reverse=True)

    total = len(sorted_ids)

    # 分页
    offset = (page - 1) * page_size
    page_ids = sorted_ids[offset : offset + page_size]

    # 构建结果
    # 从全文搜索结果中获取完整 Note 对象
    ft_map: dict[uuid.UUID, "Note"] = {}
    for note in ft_notes:
        ft_map[note.id] = note

    sem_map: dict[uuid.UUID, "Note"] = {}
    sem_score_map: dict[uuid.UUID, float] = {}
    for note, score in semantic_result:
        sem_map[note.id] = note
        sem_score_map[note.id] = score

    items = []
    for nid in page_ids:
        note = ft_map.get(nid) or sem_map.get(nid)
        if note is None:
            continue
        match_types = []
        if nid in ft_ranks:
            match_types.append("fulltext")
        if nid in sem_ranks:
            match_types.append("semantic")

        items.append({
            "id": str(nid),
            "title": note.title,
            "excerpt": note.excerpt,
            "word_count": note.word_count,
            "is_pinned": note.is_pinned,
            "is_archived": note.is_archived,
            "created_at": note.created_at,
            "updated_at": note.updated_at,
            "similarity_score": sem_score_map.get(nid),
            "rrf_score": rrf_scores[nid],
            "match_types": match_types,
        })

    return items, total


# ── 统一搜索入口 ──────────────────────────────────────────────────────


async def search(
    db: AsyncSession,
    user_id: uuid.UUID,
    query: str,
    *,
    type: str = "fulltext",
    page: int = 1,
    page_size: int = 20,
):
    """统一搜索入口，根据 type 参数路由到不同的搜索方法。

    Args:
        db: 数据库 session。
        user_id: 当前用户 ID。
        query: 搜索查询文本。
        type: 搜索类型 — "fulltext"、"semantic"、"hybrid"。
        page: 页码。
        page_size: 每页数量。

    Returns:
        (items, total) 元组。
    """
    if type == "semantic":
        results = await semantic_search(db, user_id, query, top_k=page_size * page)
        total = len(results)
        offset = (page - 1) * page_size
        page_results = results[offset : offset + page_size]
        items = []
        for note, score in page_results:
            items.append({
                "id": str(note.id),
                "title": note.title,
                "excerpt": getattr(note, "excerpt", ""),
                "word_count": getattr(note, "word_count", 0),
                "is_pinned": getattr(note, "is_pinned", False),
                "is_archived": getattr(note, "is_archived", False),
                "created_at": getattr(note, "created_at", None),
                "updated_at": getattr(note, "updated_at", None),
                "similarity_score": score,
                "match_types": ["semantic"],
            })
        return items, total
    elif type == "hybrid":
        return await hybrid_search(db, user_id, query, page=page, page_size=page_size)
    else:
        # fulltext
        notes, total = await search_notes(
            db, user_id, query, page=page, page_size=page_size
        )
        items = []
        for note in notes:
            items.append({
                "id": str(note.id),
                "title": note.title,
                "excerpt": note.excerpt,
                "word_count": note.word_count,
                "is_pinned": note.is_pinned,
                "is_archived": note.is_archived,
                "created_at": note.created_at,
                "updated_at": note.updated_at,
                "match_types": ["fulltext"],
            })
        return items, total


def highlight_excerpt(content: str, query: str, max_length: int = 200) -> str:
    """在文本中高亮搜索关键词，返回带 <mark> 标签的摘要片段。

    提取首次匹配位置周围的文本片段，对匹配词进行高亮。
    """
    if not content or not query:
        return content[:max_length] if content else ""

    # 对查询词进行 jieba 分词以获取搜索 token
    tokens = list(jieba.cut(query.strip()))
    # 过滤空 token
    tokens = [t.strip() for t in tokens if t.strip()]
    if not tokens:
        return content[:max_length]

    # 在 content 中查找首个匹配的 token
    first_match_pos = -1
    first_match_len = 0
    for token in tokens:
        pos = content.lower().find(token.lower())
        if pos != -1 and (first_match_pos == -1 or pos < first_match_pos):
            first_match_pos = pos
            first_match_len = len(token)

    if first_match_pos == -1:
        return content[:max_length]

    # 提取匹配位置周围的片段
    context_radius = max_length // 2
    start = max(0, first_match_pos - context_radius)
    end = min(len(content), first_match_pos + first_match_len + context_radius)

    snippet = content[start:end]
    if start > 0:
        snippet = "..." + snippet
    if end < len(content):
        snippet = snippet + "..."

    # 对所有 token 进行高亮标记
    for token in tokens:
        # 不区分大小写的替换
        pattern = re.compile(re.escape(token), re.IGNORECASE)
        snippet = pattern.sub(lambda m: f"<mark>{m.group()}</mark>", snippet)

    return snippet
