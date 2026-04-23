from uuid import UUID
from datetime import date, datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict, field_validator
from app.models.recurring_rule import Frequency


class CategoryBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    icon: Optional[str] = None
    color_hex: Optional[str] = None


class UserBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    full_name: str


class ExpenseCreate(BaseModel):
    title: str
    amount: Decimal
    currency: str = "EUR"
    expense_date: date
    category_id: Optional[UUID] = None
    note: Optional[str] = None
    is_recurring: bool = False
    frequency: Optional[Frequency] = None

    @field_validator("amount")
    @classmethod
    def positive_amount(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("amount must be positive")
        return v


class ExpenseUpdate(BaseModel):
    title: Optional[str] = None
    amount: Optional[Decimal] = None
    currency: Optional[str] = None
    expense_date: Optional[date] = None
    category_id: Optional[UUID] = None
    note: Optional[str] = None

    @field_validator("amount")
    @classmethod
    def positive_amount(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        if v is not None and v <= 0:
            raise ValueError("amount must be positive")
        return v


class ExpenseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    amount: Decimal
    currency: str
    expense_date: date
    note: Optional[str] = None
    is_recurring: bool
    user_id: UUID
    org_id: UUID
    category_id: Optional[UUID] = None
    rule_id: Optional[UUID] = None
    created_at: datetime
    category: Optional[CategoryBrief] = None
    user: Optional[UserBrief] = None


class ExpenseCreateResponse(ExpenseResponse):
    budget_pct: Optional[float] = None


class ExpenseListResponse(BaseModel):
    items: list[ExpenseResponse]
    total: int
    page: int
    per_page: int
    pages: int
