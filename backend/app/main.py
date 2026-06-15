import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.router import api_router
from app.core.config import settings

# Import all models so SQLAlchemy registers their mappers at startup
import app.models.employee      # noqa: F401
import app.models.customer      # noqa: F401
import app.models.conversation  # noqa: F401
import app.models.message       # noqa: F401
import app.models.ticket        # noqa: F401
import app.models.knowledge_doc # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: verify DB connectivity
    from app.core.dependencies import async_session, get_redis
    from sqlalchemy import text

    try:
        async with async_session() as db:
            await db.execute(text("SELECT 1"))
    except Exception:
        pass  # DB not required at startup — lazy init on first request

    # Start periodic auto-dispatch: assign pending tickets to available agents
    _auto_dispatch_task = asyncio.create_task(_periodic_auto_dispatch())

    yield

    _auto_dispatch_task.cancel()
    try:
        await _auto_dispatch_task
    except asyncio.CancelledError:
        pass


async def _periodic_auto_dispatch():
    """Periodically auto-assign pending tickets to available agents (every 30s).
    Wires the original dequeue_ticket design: FIFO pop and assign to online agent."""
    from app.core.dependencies import async_session, get_redis
    from app.services.queue_service import auto_dispatch
    while True:
        try:
            async with async_session() as db:
                redis = get_redis()
                await auto_dispatch(db, redis)
        except Exception:
            pass
        await asyncio.sleep(30)


app = FastAPI(
    title="AI Customer Service",
    description="AI智能客服系统",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)
