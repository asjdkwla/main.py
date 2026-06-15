import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from app.models.base import Base
from app.core.config import settings

# Import all models so they register with Base.metadata
import app.models.employee      # noqa: F401
import app.models.customer      # noqa: F401
import app.models.conversation  # noqa: F401
import app.models.message       # noqa: F401
import app.models.ticket        # noqa: F401
import app.models.knowledge_doc # noqa: F401


async def init_db():
    engine = create_async_engine(settings.MYSQL_URL, echo=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(init_db())
    print("Database tables created successfully.")
