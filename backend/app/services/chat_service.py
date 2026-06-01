"""RAG 对话服务。

管理对话会话、消息存储、RAG Pipeline（检索增强生成），
以及 AI 自动会话命名。
"""

import logging
import uuid
from datetime import datetime, timezone

from sqlalchemy import func, select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.chat_session import ChatSession
from app.models.chat_message import ChatMessage
from app.services.ai_service import get_chat_provider

logger = logging.getLogger(__name__)

# RAG 检索参数
RAG_TOP_K = 5
# 历史消息窗口大小（保留最近 N 轮对话）
MAX_HISTORY_ROUNDS = 10


# ── Session CRUD ──────────────────────────────────────────────────────────


async def create_session(
    db: AsyncSession,
    user_id: uuid.UUID,
    title: str = "新对话",
) -> ChatSession:
    """创建新的对话会话。"""
    session = ChatSession(
        user_id=user_id,
        title=title,
        model=settings.CHAT_MODEL,
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return session


async def get_session(
    db: AsyncSession,
    session_id: uuid.UUID,
    user_id: uuid.UUID,
) -> ChatSession | None:
    """获取单个会话（含所有权检查）。"""
    result = await db.execute(
        select(ChatSession).where(
            ChatSession.id == session_id,
            ChatSession.user_id == user_id,
        )
    )
    return result.scalar_one_or_none()


async def list_sessions(
    db: AsyncSession,
    user_id: uuid.UUID,
) -> list[dict]:
    """列出当前用户的所有对话会话。"""
    result = await db.execute(
        select(ChatSession)
        .where(ChatSession.user_id == user_id)
        .order_by(ChatSession.updated_at.desc())
    )
    sessions = result.scalars().all()

    # 获取每个会话的消息数量
    items = []
    for s in sessions:
        count_result = await db.execute(
            select(func.count(ChatMessage.id)).where(
                ChatMessage.session_id == s.id
            )
        )
        msg_count = count_result.scalar() or 0
        items.append({
            "id": str(s.id),
            "title": s.title,
            "model": s.model,
            "message_count": msg_count,
            "created_at": s.created_at,
            "updated_at": s.updated_at,
        })
    return items


async def delete_session(
    db: AsyncSession,
    session_id: uuid.UUID,
    user_id: uuid.UUID,
) -> bool:
    """删除对话会话及其所有消息。"""
    session = await get_session(db, session_id, user_id)
    if not session:
        return False
    await db.delete(session)
    await db.commit()
    return True


# ── Messages CRUD ────────────────────────────────────────────────────────


async def get_messages(
    db: AsyncSession,
    session_id: uuid.UUID,
    user_id: uuid.UUID,
    page: int = 1,
    page_size: int = 50,
) -> tuple[list[ChatMessage], int]:
    """分页获取对话消息（需验证会话所有权）。"""
    session = await get_session(db, session_id, user_id)
    if not session:
        return [], 0

    # 总数
    count_result = await db.execute(
        select(func.count(ChatMessage.id)).where(
            ChatMessage.session_id == session_id
        )
    )
    total = count_result.scalar() or 0

    # 消息列表（按时间升序）
    offset = (page - 1) * page_size
    result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.asc())
        .offset(offset)
        .limit(page_size)
    )
    messages = list(result.scalars().all())

    return messages, total


# ── RAG Pipeline ────────────────────────────────────────────────────────


async def rag_search(db: AsyncSession, query: str, user_id: uuid.UUID) -> list[dict]:
    """RAG 检索：查询 → embedding → pgvector Top-K。

    读取用户 Embedding 偏好配置，仅检索 is_indexed=True 的笔记。

    Args:
        db: 数据库 session。
        query: 用户查询文本。
        user_id: 用户 ID。

    Returns:
        Top-K 笔记片段列表，每项含 note_id、title、content、similarity。
    """
    from app.services.search_service import semantic_search

    # 读取用户 Embedding Provider 偏好
    embed_provider_name = ""
    embed_api_key = ""
    embed_base_url = ""
    embed_model = ""
    from app.models.user_preference import UserPreference as UPref
    result_up = await db.execute(
        select(UPref).where(UPref.user_id == user_id)
    )
    prefs = result_up.scalar_one_or_none()
    if prefs:
        embed_provider_name = prefs.embed_provider or ""
        embed_api_key = prefs.embed_api_key or ""
        embed_base_url = prefs.embed_base_url or ""
        embed_model = prefs.embed_model or ""

    results = await semantic_search(
        db, user_id, query, top_k=RAG_TOP_K,
        provider_name=embed_provider_name,
        api_key=embed_api_key,
        base_url=embed_base_url,
        model=embed_model,
    )
    if not results:
        return []

    # 获取每个笔记的完整内容（第一个 chunk 或 excerpt）
    references = []
    for note, score in results:
        references.append({
            "note_id": str(note.id),
            "title": note.title,
            "excerpt": getattr(note, "excerpt", ""),
            "similarity": round(score, 4),
        })

    return references


def build_rag_system_prompt(references: list[dict]) -> str:
    """构建 RAG 的 System Prompt，包含检索到的笔记上下文。

    Args:
        references: RAG 检索结果。

    Returns:
        完整的 System Prompt 字符串。
    """
    if not references:
        return (
            "你是 ureka 知识库的 AI 助手。用户会向你提问，"
            "你需要基于 ureka 知识库中的内容回答。"
            "如果知识库中没有相关内容，请如实告知用户。"
            "请使用中文回答。"
        )

    context_parts = []
    for i, ref in enumerate(references, 1):
        context_parts.append(
            f"[{i}] 笔记标题: {ref['title']}\n"
            f"    内容摘要: {ref['excerpt'][:300]}\n"
            f"    相关度: {ref['similarity']}"
        )

    context = "\n\n".join(context_parts)

    return (
        "你是 ureka 知识库的 AI 助手。以下是从用户知识库中检索到的相关内容：\n\n"
        f"{context}\n\n"
        "请基于以上内容回答用户的问题。在回答中引用相关笔记时，"
        "请使用 [1]、[2] 等编号标注引用来源。"
        "如果知识库中没有足够的相关内容，请如实告知用户，不要编造信息。"
        "请使用中文回答，保持简洁和帮助性。"
    )


# ── 对话生成（流式） ────────────────────────────────────────────────────


async def stream_chat_response(
    db: AsyncSession,
    session_id: uuid.UUID,
    user_id: uuid.UUID,
    user_message: str,
):
    """流式生成 AI 对话回复。

    1. 保存用户消息
    2. 执行 RAG 检索
    3. 构建 messages（system prompt + 历史 + 用户消息）
    4. 流式调用 LLM
    5. yield 每个 token
    6. 保存完整 AI 回复

    Args:
        db: 数据库 session。
        session_id: 对话会话 ID。
        user_id: 用户 ID。
        user_message: 用户消息文本。

    Yields:
        dict: {"type": "token", "content": "..."}
        dict: {"type": "done", "references": [...]}
        dict: {"type": "error", "message": "..."}
    """
    # 1. 保存用户消息
    user_msg = ChatMessage(
        session_id=session_id,
        role="user",
        content=user_message,
        token_count=_estimate_tokens(user_message),
    )
    db.add(user_msg)
    await db.commit()

    # 2. RAG 检索
    try:
        references = await rag_search(db, user_message, user_id)
    except Exception as e:
        logger.error("RAG 检索失败: %s", e)
        references = []

    # 3. 获取历史消息（最近 N 轮）
    messages, _ = await get_messages(db, session_id, user_id, page=1, page_size=200)
    history = _build_history_messages(messages, max_rounds=MAX_HISTORY_ROUNDS)

    # 4. 构建完整 messages
    system_prompt = build_rag_system_prompt(references)
    full_messages = [{"role": "system", "content": system_prompt}] + history

    # 5. 读取用户偏好配置，创建 Chat Provider
    from app.models.user_preference import UserPreference
    from sqlalchemy import select as sa_select

    result = await db.execute(
        sa_select(UserPreference).where(UserPreference.user_id == user_id)
    )
    prefs = result.scalar_one_or_none()

    provider = get_chat_provider(
        provider_name=prefs.chat_provider if prefs else "",
        api_key=prefs.chat_api_key if prefs else "",
        base_url=prefs.chat_base_url if prefs else "",
        model=prefs.chat_model if prefs else "",
    )
    full_content = ""

    try:
        stream = await provider.chat(full_messages, stream=True)

        async for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                token = chunk.choices[0].delta.content
                full_content += token
                yield {"type": "token", "content": token}

    except Exception as e:
        error_str = str(e)
        logger.error("LLM 流式调用失败: %s", error_str)
        # 提取有意义的错误信息
        if "403" in error_str or "country" in error_str.lower():
            hint = "OpenAI 在當前地區不可用，請在設置中切換到其他服務商（如 DeepSeek、智譜）"
        elif "401" in error_str or "api key" in error_str.lower():
            hint = "API Key 無效，請在設置 → AI 配置中檢查 Chat API Key"
        elif "timeout" in error_str.lower() or "connect" in error_str.lower():
            hint = "無法連接到 AI 服務，請檢查網絡或 Base URL 配置"
        else:
            hint = error_str[:200]
        yield {"type": "error", "message": f"AI 调用失败：{hint}"}
        return

    # 6. 保存 AI 回复
    ai_msg = ChatMessage(
        session_id=session_id,
        role="assistant",
        content=full_content,
        references=references if references else None,
        token_count=_estimate_tokens(full_content),
    )
    db.add(ai_msg)
    await db.commit()

    # 7. 自动命名（首轮对话后）
    await _auto_name_session(db, session_id)

    # 8. 更新会话 updated_at
    session = await get_session(db, session_id, user_id)
    if session:
        session.updated_at = datetime.now(timezone.utc)  # type: ignore[call-arg]
        await db.commit()

    yield {"type": "done", "references": references}


# ── 辅助函数 ────────────────────────────────────────────────────────────


def _build_history_messages(
    messages: list[ChatMessage],
    max_rounds: int = MAX_HISTORY_ROUNDS,
) -> list[dict]:
    """构建历史消息列表（最近 N 轮对话）。"""
    # 取最近 2 * max_rounds 条消息（每轮 = user + assistant）
    recent = messages[-(max_rounds * 2):] if len(messages) > max_rounds * 2 else messages
    return [
        {"role": msg.role, "content": msg.content}
        for msg in recent
    ]


async def _auto_name_session(db: AsyncSession, session_id: uuid.UUID) -> None:
    """自动为对话会话命名（基于首轮对话内容）。

    仅在对话标题仍为"新对话"时触发。
    """
    result = await db.execute(
        select(ChatSession).where(ChatSession.id == session_id)
    )
    session = result.scalar_one_or_none()
    if not session or session.title != "新对话":
        return

    # 获取首轮消息
    result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.asc())
        .limit(2)
    )
    first_msgs = result.scalars().all()

    if len(first_msgs) < 2:
        return

    user_msg = first_msgs[0].content
    ai_msg = first_msgs[1].content

    # 读取用户偏好，使用用户配置的 Chat Provider
    from app.models.user_preference import UserPreference as UPref
    result_up = await db.execute(
        select(UPref).where(UPref.user_id == session.user_id)
    )
    upref = result_up.scalar_one_or_none()

    # 调用 LLM 生成标题
    try:
        provider = get_chat_provider(
            provider_name=upref.chat_provider if upref else "",
            api_key=upref.chat_api_key if upref else "",
            base_url=upref.chat_base_url if upref else "",
            model=upref.chat_model if upref else "",
        )
        name_prompt = [
            {
                "role": "system",
                "content": (
                    "请根据以下对话内容，生成一个简短的对话标题（不超过 20 字）。"
                    "只返回标题文本，不要加引号或其他标记。"
                ),
            },
            {
                "role": "user",
                "content": f"用户: {user_msg[:200]}\nAI: {ai_msg[:200]}",
            },
        ]
        response = await provider.chat(name_prompt)
        title = response.choices[0].message.content.strip()
        # 清理标题
        title = title.replace('"', "").replace("'", "").replace("《", "").replace("》", "")
        if len(title) > 20:
            title = title[:20]
        if title:
            session.title = title
            await db.commit()
            logger.info("对话 %s 自动命名为: %s", session_id, title)
    except Exception as e:
        logger.warning("对话自动命名失败: %s", e)


def _estimate_tokens(text: str) -> int:
    """估算文本的 token 数量。"""
    return max(1, int(len(text) * 0.5))
