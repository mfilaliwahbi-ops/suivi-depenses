from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from app.database import async_session
from app.services.recurring_service import process_due_rules

scheduler = AsyncIOScheduler()


async def _run_recurring():
    async with async_session() as db:
        count = await process_due_rules(db)
        if count:
            print(f"[scheduler] inserted {count} recurring expense(s)")


def start_scheduler():
    scheduler.add_job(_run_recurring, IntervalTrigger(hours=1), id="recurring", replace_existing=True)
    scheduler.start()


def stop_scheduler():
    scheduler.shutdown(wait=False)
