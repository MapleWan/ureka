"""Categories CRUD endpoints."""

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.category import (
    CategoryCreate,
    CategoryResponse,
    CategoryTreeResponse,
    CategoryUpdate,
)
from app.services import category_service

router = APIRouter(prefix="/categories", tags=["categories"])


async def _get_user_category(
    db: AsyncSession, category_id: uuid.UUID, user_id: uuid.UUID
) -> category_service.Category:
    """Fetch a category with ownership check, or raise 404."""
    cat = await category_service.get_category(db, category_id, user_id)
    if not cat:
        raise HTTPException(
            status_code=404,
            detail={"code": 40401, "message": "Category not found", "data": None},
        )
    return cat


def _to_tree_response(node: dict) -> dict:
    """Convert a tree node dict to CategoryTreeResponse-compatible dict."""
    return {
        "id": node["id"],
        "name": node["name"],
        "parent_id": node["parent_id"],
        "sort_order": node.get("sort_order", 0),
        "created_at": node["created_at"],
        "updated_at": node["updated_at"],
        "children": [_to_tree_response(child) for child in node.get("children", [])],
    }


# ── Category CRUD ──────────────────────────────────────────────────


@router.post("", status_code=201)
async def create_category(
    body: CategoryCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new category."""
    # Validate parent exists if specified
    parent_id = uuid.UUID(body.parent_id) if body.parent_id else None
    if parent_id:
        await _get_user_category(db, parent_id, current_user.id)

    # Check name uniqueness at the same level
    exists = await category_service.check_category_name_exists(
        db, current_user.id, body.name, parent_id
    )
    if exists:
        raise HTTPException(
            status_code=409,
            detail={
                "code": 40901,
                "message": "Category name already exists at this level",
                "data": None,
            },
        )

    cat = await category_service.create_category(
        db,
        current_user.id,
        name=body.name,
        parent_id=parent_id,
        sort_order=body.sort_order,
    )
    return {
        "code": 0,
        "message": "ok",
        "data": CategoryResponse.model_validate(cat).model_dump(mode="json"),
    }


@router.get("")
async def get_tree(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get the full category tree for the current user."""
    tree = await category_service.get_category_tree(db, current_user.id)
    return {
        "code": 0,
        "message": "ok",
        "data": [_to_tree_response(node) for node in tree],
    }


@router.get("/{category_id}")
async def get_category(
    category_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a single category with its direct children."""
    cat = await category_service.get_category_with_children(
        db, category_id, current_user.id
    )
    if not cat:
        raise HTTPException(
            status_code=404,
            detail={"code": 40401, "message": "Category not found", "data": None},
        )

    children = getattr(cat, "_children", [])
    return {
        "code": 0,
        "message": "ok",
        "data": {
            **CategoryResponse.model_validate(cat).model_dump(mode="json"),
            "children": [
                CategoryResponse.model_validate(c).model_dump(mode="json")
                for c in children
            ],
        },
    }


@router.put("/{category_id}")
async def update_category(
    category_id: uuid.UUID,
    body: CategoryUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a category (partial update)."""
    await _get_user_category(db, category_id, current_user.id)

    # Check name uniqueness if name is being changed
    if body.name is not None:
        parent_id = uuid.UUID(body.parent_id) if body.parent_id else None
        exists = await category_service.check_category_name_exists(
            db, current_user.id, body.name, parent_id, exclude_id=category_id
        )
        if exists:
            raise HTTPException(
                status_code=409,
                detail={
                    "code": 40901,
                    "message": "Category name already exists at this level",
                    "data": None,
                },
            )

    # Check cycle if parent_id is being changed
    if body.parent_id is not None:
        new_parent_id = uuid.UUID(body.parent_id) if body.parent_id else None
        if not await category_service.check_parent_is_valid(
            db, category_id, new_parent_id, current_user.id
        ):
            raise HTTPException(
                status_code=400,
                detail={
                    "code": 40001,
                    "message": "Cannot set parent to self or descendant (cycle detected)",
                    "data": None,
                },
            )
        body.parent_id = str(new_parent_id) if new_parent_id else None

    update_data = body.model_dump(exclude_unset=True)
    # Convert parent_id string to UUID
    if "parent_id" in update_data:
        update_data["parent_id"] = (
            uuid.UUID(update_data["parent_id"])
            if update_data["parent_id"]
            else None
        )

    cat = await category_service.update_category(
        db, category_id, current_user.id, **update_data
    )
    return {
        "code": 0,
        "message": "ok",
        "data": CategoryResponse.model_validate(cat).model_dump(mode="json"),
    }


@router.delete("/{category_id}")
async def delete_category(
    category_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a category. Fails if category has children."""
    await _get_user_category(db, category_id, current_user.id)

    deleted = await category_service.delete_category(
        db, category_id, current_user.id
    )
    if not deleted:
        raise HTTPException(
            status_code=400,
            detail={
                "code": 40001,
                "message": "Cannot delete category with children. Delete children first.",
                "data": None,
            },
        )

    return {"code": 0, "message": "ok", "data": None}
