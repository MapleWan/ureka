"""API v1 router — registers all module routers under /api/v1/."""

from fastapi import APIRouter

api_v1_router = APIRouter(prefix="/api/v1")

# Module routers will be registered here in later phases
# Example:
# from app.api.v1.endpoints import auth, notes, tags
# api_v1_router.include_router(auth.router, prefix="/auth", tags=["auth"])
# api_v1_router.include_router(notes.router, prefix="/notes", tags=["notes"])
