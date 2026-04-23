import uuid
import math
from decimal import Decimal
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.expense import ExpenseCreate, ExpenseUpdate, ExpenseCreateResponse, ExpenseListResponse, ExpenseResponse
from app.services import expense_service

router = APIRouter(prefix="/expenses", tags=["expenses"])


@router.post("", response_model=ExpenseCreateResponse, status_code=201)
async def create_expense(
    data: ExpenseCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    expense, budget_pct = await expense_service.create_expense(db, user, data)
    resp = ExpenseCreateResponse.model_validate(expense)
    resp.budget_pct = budget_pct
    return resp


@router.get("", response_model=ExpenseListResponse)
async def list_expenses(
    period_year: Optional[int] = None,
    period_month: Optional[int] = None,
    category_id: Optional[uuid.UUID] = None,
    user_id: Optional[uuid.UUID] = None,
    amount_min: Optional[Decimal] = None,
    amount_max: Optional[Decimal] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    items, total = await expense_service.list_expenses(
        db, user, period_year, period_month, category_id, user_id, amount_min, amount_max, search, page, per_page
    )
    return ExpenseListResponse(
        items=[ExpenseResponse.model_validate(e) for e in items],
        total=total,
        page=page,
        per_page=per_page,
        pages=math.ceil(total / per_page) if total else 0,
    )


@router.get("/{expense_id}", response_model=ExpenseResponse)
async def get_expense(
    expense_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await expense_service.get_expense(db, user, expense_id)


@router.put("/{expense_id}", response_model=ExpenseResponse)
async def update_expense(
    expense_id: uuid.UUID,
    data: ExpenseUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await expense_service.update_expense(db, user, expense_id, data)


@router.delete("/{expense_id}", status_code=204)
async def delete_expense(
    expense_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await expense_service.delete_expense(db, user, expense_id)
