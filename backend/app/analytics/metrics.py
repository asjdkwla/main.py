from datetime import datetime, timedelta
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def get_overview(db: AsyncSession) -> dict:
    result = await db.execute(text("""
        SELECT
            COUNT(*) as total,
            SUM(CASE WHEN resolution_type = 'ai' THEN 1 ELSE 0 END) as auto_resolved,
            SUM(CASE WHEN status = 'pending_human' THEN 1 ELSE 0 END) as pending_queue
        FROM service_tickets
    """))
    row = result.fetchone()
    total = int(row[0] or 0)
    auto_resolved = int(row[1] or 0)
    pending = int(row[2] or 0)
    auto_rate = round(auto_resolved / total * 100, 1) if total > 0 else 0

    # Time saved estimate: assume 15 min per human ticket vs 0.5 min per AI ticket
    time_saved = round(auto_resolved * 14.5 / 60, 1)  # hours
    efficiency = round(auto_resolved / max(total, 1) * 100, 1)

    return {
        "total_tickets": total,
        "auto_resolved": auto_resolved,
        "auto_resolution_rate": auto_rate,
        "time_saved_hours": time_saved,
        "efficiency_gain_pct": efficiency,
        "pending_queue": pending,
    }


async def get_category_distribution(db: AsyncSession, days: int = 30) -> list[dict]:
    result = await db.execute(text("""
        SELECT category, COUNT(*) as count
        FROM service_tickets
        WHERE created_at >= DATE_SUB(NOW(), INTERVAL :days DAY) AND category IS NOT NULL
        GROUP BY category
        ORDER BY count DESC
    """), {"days": days})
    rows = result.fetchall()
    total = sum(int(r[1]) for r in rows) or 1
    return [{"category": r[0], "count": int(r[1]), "percentage": round(int(r[1]) / total * 100, 1)} for r in rows]


async def get_complexity_distribution(db: AsyncSession, days: int = 30) -> list[dict]:
    result = await db.execute(text("""
        SELECT complexity, COUNT(*) as count
        FROM service_tickets
        WHERE created_at >= DATE_SUB(NOW(), INTERVAL :days DAY) AND complexity IS NOT NULL
        GROUP BY complexity
    """), {"days": days})
    rows = result.fetchall()
    total = sum(int(r[1]) for r in rows) or 1
    return [{"complexity": r[0], "count": int(r[1]), "percentage": round(int(r[1]) / total * 100, 1)} for r in rows]


async def get_trend(db: AsyncSession, days: int = 7) -> list[dict]:
    result = await db.execute(text("""
        SELECT
            DATE(created_at) as date,
            COUNT(*) as total,
            SUM(CASE WHEN resolution_type = 'ai' THEN 1 ELSE 0 END) as auto_resolved
        FROM service_tickets
        WHERE created_at >= DATE_SUB(NOW(), INTERVAL :days DAY)
        GROUP BY DATE(created_at)
        ORDER BY date
    """), {"days": days})
    rows = result.fetchall()
    return [
        {
            "date": str(r[0]),
            "total": int(r[1]),
            "auto_resolved": int(r[2] or 0),
            "auto_rate": round(int(r[2] or 0) / max(int(r[1]), 1) * 100, 1),
        }
        for r in rows
    ]


async def get_repeat_rate(db: AsyncSession) -> list[dict]:
    result = await db.execute(text("""
        SELECT t.category,
               COUNT(*) as total,
               GREATEST(COUNT(*) - COUNT(DISTINCT CONCAT(t.customer_id, ':', t.category)), 0) as repeats
        FROM service_tickets t
        WHERE t.created_at >= DATE_SUB(NOW(), INTERVAL 1 DAY)
          AND t.customer_id IS NOT NULL
        GROUP BY t.category
    """))
    rows = result.fetchall()
    return [
        {
            "category": r[0] or "unknown",
            "repeat_count": int(r[2] or 0),
            "repeat_rate": round(int(r[2] or 0) / max(int(r[1]), 1) * 100, 1),
        }
        for r in rows
    ]
