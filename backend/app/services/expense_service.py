import uuid
from datetime import date
from decimal import Decimal
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from sqlalchemy.orm import selectinload
from fastapi import HTTPException
from app.models.expense import Expense
from app.models.budget import Budget
from app.models.recurring_rule import RecurringRule, Frequency
from app.models.user import User, UserRole
from app.schemas.expense import ExpenseCreate, ExpenseUpdate


async def _budget_pct(db: AsyncSession, org_id: uuid.UUID, category_id: uuid.UUID, year: int, month: int) -> Optional[float]:
    budget_result = await db.execute(
        select(Budget).where(
            Budget.category_id == category_id,
            Budget.org_id == org_id,
            Budget.period_year == year,
            Budget.period_month == month,
        )
    )
    budget = budget_result.scalar_one_or_none()
    if not budget:
        return None

    spent_result = await db.execute(
        select(func.sum(Expense.amount)).where(
            Expense.category_id == category_id,
            Expense.org_id == org_id,
            func.extract("year", Expense.expense_date) == year,
            func.extract("month", Expense.expense_date) == month,
        )
    )
    spent = spent_result.scalar() or Decimal("0")
    return float(spent) / float(budget.amount)


async def create_expense(db: AsyncSession, user: User, data: ExpenseCreate) -> tuple[Expense, Optional[float]]:
    rule_id = None

    if data.is_recurring and data.frequency:
        from datetime import datetime, timezone
        from dateutil.relativedelta import relativedelta

        now = datetime.now(timezone.utc)
        if data.frequency == Frequency.MONTHLY:
            next_run = now.replace(day=data.expense_date.day) + relativedelta(months=1)
        else:
            next_run = now.replace(day=data.expense_date.day) + relativedelta(years=1)

        rule = RecurringRule(
            id=uuid.uuid4(),
            org_id=user.org_id,
            user_id=user.id,
            category_id=data.category_id,
            title=data.title,
            amount=data.amount,
            currency=data.currency,
            frequency=data.frequency,
            next_run_at=next_run,
        )
        db.add(rule)
        await db.flush()
        rule_id = rule.id

    expense = Expense(
        id=uuid.uuid4(),
        user_id=user.id,
        org_id=user.org_id,
        category_id=data.category_id,
        rule_id=rule_id,
        title=data.title,
        amount=data.amount,
        currency=data.currency,
        expense_date=data.expense_date,
        note=data.note,
        is_recurring=data.is_recurring,
    )
    db.add(expense)
    await db.flush()

    budget_pct = None
    if data.category_id:
        budget_pct = await _budget_pct(db, user.org_id, data.category_id, data.expense_date.year, data.expense_date.month)

    return expense, budget_pct


async def list_expenses(
    db: AsyncSession,
    user: User,
    period_year: Optional[int] = None,
    period_month: Optional[int] = None,
    category_id: Optional[uuid.UUID] = None,
    user_id_filter: Optional[uuid.UUID] = None,
    amount_min: Optional[Decimal] = None,
    amount_max: Optional[Decimal] = None,
    search: Optional[str] = None,
    page: int = 1,
    per_page: int = 20,
) -> tuple[list[Expense], int]:
    q = (
        select(Expense)
        .options(selectinload(Expense.category), selectinload(Expense.user))
    )

    if user.role == UserRole.MEMBER:
        q = q.where(Expense.user_id == user.id)
    else:
        q = q.where(Expense.org_id == user.org_id)
        if user_id_filter:
            q = q.where(Expense.user_id == user_id_filter)

    if period_year and period_month:
        q = q.where(
            func.extract("year", Expense.expense_date) == period_year,
            func.extract("month", Expense.expense_date) == period_month,
        )
    if category_id:
        q = q.where(Expense.category_id == category_id)
    if amount_min is not None:
        q = q.where(Expense.amount >= amount_min)
    if amount_max is not None:
        q = q.where(Expense.amount <= amount_max)
    if search:
        q = q.where(Expense.title.ilike(f"%{search}%"))

    count_result = await db.execute(select(func.count()).select_from(q.subquery()))
    total = count_result.scalar() or 0

    q = q.order_by(Expense.expense_date.desc(), Expense.created_at.desc())
    q = q.offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(q)
    return list(result.scalars().all()), total


async def get_expense(db: AsyncSession, user: User, expense_id: uuid.UUID) -> Expense:
    q = select(Expense).options(selectinload(Expense.category), selectinload(Expense.user)).where(Expense.id == expense_id)
    if user.role == UserRole.MEMBER:
        q = q.where(Expense.user_id == user.id)
    else:
        q = q.where(Expense.org_id == user.org_id)
    result = await db.execute(q)
    expense = result.scalar_one_or_none()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


async def update_expense(db: AsyncSession, user: User, expense_id: uuid.UUID, data: ExpenseUpdate) -> Expense:
    expense = await get_expense(db, user, expense_id)
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(expense, field, value)
    return expense


async def delete_expense(db: AsyncSession, user: User, expense_id: uuid.UUID) -> None:
    expense = await get_expense(db, user, expense_id)
    await db.delete(expense)
