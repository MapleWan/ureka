"""User profile and preferences endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.models.user_preference import UserPreference
from app.schemas.user import (
    PreferenceResponse,
    PreferenceUpdate,
    UserResponse,
    UserUpdate,
)
from app.services.auth_service import verify_password

router = APIRouter(tags=["users"])


@router.get("/users/me")
async def get_me(current_user: User = Depends(get_current_user)):
    """Get current user profile."""
    return {
        "code": 0,
        "message": "ok",
        "data": UserResponse.model_validate(current_user).model_dump(mode="json"),
    }


@router.put("/users/me")
async def update_me(
    body: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update current user profile. Requires current_password for email change."""
    if body.email and body.email != current_user.email:
        if not body.current_password:
            raise HTTPException(
                status_code=422,
                detail={
                    "code": 42201,
                    "message": "current_password is required to change email",
                    "data": None,
                },
            )
        if not verify_password(body.current_password, current_user.password_hash):
            raise HTTPException(
                status_code=403,
                detail={"code": 40302, "message": "Current password is incorrect", "data": None},
            )

    if body.username:
        current_user.username = body.username
    if body.email:
        current_user.email = body.email

    await db.commit()
    await db.refresh(current_user)

    return {
        "code": 0,
        "message": "ok",
        "data": UserResponse.model_validate(current_user).model_dump(mode="json"),
    }


@router.get("/users/me/preferences")
async def get_preferences(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get user preferences. Auto-creates defaults on first access."""
    result = await db.execute(
        select(UserPreference).where(UserPreference.user_id == current_user.id)
    )
    pref = result.scalar_one_or_none()

    if not pref:
        pref = UserPreference(user_id=current_user.id)
        db.add(pref)
        await db.commit()
        await db.refresh(pref)

    return {
        "code": 0,
        "message": "ok",
        "data": PreferenceResponse.model_validate(pref).model_dump(mode="json"),
    }


@router.put("/users/me/preferences")
async def update_preferences(
    body: PreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update user preferences."""
    result = await db.execute(
        select(UserPreference).where(UserPreference.user_id == current_user.id)
    )
    pref = result.scalar_one_or_none()

    if not pref:
        pref = UserPreference(user_id=current_user.id)
        db.add(pref)

    update_data = body.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(pref, field, value)

    await db.commit()
    await db.refresh(pref)

    return {
        "code": 0,
        "message": "ok",
        "data": PreferenceResponse.model_validate(pref).model_dump(mode="json"),
    }
