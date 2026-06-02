"""每日笔记 API 端点。"""

from datetime import date, datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.daily_note import (
    CalendarResponse,
    DailyNoteCreate,
    DailyNoteResponse,
)
from app.services import daily_service

router = APIRouter(prefix="/daily", tags=["daily"])


def _parse_date(date_str: str) -> date:
    """Parse YYYY-MM-DD date string, raise 400 on invalid format."""
    try:
        return datetime.strptime(date_str.strip(), "%Y-%m-%d").date()
    except (ValueError, AttributeError):
        raise HTTPException(
            status_code=400,
            detail={
                "code": 40001,
                "message": f"无效的日期格式: {date_str}，请使用 YYYY-MM-DD 格式",
                "data": None,
            },
        )


def _parse_month(month_str: str) -> tuple[int, int]:
    """Parse YYYY-MM month string, raise 400 on invalid format.

    Returns (year, month) tuple.
    """
    try:
        parts = month_str.strip().split("-")
        if len(parts) != 2:
            raise ValueError
        year, month = int(parts[0]), int(parts[1])
        if month < 1 or month > 12:
            raise ValueError
        return year, month
    except (ValueError, IndexError):
        raise HTTPException(
            status_code=400,
            detail={
                "code": 40001,
                "message": f"无效的月份格式: {month_str}，请使用 YYYY-MM 格式",
                "data": None,
            },
        )


@router.get("")
async def get_daily_note(
    date: str = Query(..., description="日期，格式 YYYY-MM-DD"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取指定日期的每日笔记。

    如果该日期没有笔记，返回 404。
    """
    note_date = _parse_date(date)
    note = await daily_service.get_daily_note(db, current_user.id, note_date)

    if not note:
        raise HTTPException(
            status_code=404,
            detail={
                "code": 40401,
                "message": f"日期 {date} 没有笔记",
                "data": None,
            },
        )

    data = DailyNoteResponse.model_validate(note).model_dump(mode="json")
    return {"code": 0, "message": "ok", "data": data}


@router.put("")
async def upsert_daily_note(
    body: DailyNoteCreate,
    date: str = Query(..., description="日期，格式 YYYY-MM-DD"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """创建或更新指定日期的每日笔记（upsert）。

    如果该日期已有笔记则更新，否则创建新笔记。
    仅允许编辑今天和昨天的笔记，更早的日期返回 403。
    """
    note_date = _parse_date(date)
    today = datetime.now(timezone.utc).date()
    if note_date < today - timedelta(days=1):
        raise HTTPException(
            status_code=403,
            detail={
                "code": 40302,
                "message": "仅允许编辑今天和昨天的每日笔记",
                "data": None,
            },
        )
    note = await daily_service.upsert_daily_note(
        db,
        current_user.id,
        note_date,
        content=body.content,
        mood=body.mood,
    )

    data = DailyNoteResponse.model_validate(note).model_dump(mode="json")
    return {"code": 0, "message": "ok", "data": data}


@router.get("/calendar")
async def get_calendar(
    month: str = Query(..., description="月份，格式 YYYY-MM"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取指定月份中有每日笔记的日期列表。

    返回格式: {"dates": ["2026-06-01", "2026-06-03", ...]}
    """
    year, month_num = _parse_month(month)
    dates = await daily_service.get_calendar_dates(
        db, current_user.id, year, month_num
    )

    data = CalendarResponse(dates=dates).model_dump(mode="json")
    return {"code": 0, "message": "ok", "data": data}


@router.post("/summarize")
async def generate_summary(
    date: str = Query(..., description="日期，格式 YYYY-MM-DD"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """为指定日期的每日笔记生成 AI 摘要。

    使用用户配置的 Chat Provider 对笔记内容进行总结，
    结果保存到 ai_summary 字段。
    """
    note_date = _parse_date(date)
    try:
        note = await daily_service.generate_ai_summary(
            db, current_user.id, note_date
        )
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail={"code": 40002, "message": str(e), "data": None},
        )

    data = DailyNoteResponse.model_validate(note).model_dump(mode="json")
    return {"code": 0, "message": "ok", "data": data}
