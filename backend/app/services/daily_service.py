"""Daily note CRUD service."""

import logging
import uuid
from datetime import date, datetime, timezone

from sqlalchemy import extract, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.daily_note import DailyNote
from app.models.user_preference import UserPreference

logger = logging.getLogger(__name__)


async def get_daily_note(
    db: AsyncSession,
    user_id: uuid.UUID,
    note_date: date,
) -> DailyNote | None:
    """Get a daily note for a specific date.

    Returns None if no entry exists for that date.
    """
    result = await db.execute(
        select(DailyNote).where(
            DailyNote.user_id == user_id,
            DailyNote.date == note_date,
        )
    )
    return result.scalar_one_or_none()


async def upsert_daily_note(
    db: AsyncSession,
    user_id: uuid.UUID,
    note_date: date,
    content: str | None = None,
    mood: str | None = None,
) -> DailyNote:
    """Create or update a daily note for the given date.

    If a note already exists for (user_id, date), update its fields.
    Otherwise create a new one.
    Returns the DailyNote (newly created or updated).
    """
    existing = await get_daily_note(db, user_id, note_date)

    if existing:
        # Update existing
        if content is not None:
            existing.content = content
        if mood is not None:
            existing.mood = mood
        existing.updated_at = datetime.now(timezone.utc)
        await db.commit()
        await db.refresh(existing)
        logger.debug(
            "Updated daily note for user %s on %s", user_id, note_date
        )
        return existing
    else:
        # Create new
        daily_note = DailyNote(
            user_id=user_id,
            date=note_date,
            content=content or "",
            mood=mood,
        )
        db.add(daily_note)
        await db.commit()
        await db.refresh(daily_note)
        logger.debug(
            "Created daily note for user %s on %s", user_id, note_date
        )
        return daily_note


async def get_calendar_dates(
    db: AsyncSession,
    user_id: uuid.UUID,
    year: int,
    month: int,
) -> list[str]:
    """Get list of dates (YYYY-MM-DD) that have daily notes in a given month.

    Returns dates as ISO format strings, sorted ascending.
    """
    result = await db.execute(
        select(DailyNote.date).where(
            DailyNote.user_id == user_id,
            extract("year", DailyNote.date) == year,
            extract("month", DailyNote.date) == month,
        ).order_by(DailyNote.date.asc())
    )
    dates = result.scalars().all()
    return [d.isoformat() for d in dates]


async def generate_ai_summary(
    db: AsyncSession,
    user_id: uuid.UUID,
    note_date: date,
) -> DailyNote:
    """为指定日期的每日笔记生成 AI 摘要。

    使用用户的 Chat Provider 配置，调用 LLM 对笔记内容进行总结。
    摘要结果保存到 DailyNote.ai_summary 字段并返回。

    Args:
        db: 数据库 session。
        user_id: 用户 ID。
        note_date: 笔记日期。

    Returns:
        更新后的 DailyNote 对象。

    Raises:
        ValueError: 该日期无笔记、笔记内容为空、或 AI 配置缺失。
    """
    # 1. 获取每日笔记
    daily_note = await get_daily_note(db, user_id, note_date)
    if not daily_note:
        raise ValueError(f"日期 {note_date} 没有笔记，无法生成摘要")
    if not daily_note.content.strip():
        raise ValueError("笔记内容为空，无法生成摘要")

    # 2. 读取用户 Chat Provider 偏好
    from app.services.ai_service import get_chat_provider, PROVIDER_REGISTRY, ProviderConfig
    from app.config import settings

    chat_provider_name = ""
    chat_api_key = ""
    chat_base_url = ""
    chat_model = ""

    result = await db.execute(
        select(UserPreference).where(UserPreference.user_id == user_id)
    )
    prefs = result.scalar_one_or_none()
    if prefs:
        chat_provider_name = prefs.chat_provider or ""
        chat_api_key = prefs.chat_api_key or ""
        chat_base_url = prefs.chat_base_url or ""
        chat_model = prefs.chat_model or ""

    if not chat_api_key and not settings.AI_API_KEY and chat_provider_name not in ("ollama", ""):
        provider_label = (
            PROVIDER_REGISTRY.get(chat_provider_name, ProviderConfig(name="", label="未知", base_url="", chat_model="", embed_model="")).label
            if chat_provider_name else "默认"
        )
        raise ValueError(f"AI 未配置 API Key（Provider: {provider_label}），请在设置 → AI 配置中填写 Chat API Key")

    # 3. 构建提示词并调用 LLM
    prompt = (
        '你是一位贴心的日记助手。请用中文简洁总结以下日记内容，'
        '概括今天发生了什么、心情如何，不超过3句话（约80字以内）。'
        '不要使用「今天」开头，直接描述即可。\n\n'
        f'日记内容：\n{daily_note.content}'
    )

    messages = [
        {"role": "system", "content": "你是一个日记摘要助手，用中文简洁总结日记。"},
        {"role": "user", "content": prompt},
    ]

    try:
        provider = get_chat_provider(
            provider_name=chat_provider_name,
            api_key=chat_api_key,
            base_url=chat_base_url,
            model=chat_model,
        )
        response = await provider.chat(messages)
        summary = response.choices[0].message.content.strip()
    except Exception as e:
        logger.error("AI 摘要生成失败 (user=%s, date=%s): %s", user_id, note_date, e)
        raise ValueError(f"AI 摘要生成失败：{e}")

    # 4. 保存并返回
    daily_note.ai_summary = summary
    daily_note.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(daily_note)

    logger.info(
        "AI 摘要生成成功: user=%s, date=%s, summary_len=%d",
        user_id, note_date, len(summary),
    )
    return daily_note
