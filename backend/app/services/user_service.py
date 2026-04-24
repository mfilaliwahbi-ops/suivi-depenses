import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException
from app.models.user import User, UserRole
from app.schemas.user import UserRoleUpdate


async def list_users(db: AsyncSession, org_id: uuid.UUID) -> list[User]:
    result = await db.execute(
        select(User).where(User.org_id == org_id).order_by(User.created_at)
    )
    return list(result.scalars().all())


async def update_role(db: AsyncSession, org_id: uuid.UUID, target_id: uuid.UUID, data: UserRoleUpdate) -> User:
    result = await db.execute(select(User).where(User.id == target_id, User.org_id == org_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.role = data.role
    return user


async def deactivate_user(db: AsyncSession, org_id: uuid.UUID, target_id: uuid.UUID) -> None:
    result = await db.execute(select(User).where(User.id == target_id, User.org_id == org_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = False
