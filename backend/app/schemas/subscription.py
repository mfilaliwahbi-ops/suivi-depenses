from uuid import UUID
from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict
from app.models.recurring_rule import Frequency
from app.schemas.category import CategoryResponse


class SubscriptionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    amount: Decimal
    currency: str
    frequency: Frequency
    next_run_at: datetime
    is_active: bool
    category_id: Optional[UUID] = None
    created_at: datetime


class SubscriptionListResponse(BaseModel):
    items: list[SubscriptionResponse]
    monthly_total: Decimal
    annual_total: Decimal
    next_charge_amount: Optional[Decimal] = None
    next_charge_days: Optional[int] = None
