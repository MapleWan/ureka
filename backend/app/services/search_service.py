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
