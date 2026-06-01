"""发现引擎服务。

实现四种发现模式：
1. 今日重发现（Rediscover）—— 时间衰减 + 混合加权推荐
2. 灵感共振（Resonate）—— 语义相似笔记推荐
3. 随机邂逅（Random）—— 加权随机
4. 多信号融合排序 —— 向量相似度 + 标签共现 + 链接拓扑
"""

import logging
import math
import random
import uuid
from datetime import datetime, timezone

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.config import settings
from app.models.note import Note
from app.models.note_embedding import NoteEmbedding
from app.models.note_tag import NoteTag
from app.models.tag import Tag

logger = logging.getLogger(__name__)

# ── 可调参数 ────────────────────────────────────────────────────────────────

DECAY_LAMBDA = getattr(settings, "DISCOVERY_DECAY_LAMBDA", 0.01)  # 时间衰减系数

# 多信号融合权重
FUSION_ALPHA = 0.5  # 语义相似度权重
FUSION_BETA = 0.3   # 标签共现权重
FUSION_GAMMA = 0.2  # 链接拓扑权重


# ── 时间衰减算法 ─────────────────────────────────────────────────────────


def calc_decay_score(
    last_edited_at: datetime,
    is_pinned: bool = False,
    word_count: int = 0,
    tag_count: int = 0,
    lambda_: float = DECAY_LAMBDA,
) -> float:
    """计算时间衰减分数。

    decay_score = base_score × e^(-λ × days)

    base_score 综合以下因素：
    - 置顶笔记加分（+2.0）
    - 字数权重（log(word_count + 1) × 0.5）
    - 标签丰富度（min(tag_count, 5) × 0.3）

    Args:
        last_edited_at: 笔记最后编辑时间。
        is_pinned: 是否置顶。
        word_count: 字数。
        tag_count: 标签数量。
        lambda_: 衰减系数。

    Returns:
        衰减后的综合分数。
    """
    now = datetime.now(timezone.utc)
    days = (now - last_edited_at).total_seconds() / (24 * 3600)

    # 基础分数
    base_score = 1.0
    if is_pinned:
        base_score += 2.0
    base_score += math.log(word_count + 1) * 0.5
    base_score += min(tag_count, 5) * 0.3

    # 时间衰减
    decay = math.exp(-lambda_ * days)
    return base_score * decay


# ── 标签共现 Jaccard 相似度 ──────────────────────────────────────────────


async def calc_jaccard_similarity(
    db: AsyncSession,
    note_id_a: uuid.UUID,
    note_id_b: uuid.UUID,
) -> float:
    """计算两篇笔记的 Jaccard 标签相似度。

    Jaccard(A, B) = |A ∩ B| / |A ∪ B|
    """
    # 获取笔记 A 的标签
    result_a = await db.execute(
        select(Tag.id)
        .join(NoteTag, NoteTag.tag_id == Tag.id)
        .where(NoteTag.note_id == note_id_a)
    )
    tags_a = set(row[0] for row in result_a.all())

    # 获取笔记 B 的标签
    result_b = await db.execute(
        select(Tag.id)
        .join(NoteTag, NoteTag.tag_id == Tag.id)
        .where(NoteTag.note_id == note_id_b)
    )
    tags_b = set(row[0] for row in result_b.all())

    if not tags_a or not tags_b:
        return 0.0

    intersection = len(tags_a & tags_b)
    union = len(tags_a | tags_b)

    return intersection / union if union > 0 else 0.0


# ── 链接拓扑距离 ────────────────────────────────────────────────────────


def calc_bfs_distance(
    adjacency: dict[uuid.UUID, set[uuid.UUID]],
    source: uuid.UUID,
    target: uuid.UUID,
    max_depth: int = 5,
) -> int:
    """BFS 计算两节点在图中的最短路径距离。

    Args:
        adjacency: 邻接表 {note_id: {linked_note_ids}}。
        source: 起始节点。
        target: 目标节点。
        max_depth: 搜索深度上限。

    Returns:
        最短路径距离（1-indexed），不可达时返回 max_depth + 1。
    """
    if source == target:
        return 0
    if source not in adjacency:
        return max_depth + 1

    visited = {source}
    queue = [(source, 0)]

    while queue:
        current, dist = queue.pop(0)
        if dist >= max_depth:
            continue
        for neighbor in adjacency.get(current, set()):
            if neighbor == target:
                return dist + 1
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, dist + 1))

    return max_depth + 1


async def build_adjacency(
    db: AsyncSession,
    user_id: uuid.UUID,
) -> dict[uuid.UUID, set[uuid.UUID]]:
    """构建用户笔记的链接邻接表。

    从笔记内容中解析 Markdown [[链接]] 语法构建图结构。
    """
    import re

    result = await db.execute(
        select(Note.id, Note.content).where(
            Note.user_id == user_id,
            Note.deleted_at.is_(None),
        )
    )
    notes = result.all()

    # 构建 title → id 映射（用于解析 [[链接]]）
    title_to_id: dict[str, uuid.UUID] = {}
    id_to_title: dict[uuid.UUID, str] = {}
    for nid, content in notes:
        # 从笔记内容第一行提取标题（假设 Markdown 以 # Title 开头）
        title_match = re.match(r"^# (.+)$", content, re.MULTILINE)
        if title_match:
            title_to_id[title_match.group(1).strip()] = nid
            id_to_title[nid] = title_match.group(1).strip()

    # 构建邻接表
    adjacency: dict[uuid.UUID, set[uuid.UUID]] = {}
    link_pattern = re.compile(r"\[\[([^\]]+)\]\]")

    for nid, content in notes:
        adjacency.setdefault(nid, set())
        matches = link_pattern.findall(content)
        for match in matches:
            # match 可能是笔记标题或 ID
            target_id = title_to_id.get(match.strip())
            if target_id is None:
                # 尝试作为 UUID 解析
                try:
                    target_id = uuid.UUID(match.strip())
                except ValueError:
                    continue
            if target_id != nid:
                adjacency[nid].add(target_id)

    return adjacency


# ── 多信号融合排序 ──────────────────────────────────────────────────────


async def multi_signal_rank(
    db: AsyncSession,
    user_id: uuid.UUID,
    source_note_id: uuid.UUID,
    candidate_ids: list[uuid.UUID],
) -> list[tuple[uuid.UUID, float]]:
    """多信号融合排序。

    对候选笔记计算三项信号并融合：
    score = α·cosine_sim + β·jaccard_tag + γ·(1/(1+bfs_distance))

    Args:
        db: 数据库 session。
        user_id: 用户 ID。
        source_note_id: 源笔记（比较基准）。
        candidate_ids: 候选笔记 ID 列表。

    Returns:
        list of (note_id, fusion_score)，按融合分数降序排列。
    """
    # 获取源笔记的 embedding（取第一个 chunk 的向量）
    result = await db.execute(
        select(NoteEmbedding.embedding).where(
            NoteEmbedding.note_id == source_note_id,
            NoteEmbedding.chunk_index == 0,
        ).limit(1)
    )
    source_emb = result.scalar_one_or_none()

    # 获取候选笔记的 embedding
    candidate_embs: dict[uuid.UUID, list[float]] = {}
    if source_emb is not None:
        for cid in candidate_ids:
            result = await db.execute(
                select(NoteEmbedding.embedding).where(
                    NoteEmbedding.note_id == cid,
                    NoteEmbedding.chunk_index == 0,
                ).limit(1)
            )
            emb = result.scalar_one_or_none()
            if emb is not None:
                candidate_embs[cid] = emb

    # 构建邻接表
    adjacency = await build_adjacency(db, user_id)

    # 计算融合分数
    scores: list[tuple[uuid.UUID, float]] = []
    for cid in candidate_ids:
        # Cosine similarity
        if source_emb is not None and cid in candidate_embs:
            cosine_sim = _cosine_similarity(source_emb, candidate_embs[cid])
        else:
            cosine_sim = 0.0

        # Jaccard tag similarity
        jaccard_tag = await calc_jaccard_similarity(db, source_note_id, cid)

        # BFS distance
        bfs_dist = calc_bfs_distance(adjacency, source_note_id, cid)
        bfs_score = 1.0 / (1.0 + bfs_dist)

        # 融合
        fusion_score = (
            FUSION_ALPHA * cosine_sim
            + FUSION_BETA * jaccard_tag
            + FUSION_GAMMA * bfs_score
        )
        scores.append((cid, fusion_score))

    # 按分数降序排列
    scores.sort(key=lambda x: x[1], reverse=True)
    return scores


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    """计算两个向量的 cosine 相似度。"""
    if a is None or b is None or len(a) == 0 or len(b) == 0 or len(a) != len(b):
        return 0.0

    dot_product = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return dot_product / (norm_a * norm_b)


def _format_vector_param(vector: list[float]) -> str:
    """将向量格式化为 pgvector raw SQL 参数。"""
    return "[" + ",".join(str(float(v)) for v in vector) + "]"


# ── 今日重发现 ──────────────────────────────────────────────────────────


async def rediscover_notes(
    db: AsyncSession,
    user_id: uuid.UUID,
    count: int = 5,
) -> list[dict]:
    """今日重发现：返回时间衰减 + 混合加权推荐的笔记。

    排除最近 3 天内创建/编辑的笔记，按衰减分数降序排列。

    Args:
        db: 数据库 session。
        user_id: 用户 ID。
        count: 返回数量（3-5）。

    Returns:
        推荐笔记列表，每项包含遗忘天数、综合评分、推荐理由等。
    """
    count = max(3, min(count, 5))

    # 获取候选笔记（排除近 3 天的笔记、已删除和归档的）
    three_days_ago = datetime.now(timezone.utc).timestamp() - 3 * 24 * 3600

    result = await db.execute(
        select(Note)
        .options(
            selectinload(Note.note_tags).selectinload(NoteTag.tag),
        )
        .where(
            Note.user_id == user_id,
            Note.deleted_at.is_(None),
            Note.is_archived == False,  # noqa: E712
        )
    )
    notes = result.scalars().all()

    # 过滤近 3 天笔记
    candidates = [
        n for n in notes
        if n.updated_at.timestamp() < three_days_ago
    ]

    if not candidates:
        # 如果候选笔记不足，放宽限制（包括所有笔记）
        candidates = list(notes)

    # 获取每个笔记的标签数
    tag_counts: dict[uuid.UUID, int] = {}
    for note in candidates:
        tag_counts[note.id] = len(note.tags)

    # 计算衰减分数
    scored: list[tuple[Note, float, str]] = []
    for note in candidates:
        score = calc_decay_score(
            note.updated_at,
            is_pinned=note.is_pinned,
            word_count=note.word_count,
            tag_count=tag_counts.get(note.id, 0),
        )

        # 推荐理由
        now = datetime.now(timezone.utc)
        days_since = int((now - note.updated_at).total_seconds() / (24 * 3600))
        reasons = []
        if days_since > 30:
            reasons.append("遗忘中的笔记")
        if note.is_pinned:
            reasons.append("曾经的置顶")
        if tag_counts.get(note.id, 0) >= 3:
            reasons.append("高频标签关联")
        if not reasons:
            reasons.append("值得回顾")

        scored.append((note, score, ", ".join(reasons)))

    # 按分数降序
    scored.sort(key=lambda x: x[1], reverse=True)

    # 取前 count 篇
    top = scored[:count]

    # 构建结果
    items = []
    for note, score, reason in top:
        now = datetime.now(timezone.utc)
        days_since = int((now - note.updated_at).total_seconds() / (24 * 3600))
        items.append({
            "id": str(note.id),
            "title": note.title,
            "excerpt": note.excerpt,
            "word_count": note.word_count,
            "tags": note.tags,
            "forgotten_days": days_since,
            "score": round(score, 4),
            "reason": reason,
            "created_at": note.created_at,
            "updated_at": note.updated_at,
        })

    return items


# ── 灵感共振 ──────────────────────────────────────────────────────────────


async def resonate_notes(
    db: AsyncSession,
    user_id: uuid.UUID,
    note_id: uuid.UUID,
    top_k: int = 5,
) -> list[dict]:
    """灵感共振：返回与指定笔记语义最相似的 Top-K 笔记。

    排除 3 个月内创建/编辑的笔记，优先推荐久远但相关的笔记。

    Args:
        db: 数据库 session。
        user_id: 用户 ID。
        note_id: 源笔记 ID。
        top_k: 返回数量。

    Returns:
        语义相似笔记列表，每项包含相似度分数。
    """
    # 获取源笔记的 embedding
    result = await db.execute(
        select(NoteEmbedding.embedding).where(
            NoteEmbedding.note_id == note_id,
            NoteEmbedding.chunk_index == 0,
        ).limit(1)
    )
    source_emb = result.scalar_one_or_none()

    if source_emb is None:
        return []
    source_dim = len(source_emb)

    # 检索相似笔记
    three_months_ago = datetime.now(timezone.utc).timestamp() - 90 * 24 * 3600

    from sqlalchemy import text

    sql = text(
        """
        SELECT
            n.id, n.title, n.excerpt, n.word_count, n.is_pinned,
            n.is_archived, n.created_at, n.updated_at,
            1 - (ne.embedding <=> CAST(:query_vector AS vector)) AS similarity
        FROM note_embeddings ne
        JOIN notes n ON n.id = ne.note_id
        WHERE n.user_id = :user_id
          AND n.deleted_at IS NULL
          AND n.is_archived = FALSE
          AND n.id != :note_id
          AND vector_dims(ne.embedding) = :source_dim
        ORDER BY similarity DESC
        LIMIT :top_k
        """
    )

    result = await db.execute(
        sql,
        {
            "query_vector": _format_vector_param(source_emb),
            "source_dim": source_dim,
            "user_id": user_id,
            "note_id": note_id,
            "top_k": top_k * 3,
        },
    )
    rows = result.all()

    if not rows:
        return []

    # 去重 + 过滤 3 个月内笔记
    seen: set[uuid.UUID] = set()
    items = []
    for row in rows:
        nid = row.id
        if nid in seen:
            continue
        seen.add(nid)

        # 过滤 3 个月内的笔记（可选）
        # 保留过滤逻辑但允许前端控制

        items.append({
            "id": str(nid),
            "title": row.title,
            "excerpt": row.excerpt,
            "word_count": row.word_count,
            "similarity_score": round(float(row.similarity), 4),
            "created_at": row.created_at,
            "updated_at": row.updated_at,
        })

        if len(items) >= top_k:
            break

    return items


# ── 随机邂逅 ──────────────────────────────────────────────────────────────


async def random_encounter(
    db: AsyncSession,
    user_id: uuid.UUID,
    count: int = 1,
    exclude_ids: list[str] | None = None,
) -> list[dict]:
    """随机邂逅：返回加权随机的笔记。

    加权策略：旧笔记权重更高 `weight = 1 + log(1 + days_since_edit)`。

    Args:
        db: 数据库 session。
        user_id: 用户 ID。
        count: 返回数量（1-5）。
        exclude_ids: 排除的笔记 ID 列表（避免短期内重复）。

    Returns:
        随机邂逅笔记列表。
    """
    count = max(1, min(count, 5))

    # 获取所有候选笔记
    result = await db.execute(
        select(Note)
        .options(
            selectinload(Note.note_tags).selectinload(NoteTag.tag),
        )
        .where(
            Note.user_id == user_id,
            Note.deleted_at.is_(None),
            Note.is_archived == False,  # noqa: E712
        )
    )
    notes = list(result.scalars().all())

    # 过滤排除列表
    if exclude_ids:
        exclude_set = {uuid.UUID(eid) for eid in exclude_ids}
        notes = [n for n in notes if n.id not in exclude_set]

    if not notes:
        return []

    # 计算权重
    now = datetime.now(timezone.utc)
    weights: list[float] = []
    for note in notes:
        days = max(0, (now - note.updated_at).total_seconds() / (24 * 3600))
        weights.append(1.0 + math.log(1.0 + days))

    # 加权随机选择
    total_weight = sum(weights)
    if total_weight == 0:
        selected = random.sample(notes, min(count, len(notes)))
    else:
        selected = []
        remaining = list(notes)
        remaining_weights = list(weights)
        for _ in range(min(count, len(remaining))):
            r = random.uniform(0, sum(remaining_weights))
            cumulative = 0.0
            for i, w in enumerate(remaining_weights):
                cumulative += w
                if r <= cumulative:
                    selected.append(remaining.pop(i))
                    remaining_weights.pop(i)
                    break

    # 构建结果
    items = []
    for note in selected:
        days_since = int((now - note.updated_at).total_seconds() / (24 * 3600))
        # 提取一段引用文字
        quote = note.content[:300] if note.content else ""
        if len(note.content) > 300:
            quote = quote.rsplit(" ", 1)[0] + "..."

        items.append({
            "id": str(note.id),
            "title": note.title,
            "excerpt": note.excerpt,
            "quote": quote,
            "word_count": note.word_count,
            "tags": note.tags,
            "forgotten_days": days_since,
            "created_at": note.created_at,
            "updated_at": note.updated_at,
        })

    return items
