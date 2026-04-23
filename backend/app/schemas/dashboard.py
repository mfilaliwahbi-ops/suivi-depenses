from decimal import Decimal
from typing import Optional
from uuid import UUID
from pydantic import BaseModel
from app.schemas.expense import ExpenseResponse
from app.schemas.budget import BudgetStatusResponse


class CategoryBreakdown(BaseModel):
    category_id: Optional[UUID] = None
    category_name: str
    category_color: Optional[str] = None
    total: Decimal
    pct: float


class MonthlyPoint(BaseModel):
    year: int
    month: int
    total: Decimal


class DashboardResponse(BaseModel):
    total_month: Decimal
    total_prev_month: Decimal
    budget_remaining: Optional[Decimal] = None
    transaction_count: int
    subscription_monthly: Decimal
    subscription_count: int
    by_category: list[CategoryBreakdown]
    monthly_trend: list[MonthlyPoint]
    budget_status: list[BudgetStatusResponse]
    recent_transactions: list[ExpenseResponse]
