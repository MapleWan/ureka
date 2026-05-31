"""Category CRUD service."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category


async def create_category(
    db: AsyncSession,
    user_id: uuid.UUID,
    name: str,
    parent_id: uuid.UUID | None = None,
    sort_order: int = 0,
) -> Category:
    """Create a new category."""
    cat = Category(
        user_id=user_id,
        name=name,
        parent_id=parent_id,
        sort_order=sort_order,
    )
    db.add(cat)
    await db.commit()
    await db.refresh(cat)
    return cat


async def get_category(
    db: AsyncSession,
    category_id: uuid.UUID,
    user_id: uuid.UUID,
) -> Category | None:
    """Get a single category by ID, with ownership check."""
    result = await db.execute(
        select(Category).where(
            Category.id == category_id,
            Category.user_id == user_id,
        )
    )
    return result.scalar_one_or_none()


async def get_category_tree(
    db: AsyncSession,
    user_id: uuid.UUID,
) -> list[dict]:
    """Get the full category tree for a user.

    Returns a list of top-level category dicts with nested 'children'.
    """
    result = await db.execute(
        select(Category)
        .where(Category.user_id == user_id)
        .order_by(Category.sort_order, Category.name)
    )
    all_cats = list(result.scalars().all())

    # Build lookup map: id -> dict
    node_map: dict[uuid.UUID, dict] = {}
    for cat in all_cats:
        node_map[cat.id] = {
            "id": str(cat.id),
            "name": cat.name,
            "parent_id": str(cat.parent_id) if cat.parent_id else None,
            "sort_order": cat.sort_order,
            "created_at": cat.created_at.isoformat() if cat.created_at else None,
            "updated_at": cat.updated_at.isoformat() if cat.updated_at else None,
            "children": [],
        }

    # Build tree
    roots: list[dict] = []
    for cat in all_cats:
        node = node_map[cat.id]
        if cat.parent_id and cat.parent_id in node_map:
            node_map[cat.parent_id]["children"].append(node)
        else:
            roots.append(node)

    return roots


async def get_category_with_children(
    db: AsyncSession,
    category_id: uuid.UUID,
    user_id: uuid.UUID,
) -> Category | None:
    """Get a category with its direct children loaded."""
    cat = await get_category(db, category_id, user_id)
    if not cat:
        return None

    # Load children
    children_result = await db.execute(
        select(Category)
        .where(
            Category.user_id == user_id,
            Category.parent_id == category_id,
        )
        .order_by(Category.sort_order, Category.name)
    )
    # Attach children to the object for serialization
    cat._children = list(children_result.scalars().all())  # type: ignore[attr-defined]
    return cat


async def get_descendant_ids(
    db: AsyncSession,
    category_id: uuid.UUID,
) -> set[uuid.UUID]:
    """Recursively get all descendant category IDs (for cycle detection)."""
    descendants: set[uuid.UUID] = set()
    to_process = [category_id]

    while to_process:
        current = to_process.pop()
        result = await db.execute(
            select(Category.id).where(Category.parent_id == current)
        )
        child_ids = [row[0] for row in result.fetchall()]
        for child_id in child_ids:
            if child_id not in descendants:
                descendants.add(child_id)
                to_process.append(child_id)

    return descendants


async def check_parent_is_valid(
    db: AsyncSession,
    category_id: uuid.UUID,
    new_parent_id: uuid.UUID | None,
    user_id: uuid.UUID,
) -> bool:
    """Check that setting parent_id won't create a cycle.

    Returns True if valid, False if would create a cycle.
    """
    if new_parent_id is None:
        return True

    # Cannot be self
    if category_id == new_parent_id:
        return False

    # Parent must exist and belong to user
    parent = await get_category(db, new_parent_id, user_id)
    if not parent:
        return False

    # Cannot be a descendant of the category being moved
    descendants = await get_descendant_ids(db, category_id)
    if new_parent_id in descendants:
        return False

    return True


async def update_category(
    db: AsyncSession,
    category_id: uuid.UUID,
    user_id: uuid.UUID,
    **updates,
) -> Category | None:
    """Update a category with partial fields."""
    cat = await get_category(db, category_id, user_id)
    if not cat:
        return None

    for field, value in updates.items():
        if value is not None and hasattr(cat, field):
            setattr(cat, field, value)

    await db.commit()
    await db.refresh(cat)
    return cat


async def delete_category(
    db: AsyncSession,
    category_id: uuid.UUID,
    user_id: uuid.UUID,
) -> bool:
    """Delete a category. Returns False if has children (must delete children first)."""
    cat = await get_category(db, category_id, user_id)
    if not cat:
        return False

    # Check for children
    children_result = await db.execute(
        select(Category.id).where(Category.parent_id == category_id)
    )
    if children_result.scalar_one_or_none():
        return False  # Has children, must delete them first

    await db.delete(cat)
    await db.commit()
    return True


async def check_category_name_exists(
    db: AsyncSession,
    user_id: uuid.UUID,
    name: str,
    parent_id: uuid.UUID | None = None,
    exclude_id: uuid.UUID | None = None,
) -> bool:
    """Check if a category name already exists at the same level."""
    query = select(Category).where(
        Category.user_id == user_id,
        Category.name == name,
        Category.parent_id == parent_id,
    )
    if exclude_id:
        query = query.where(Category.id != exclude_id)

    result = await db.execute(query)
    return result.scalar_one_or_none() is not None
