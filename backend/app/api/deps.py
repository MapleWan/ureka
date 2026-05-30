"""FastAPI dependency injection functions."""

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.database import async_session_factory


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency that provides an async database session per request.

    Usage:
        @router.get("/items")
        async def get_items(db: AsyncSession = Depends(get_db)):
            ...
    """
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# Placeholder — will be implemented in Phase 2 (Authentication)
async def get_current_user():
    """Placeholder for JWT/API Key user authentication dependency.

    TODO: Phase 2 — Implement JWT token verification and API Key validation.
    """
    # Will be replaced with actual auth logic in Phase 2
    raise NotImplementedError("Authentication will be implemented in Phase 2")
