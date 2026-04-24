import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from fastapi import HTTPException
from app.models.category import Category
from app.models.expense import Expense
from app.schemas.category import CategoryCreate, CategoryUpdate


async def list_categories(db: AsyncSession, org_id: uuid.UUID, include_archived: bool = False) -> list[Category]:
    q = select(Category).where(Category.org_id == org_id)
    if not include_archived:
        q = q.where(Category.is_archived == False)
    result = await db.execute(q.order_by(Category.name))
    return list(result.scalars().all())


async def get_category(db: AsyncSession, org_id: uuid.UUID, cat_id: uuid.UUID) -> Category:
    result = await db.execute(
        select(Category).where(Category.id == cat_id, Category.org_id == org_id)
    )
    cat = result.scalar_one_or_none()
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")
    return cat


async def create_category(db: AsyncSession, org_id: uuid.UUID, data: CategoryCreate) -> Category:
    cat = Category(id=uuid.uuid4(), org_id=org_id, **data.model_dump())
    db.add(cat)
    await db.flush()
    return cat


async def update_category(db: AsyncSession, org_id: uuid.UUID, cat_id: uuid.UUID, data: CategoryUpdate) -> Category:
    cat = await get_category(db, org_id, cat_id)
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(cat, field, value)
    return cat


async def delete_or_archive_category(db: AsyncSession, org_id: uuid.UUID, cat_id: uuid.UUID) -> dict:
    cat = await get_category(db, org_id, cat_id)

    count_result = await db.execute(
        select(func.count()).select_from(Expense).where(Expense.category_id == cat_id)
    )
    if count_result.scalar():
        cat.is_archived = True
        return {"action": "archived", "id": str(cat_id)}

    await db.delete(cat)
    return {"action": "deleted", "id": str(cat_id)}
