import uuid
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from fastapi import HTTPException
from app.models.budget import Budget
from app.models.expense import Expense
from app.models.category import Category
from app.schemas.budget import BudgetCreate, BudgetUpdate, BudgetStatusResponse


async def list_budgets(db: AsyncSession, org_id: uuid.UUID) -> list[Budget]:
    result = await db.execute(select(Budget).where(Budget.org_id == org_id).order_by(Budget.period_year.desc(), Budget.period_month.desc()))
    return list(result.scalars().all())


async def create_budget(db: AsyncSession, org_id: uuid.UUID, data: BudgetCreate) -> Budget:
    existing = await db.execute(
        select(Budget).where(
            Budget.category_id == data.category_id,
            Budget.org_id == org_id,
            Budget.period_year == data.period_year,
            Budget.period_month == data.period_month,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Budget already exists for this category/period")

    budget = Budget(id=uuid.uuid4(), org_id=org_id, **data.model_dump())
    db.add(budget)
    await db.flush()
    return budget


async def update_budget(db: AsyncSession, org_id: uuid.UUID, budget_id: uuid.UUID, data: BudgetUpdate) -> Budget:
    result = await db.execute(select(Budget).where(Budget.id == budget_id, Budget.org_id == org_id))
    budget = result.scalar_one_or_none()
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    budget.amount = data.amount
    return budget


async def get_budget_status(db: AsyncSession, org_id: uuid.UUID, year: int, month: int) -> list[BudgetStatusResponse]:
    budgets_result = await db.execute(
        select(Budget, Category)
        .join(Category, Budget.category_id == Category.id)
        .where(Budget.org_id == org_id, Budget.period_year == year, Budget.period_month == month)
    )
    rows = budgets_result.all()

    statuses = []
    for budget, category in rows:
        spent_result = await db.execute(
            select(func.sum(Expense.amount)).where(
                Expense.category_id == budget.category_id,
                Expense.org_id == org_id,
                func.extract("year", Expense.expense_date) == year,
                func.extract("month", Expense.expense_date) == month,
            )
        )
        spent = spent_result.scalar() or Decimal("0")
        pct = float(spent) / float(budget.amount) if budget.amount > 0 else 0.0
        status = "over" if pct >= 1.0 else ("warn" if pct >= 0.8 else "safe")

        statuses.append(BudgetStatusResponse(
            budget_id=budget.id,
            category_id=category.id,
            category_name=category.name,
            category_icon=category.icon,
            budget_amount=budget.amount,
            spent_amount=spent,
            pct=pct,
            status=status,
        ))

    return statuses
