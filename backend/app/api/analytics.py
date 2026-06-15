from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.dependencies import get_db
from app.analytics.metrics import get_overview, get_category_distribution, get_complexity_distribution, get_trend, get_repeat_rate
from app.schemas.analytics import DashboardOverview, CategoryDistribution, ComplexityDistribution, TrendDataPoint, RepeatRateItem

router = APIRouter(prefix="/admin", tags=["analytics"])


@router.get("/analytics/overview", response_model=DashboardOverview)
async def analytics_overview(db: AsyncSession = Depends(get_db)):
    return await get_overview(db)


@router.get("/analytics/categories", response_model=List[CategoryDistribution])
async def analytics_categories(days: int = 30, db: AsyncSession = Depends(get_db)):
    return await get_category_distribution(db, days)


@router.get("/analytics/complexity", response_model=List[ComplexityDistribution])
async def analytics_complexity(days: int = 30, db: AsyncSession = Depends(get_db)):
    return await get_complexity_distribution(db, days)


@router.get("/analytics/trend", response_model=List[TrendDataPoint])
async def analytics_trend(days: int = 7, db: AsyncSession = Depends(get_db)):
    return await get_trend(db, days)


@router.get("/analytics/repeat-rate", response_model=List[RepeatRateItem])
async def analytics_repeat_rate(db: AsyncSession = Depends(get_db)):
    return await get_repeat_rate(db)


@router.get("/reports/daily")
async def daily_report(db: AsyncSession = Depends(get_db)):
    """Daily report endpoint — wires app.analytics.reporter.generate_daily_report."""
    from app.analytics.reporter import generate_daily_report
    return await generate_daily_report(db)


@router.get("/reports/similar-users")
async def similar_users(query: str = "", db: AsyncSession = Depends(get_db)):
    """Find users with similar profiles via long-term memory query_similar_users."""
    from app.memory.long_term import LongTermMemory
    ltm = LongTermMemory()
    results = ltm.query_similar_users(query or "customer preferences", k=10)
    return {"query": query, "results": results}
