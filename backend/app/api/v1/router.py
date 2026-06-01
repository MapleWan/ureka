"""API v1 router — registers all module routers under /api/v1/."""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    api_keys,
    notes,
    users,
    tags,
    categories,
    search,
    attachments,
    daily,
    discovery,
    chat,
    graph,
    ai_config,
)

api_v1_router = APIRouter(prefix="/api/v1")

api_v1_router.include_router(auth.router)
api_v1_router.include_router(users.router)
api_v1_router.include_router(api_keys.router)
api_v1_router.include_router(notes.router)
api_v1_router.include_router(tags.router)
api_v1_router.include_router(categories.router)
api_v1_router.include_router(search.router)
api_v1_router.include_router(attachments.router)
api_v1_router.include_router(daily.router)
api_v1_router.include_router(discovery.router)
api_v1_router.include_router(chat.router)
api_v1_router.include_router(graph.router)
api_v1_router.include_router(ai_config.router)
