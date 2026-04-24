import uuid
from decimal import Decimal
from datetime import datetime, timezone
from dateutil.relativedelta import relativedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from app.models.expense import Expense
from app.models.category import Category
from app.models.recurring_rule import RecurringRule, Frequency
from app.models.user import User, UserRole
from app.schemas.dashboard import DashboardResponse, CategoryBreakdown, MonthlyPoint
from app.schemas.expense import ExpenseResponse
from app.services.budget_service import get_budget_status


async def get_dashboard(db: AsyncSession, user: User, year: int, month: int) -> DashboardResponse:
    org_id = user.org_id
    scope = Expense.org_id == org_id if user.role == UserRole.ADMIN else Expense.user_id == user.id

    # total_month
    total_result = await db.execute(
        select(func.sum(Expense.amount)).where(
            scope,
            func.extract("year", Expense.expense_date) == year,
            func.extract("month", Expense.expense_date) == month,
        )
    )
    total_month = total_result.scalar() or Decimal("0")

    # total_prev_month
    prev = datetime(year, month, 1) - relativedelta(months=1)
    prev_result = await db.execute(
        select(func.sum(Expense.amount)).where(
            scope,
            func.extract("year", Expense.expense_date) == prev.year,
            func.extract("month", Expense.expense_date) == prev.month,
        )
    )
    total_prev_month = prev_result.scalar() or Decimal("0")

    # transaction_count
    count_result = await db.execute(
        select(func.count()).select_from(Expense).where(
            scope,
            func.extract("year", Expense.expense_date) == year,
            func.extract("month", Expense.expense_date) == month,
        )
    )
    transaction_count = count_result.scalar() or 0

    # by_category
    cat_result = await db.execute(
        select(Category.id, Category.name, Category.color_hex, func.sum(Expense.amount).label("total"))
        .join(Expense, Expense.category_id == Category.id)
        .where(
            scope,
            func.extract("year", Expense.expense_date) == year,
            func.extract("month", Expense.expense_date) == month,
        )
        .group_by(Category.id, Category.name, Category.color_hex)
        .order_by(func.sum(Expense.amount).desc())
    )
    cat_rows = cat_result.all()
    cat_total = sum(r.total for r in cat_rows) or Decimal("1")
    by_category = [
        CategoryBreakdown(
            category_id=r.id,
            category_name=r.name,
            category_color=r.color_hex,
            total=r.total,
            pct=float(r.total) / float(cat_total),
        )
        for r in cat_rows
    ]

    # monthly_trend (12 months)
    trend_start = datetime(year, month, 1) - relativedelta(months=11)
    trend_result = await db.execute(
        select(
            func.extract("year", Expense.expense_date).label("yr"),
            func.extract("month", Expense.expense_date).label("mo"),
            func.sum(Expense.amount).label("total"),
        )
        .where(
            scope,
            Expense.expense_date >= trend_start.date(),
        )
        .group_by("yr", "mo")
        .order_by("yr", "mo")
    )
    monthly_trend = [
        MonthlyPoint(year=int(r.yr), month=int(r.mo), total=r.total)
        for r in trend_result.all()
    ]

    # budget_status
    budget_status = await get_budget_status(db, org_id, year, month)

    # budget_remaining
    total_budget = sum(b.budget_amount for b in budget_status) if budget_status else None
    budget_remaining = (total_budget - total_month) if total_budget else None

    # subscriptions
    sub_result = await db.execute(
        select(RecurringRule).where(RecurringRule.org_id == org_id, RecurringRule.is_active == True)
    )
    subs = sub_result.scalars().all()
    sub_count = len(subs)
    sub_monthly = sum(
        r.amount if r.frequency == Frequency.MONTHLY else r.amount / 12
        for r in subs
    )

    # recent_transactions
    recent_result = await db.execute(
        select(Expense)
        .options(selectinload(Expense.category), selectinload(Expense.user))
        .where(scope)
        .order_by(Expense.expense_date.desc(), Expense.created_at.desc())
        .limit(5)
    )
    recent = list(recent_result.scalars().all())

    return DashboardResponse(
        total_month=total_month,
        total_prev_month=total_prev_month,
        budget_remaining=budget_remaining,
        transaction_count=transaction_count,
        subscription_monthly=sub_monthly,
        subscription_count=sub_count,
        by_category=by_category,
        monthly_trend=monthly_trend,
        budget_status=budget_status,
        recent_transactions=[ExpenseResponse.model_validate(e) for e in recent],
    )
