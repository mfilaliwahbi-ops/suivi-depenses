from uuid import UUID
from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict
from app.schemas.category import CategoryResponse


class BudgetCreate(BaseModel):
    category_id: UUID
    amount: Decimal
    period_year: int
    period_month: int


class BudgetUpdate(BaseModel):
    amount: Decimal


class BudgetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    category_id: UUID
    org_id: UUID
    amount: Decimal
    period_year: int
    period_month: int
    created_at: datetime


class BudgetStatusResponse(BaseModel):
    budget_id: UUID
    category_id: UUID
    category_name: str
    category_icon: Optional[str] = None
    budget_amount: Decimal
    spent_amount: Decimal
    pct: float
    status: str  # "safe" | "warn" | "over"
