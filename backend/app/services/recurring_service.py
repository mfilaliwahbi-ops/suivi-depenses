import uuid
from datetime import datetime, timezone
from dateutil.relativedelta import relativedelta
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException
from app.models.recurring_rule import RecurringRule, Frequency
from app.models.expense import Expense
from app.schemas.subscription import SubscriptionListResponse, SubscriptionResponse


async def list_subscriptions(db: AsyncSession, org_id: uuid.UUID) -> SubscriptionListResponse:
    result = await db.execute(
        select(RecurringRule)
        .where(RecurringRule.org_id == org_id)
        .order_by(RecurringRule.is_active.desc(), RecurringRule.next_run_at)
    )
    rules = list(result.scalars().all())

    active = [r for r in rules if r.is_active]
    monthly_total = sum(
        r.amount if r.frequency == Frequency.MONTHLY else r.amount / 12
        for r in active
    )
    annual_total = monthly_total * 12

    now = datetime.now(timezone.utc)
    next_rule = min(active, key=lambda r: r.next_run_at, default=None) if active else None
    next_charge_days = (next_rule.next_run_at - now).days if next_rule else None
    next_charge_amount = next_rule.amount if next_rule else None

    return SubscriptionListResponse(
        items=[SubscriptionResponse.model_validate(r) for r in rules],
        monthly_total=Decimal(str(monthly_total)),
        annual_total=Decimal(str(annual_total)),
        next_charge_amount=next_charge_amount,
        next_charge_days=next_charge_days,
    )


async def pause_subscription(db: AsyncSession, org_id: uuid.UUID, rule_id: uuid.UUID) -> RecurringRule:
    result = await db.execute(
        select(RecurringRule).where(RecurringRule.id == rule_id, RecurringRule.org_id == org_id)
    )
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=404, detail="Subscription not found")
    rule.is_active = False
    return rule


async def resume_subscription(db: AsyncSession, org_id: uuid.UUID, rule_id: uuid.UUID) -> RecurringRule:
    result = await db.execute(
        select(RecurringRule).where(RecurringRule.id == rule_id, RecurringRule.org_id == org_id)
    )
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=404, detail="Subscription not found")
    rule.is_active = True
    return rule


async def process_due_rules(db: AsyncSession) -> int:
    now = datetime.now(timezone.utc)
    result = await db.execute(
        select(RecurringRule).where(RecurringRule.is_active == True, RecurringRule.next_run_at <= now)
    )
    rules = result.scalars().all()

    inserted = 0
    for rule in rules:
        expense = Expense(
            id=uuid.uuid4(),
            user_id=rule.user_id,
            org_id=rule.org_id,
            category_id=rule.category_id,
            rule_id=rule.id,
            title=rule.title,
            amount=rule.amount,
            currency=rule.currency,
            expense_date=now.date(),
            is_recurring=True,
        )
        db.add(expense)

        if rule.frequency == Frequency.MONTHLY:
            rule.next_run_at = rule.next_run_at + relativedelta(months=1)
        else:
            rule.next_run_at = rule.next_run_at + relativedelta(years=1)

        inserted += 1

    await db.commit()
    return inserted
