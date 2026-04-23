import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.subscription import SubscriptionListResponse, SubscriptionResponse
from app.services import recurring_service

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])


@router.get("", response_model=SubscriptionListResponse)
async def list_subscriptions(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await recurring_service.list_subscriptions(db, user.org_id)


@router.patch("/{rule_id}/pause", response_model=SubscriptionResponse)
async def pause(
    rule_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await recurring_service.pause_subscription(db, user.org_id, rule_id)


@router.patch("/{rule_id}/resume", response_model=SubscriptionResponse)
async def resume(
    rule_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await recurring_service.resume_subscription(db, user.org_id, rule_id)
