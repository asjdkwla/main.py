# Stub for daily/weekly report generation
from sqlalchemy.ext.asyncio import AsyncSession
from app.analytics.metrics import get_overview, get_category_distribution, get_trend


async def generate_daily_report(db: AsyncSession) -> dict:
    overview = await get_overview(db)
    categories = await get_category_distribution(db, days=1)
    trend = await get_trend(db, days=7)
    return {
        "overview": overview,
        "categories": categories,
        "trend": trend,
    }
