from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.core.dependencies import get_db, get_redis, get_chroma_client
from app.schemas.common import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check(db: AsyncSession = Depends(get_db)):
    services = {}

    try:
        await db.execute(text("SELECT 1"))
        services["mysql"] = "up"
    except Exception:
        services["mysql"] = "down"

    try:
        r = get_redis()
        await r.ping()
        services["redis"] = "up"
    except Exception:
        services["redis"] = "down"

    try:
        c = get_chroma_client()
        c.heartbeat()
        services["chromadb"] = "up"
    except Exception:
        services["chromadb"] = "down"

    services["bailian"] = "up"

    all_up = all(v == "up" for v in services.values())
    return {"status": "ok" if all_up else "degraded", "services": services}
