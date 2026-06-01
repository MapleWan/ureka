"""知识图谱 API 端点。

返回用户知识库的笔记关联网络数据（节点 + 边）。
"""

import re
import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user, get_db
from app.models.note import Note
from app.models.note_embedding import NoteEmbedding
from app.models.note_tag import NoteTag
from app.models.user import User

router = APIRouter(prefix="/graph", tags=["graph"])

# 语义关联阈值（cosine similarity > threshold → 生成 semantic 边）
SEMANTIC_EDGE_THRESHOLD = 0.5


@router.get("")
async def get_graph_data(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取知识图谱数据。

    返回：
    - nodes: 所有笔记节点（note_id, title, is_archived, degree, tags）
    - edges: 关联边（source, target, type[explicit/semantic], weight）
    """
    user_id = current_user.id

    # ── 获取笔记（预加载 note_tags → tag 避免异步懒加载报错） ──────────
    result = await db.execute(
        select(Note)
        .where(
            Note.user_id == user_id,
            Note.deleted_at.is_(None),
        )
        .options(selectinload(Note.note_tags).selectinload(NoteTag.tag))
    )
    notes = list(result.scalars().all())

    if not notes:
        return {
            "code": 0,
            "message": "ok",
            "data": {"nodes": [], "edges": []},
        }

    # ── 构建 title → id 映射（用于解析 [[链接]]） ─────────────────────
    title_to_id: dict[str, uuid.UUID] = {}
    for note in notes:
        title_match = re.match(r"^# (.+)$", note.content, re.MULTILINE)
        if title_match:
            title_to_id[title_match.group(1).strip()] = note.id
        # 也直接用 note.title
        if note.title and note.title not in title_to_id:
            title_to_id[note.title.strip()] = note.id

    # ── 解析显式链接（[[链接]]） ─────────────────────────────────────
    link_pattern = re.compile(r"\[\[([^\]]+)\]\]")
    explicit_edges: set[tuple[uuid.UUID, uuid.UUID]] = set()
    note_degree: dict[uuid.UUID, int] = {note.id: 0 for note in notes}

    for note in notes:
        matches = link_pattern.findall(note.content)
        for match in matches:
            target_id = title_to_id.get(match.strip())
            if target_id is None:
                try:
                    target_id = uuid.UUID(match.strip())
                except ValueError:
                    continue
            if target_id != note.id and target_id in note_degree:
                pair = tuple(sorted([note.id, target_id]))
                if pair not in explicit_edges:
                    explicit_edges.add(pair)
                    note_degree[note.id] += 1
                    note_degree[target_id] += 1

    # ── 解析语义关联 ─────────────────────────────────────────────────
    semantic_edges: set[tuple[uuid.UUID, uuid.UUID]] = []
    note_embeddings = {}

    # 获取所有笔记的 embedding（只取 chunk_index=0）
    result = await db.execute(
        select(NoteEmbedding.note_id, NoteEmbedding.embedding).where(
            NoteEmbedding.note_id.in_([n.id for n in notes]),
            NoteEmbedding.chunk_index == 0,
        )
    )
    for row in result.all():
        note_embeddings[row.note_id] = row.embedding

    # 两两比较 cosine 相似度（笔记量小时可行，大量笔记考虑优化）
    import math
    note_ids = list(note_embeddings.keys())
    for i in range(len(note_ids)):
        for j in range(i + 1, len(note_ids)):
            a_id, b_id = note_ids[i], note_ids[j]
            pair = tuple(sorted([a_id, b_id]))
            # 跳过已有显式链接的配对
            if pair in explicit_edges:
                continue
            a_emb = note_embeddings[a_id]
            b_emb = note_embeddings[b_id]
            if len(a_emb) != len(b_emb):
                continue
            # cosine similarity
            dot = sum(x * y for x, y in zip(a_emb, b_emb))
            norm_a = math.sqrt(sum(x * x for x in a_emb))
            norm_b = math.sqrt(sum(y * y for y in b_emb))
            sim = dot / (norm_a * norm_b) if norm_a > 0 and norm_b > 0 else 0
            if sim > SEMANTIC_EDGE_THRESHOLD:
                semantic_edges.append({
                    "source": str(pair[0]),
                    "target": str(pair[1]),
                    "type": "semantic",
                    "weight": round(sim, 4),
                })

    # ── 构建响应 ──────────────────────────────────────────────────────
    nodes = []
    for note in notes:
        nodes.append({
            "note_id": str(note.id),
            "title": note.title,
            "is_archived": note.is_archived,
            "degree": note_degree.get(note.id, 0),
            "tags": [
                {"id": str(tag.id), "name": tag.name, "color": tag.color}
                for tag in note.tags
            ],
        })

    # 显式边
    edges = []
    for pair in explicit_edges:
        edges.append({
            "source": str(pair[0]),
            "target": str(pair[1]),
            "type": "explicit",
            "weight": 1.0,
        })

    # 语义边
    edges.extend(semantic_edges)

    return {
        "code": 0,
        "message": "ok",
        "data": {
            "nodes": nodes,
            "edges": edges,
        },
    }
