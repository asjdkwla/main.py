from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
import chromadb
from app.core.config import settings

engine = create_async_engine(settings.MYSQL_URL, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

_redis = None
_chroma_client = None


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session


def get_redis():
    global _redis
    if _redis is not None:
        return _redis
    # Try real Redis first (with connectivity check), fall back to fakeredis
    try:
        import socket
        from urllib.parse import urlparse
        url = urlparse(settings.REDIS_URL)
        host = url.hostname or "localhost"
        port = url.port or 6379
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        reachable = sock.connect_ex((host, port)) == 0
        sock.close()
        if reachable:
            from redis.asyncio import Redis
            _redis = Redis.from_url(settings.REDIS_URL, decode_responses=True)
        else:
            raise ConnectionError("Redis not reachable")
    except Exception:
        import fakeredis.aioredis
        _redis = fakeredis.aioredis.FakeRedis(decode_responses=True)
    return _redis


def get_chroma_client():
    global _chroma_client
    if _chroma_client is not None:
        return _chroma_client
    # Try HTTP client first (Docker), fall back to PersistentClient
    try:
        _chroma_client = chromadb.HttpClient(host=settings.CHROMA_HOST, port=settings.CHROMA_PORT)
        _chroma_client.heartbeat()
    except Exception:
        _chroma_client = chromadb.PersistentClient(path="./chroma_data")
    return _chroma_client
