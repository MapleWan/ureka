"""Daily note CRUD service."""

import logging
import uuid
from datetime import date, datetime, timezone

from sqlalchemy import extract, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.daily_note import DailyNote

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
