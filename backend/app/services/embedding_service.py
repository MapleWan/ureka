"""Embedding 生成服务。

负责文本分块、调用 AI Provider 生成 embedding、写入 pgvector 存储，
以及异步 Pipeline 和全量重建功能。
"""

import logging
import re
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.note_embedding import NoteEmbedding
from app.services.ai_service import get_embed_provider, PROVIDER_REGISTRY, ProviderConfig

if TYPE_CHECKING:
    from app.models.note import Note

logger = logging.getLogger(__name__)

# ── Token 估算 ──────────────────────────────────────────────────────────────
# 粗略估算：中文 1 字符 ≈ 1.5 tokens，英文 1 单词 ≈ 1.3 tokens。
# 使用简单策略：平均 1 字符 ≈ 0.5 tokens。


def _estimate_tokens(text: str) -> int:
    """估算文本的 token 数量（粗略值）。"""
    return max(1, int(len(text) * 0.5))


# ── 文本分块 ────────────────────────────────────────────────────────────────

# 默认分块参数
CHUNK_SIZE = 512  # tokens
CHUNK_OVERLAP = 50  # tokens
# 512 tokens ≈ 1024 chars（按 0.5 token/char 换算）


def chunk_text(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> list[str]:
    """按 Markdown 结构边界对文本分块。

    优先以 ``\\n\\n``（段落）和 ``## ``（标题）为断点，
    chunk_size 和 overlap 以 token 数估算（约 2 chars/token）。
    代码块（\`\`\` 包裹区域）不截断。

    Args:
        text: 待分块的原始文本。
        chunk_size: 每个 chunk 的估算 token 上限。
        overlap: 相邻 chunk 间的重叠 token 数。

    Returns:
        分块后的文本列表。空文本返回空列表。
    """
    if not text or not text.strip():
        return []

    # 按 chars 估算
    max_chars = chunk_size * 2  # ~1024 chars per 512 tokens
    overlap_chars = overlap * 2  # ~100 chars per 50 tokens

    if len(text) <= max_chars:
        return [text]

    # 按段落分割
    paragraphs = _split_by_boundaries(text)

    chunks: list[str] = []
    current_chunk: list[str] = []
    current_len = 0

    for para in paragraphs:
        para_len = len(para)

        # 如果当前 chunk 加上新段落会超过上限
        if current_len + para_len > max_chars and current_chunk:
            chunks.append("\n\n".join(current_chunk))

            # 重叠：保留最后一个段落
            if overlap_chars > 0 and len(current_chunk) >= 1:
                last_para = current_chunk[-1]
                current_chunk = [last_para] if len(last_para) <= overlap_chars else []
                current_len = len(last_para) if len(last_para) <= overlap_chars else 0
            else:
                current_chunk = []
                current_len = 0

        current_chunk.append(para)
        current_len += para_len

    # 最后一个 chunk
    if current_chunk:
        chunks.append("\n\n".join(current_chunk))

    return chunks or [text]


def _split_by_boundaries(text: str) -> list[str]:
    """按 Markdown 结构边界分割文本。

    优先分割点：
    1. ``## `` 标题边界
    2. ``\\n\\n`` 段落边界
    3. ``\\n`` 行边界（fallback）

    代码块（\`\`\` 之间）作为整体保留。
    """
    # 提取代码块，替换为占位符
    code_blocks: list[str] = []
    code_pattern = re.compile(r"```[\s\S]*?```", re.MULTILINE)

    def _save_code(m: re.Match) -> str:
        code_blocks.append(m.group())
        return f"__CODE_BLOCK_{len(code_blocks) - 1}__"

    processed = code_pattern.sub(_save_code, text)

    # 按标题边界分割
    sections = re.split(r"\n(?=## )", processed)

    # 再按段落边界分割每个 section
    paragraphs: list[str] = []
    for section in sections:
        paras = re.split(r"\n\n+", section)
        # 过滤空段落
        paras = [p.strip() for p in paras if p.strip()]
        paragraphs.extend(paras)

    # 恢复代码块
    restored: list[str] = []
    for para in paragraphs:
        for i, cb in enumerate(code_blocks):
            para = para.replace(f"__CODE_BLOCK_{i}__", cb)
        restored.append(para)

    return restored


# ── Embedding 生成与存储 ──────────────────────────────────────────────────


async def generate_embeddings_for_note(
    db: AsyncSession,
    note_id: uuid.UUID,
    title: str,
    content: str,
    user_id: uuid.UUID | None = None,
) -> int:
    """为笔记生成并存储 embedding。

    将标题和正文合并后分块，对每个 chunk 调用 AI Provider 生成向量，
    写入 note_embeddings 表。先删除旧记录再写入新记录。

    Args:
        db: 数据库 session。
        note_id: 笔记 ID。
        title: 笔记标题。
        content: 笔记正文。
        user_id: 用户 ID（用于读取用户 Embedding Provider 偏好）。

    Returns:
        生成的 chunk 数量。返回 0 表示跳过（如 AI 未配置）。
    """
    # 合并标题和正文（标题权重更高：放在开头）
    full_text = f"{title}\n\n{content}" if title else content
    chunks = chunk_text(full_text)

    if not chunks:
        raise ValueError("笔记内容为空，无法生成 embedding")

    # 删除旧的 embedding 记录
    await db.execute(
        delete(NoteEmbedding).where(NoteEmbedding.note_id == note_id)
    )
    await db.commit()

    # 读取用户 Embedding Provider 偏好
    embed_provider_name = ""
    embed_api_key = ""
    embed_base_url = ""
    embed_model = ""
    if user_id:
        from app.models.user_preference import UserPreference as UPref
        result = await db.execute(
            select(UPref).where(UPref.user_id == user_id)
        )
        prefs = result.scalar_one_or_none()
        if prefs:
            embed_provider_name = prefs.embed_provider or ""
            embed_api_key = prefs.embed_api_key or ""
            embed_base_url = prefs.embed_base_url or ""
            embed_model = prefs.embed_model or ""

    # 检查是否有可用的 API Key
    if not embed_api_key and not settings.AI_API_KEY and embed_provider_name not in ("ollama", ""):
        provider_label = PROVIDER_REGISTRY.get(embed_provider_name, ProviderConfig(name="", label="未知", base_url="", chat_model="", embed_model="")).label if embed_provider_name else "默认"
        raise ValueError(f"Embedding 未配置 API Key（Provider: {provider_label}），请在设置 → AI 配置中填写 Embedding API Key")

    # 生成 embedding（异常透传到调用方处理，以便展示具体错误）
    provider = get_embed_provider(
        provider_name=embed_provider_name,
        api_key=embed_api_key,
        base_url=embed_base_url,
        model=embed_model,
    )
    embeddings = await provider.embed(chunks)

    # 验证并记录实际维度
    actual_dim = len(embeddings[0]) if embeddings else 0
    expected_dim = (
        PROVIDER_REGISTRY.get(embed_provider_name).embed_dimension
        if embed_provider_name and PROVIDER_REGISTRY.get(embed_provider_name)
        else 0
    )
    if expected_dim and actual_dim != expected_dim:
        logger.warning(
            "Embedding 维度不匹配: 预期 %d 维，实际返回 %d 维 (provider=%s, model=%s)",
            expected_dim, actual_dim, embed_provider_name, embed_model,
        )

    logger.info(
        "Embedding 生成成功: note=%s, chunks=%d, dim=%d, provider=%s, model=%s",
        note_id, len(embeddings), actual_dim,
        embed_provider_name or "default", embed_model or "default",
    )

    # 写入数据库
    model_name = embed_model or settings.EMBEDDING_MODEL
    count = 0
    for i, (chunk_text_content, vector) in enumerate(zip(chunks, embeddings)):
        embedding_record = NoteEmbedding(
            note_id=note_id,
            chunk_index=i,
            embedding=vector,
            model=model_name,
            token_count=_estimate_tokens(chunk_text_content),
            content=chunk_text_content,
        )
        db.add(embedding_record)
        count += 1

    await db.commit()
    logger.info(
        "笔记 %s 生成 %d 个 embedding chunks (model=%s)",
        note_id,
        count,
        model_name,
    )
    return count


async def regenerate_all_embeddings(
    db: AsyncSession,
    user_id: uuid.UUID | None = None,
    note_id: uuid.UUID | None = None,
    model: str | None = None,
) -> dict:
    """全量或按需重建 embedding。

    Args:
        db: 数据库 session。
        user_id: 限定用户 ID（必填，确保数据隔离）。
        note_id: 可选，指定单个笔记 ID 重建。
        model: 可选，重建时使用的新模型名称。

    Returns:
        {"total": int, "success": int, "failed": int}
    """
    from app.models.note import Note

    # 查询笔记
    query = select(Note).where(
        Note.user_id == user_id,
        Note.deleted_at.is_(None),
    )
    if note_id:
        query = query.where(Note.id == note_id)

    result = await db.execute(query)
    notes = result.scalars().all()

    total = len(notes)
    success = 0
    failed = 0

    for note in notes:
        try:
            count = await generate_embeddings_for_note(
                db, note.id, note.title, note.content, note.user_id
            )
            if count > 0:
                success += 1
            else:
                failed += 1
        except Exception as e:
            logger.error("笔记 %s embedding 重建失败: %s", note.id, e)
            failed += 1

    logger.info(
        "Embedding 重建完成: total=%d, success=%d, failed=%d", total, success, failed
    )
    return {"total": total, "success": success, "failed": failed}


async def has_embeddings(db: AsyncSession, note_id: uuid.UUID) -> bool:
    """检查笔记是否已有 embedding。"""
    result = await db.execute(
        select(NoteEmbedding.id).where(NoteEmbedding.note_id == note_id).limit(1)
    )
    return result.scalar_one_or_none() is not None


async def get_note_embeddings(
    db: AsyncSession, note_id: uuid.UUID
) -> list[NoteEmbedding]:
    """获取笔记的所有 embedding 记录。"""
    result = await db.execute(
        select(NoteEmbedding).where(NoteEmbedding.note_id == note_id)
    )
    return list(result.scalars().all())
