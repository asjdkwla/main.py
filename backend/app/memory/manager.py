from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.mysql import insert as mysql_insert
from sqlalchemy import text
from app.memory.short_term import ShortTermMemory
from app.memory.long_term import LongTermMemory
import uuid


class MemoryManager:
    def __init__(self, redis: Redis, db: AsyncSession | None = None):
        self.short_term = ShortTermMemory(redis)
        self.long_term = LongTermMemory()
        self.db = db

    async def load_session(self, session_id: str, user_id: str | None = None) -> dict:
        history = await self.short_term.get_history(session_id)
        state = await self.short_term.get_state(session_id)

        user_context = None
        if user_id:
            user_context = self.long_term.get_user_context(user_id)

        return {
            "history": history,
            "state": state,
            "user_context": user_context,
        }

    async def save_message(self, session_id: str, role: str, content: str, metadata: dict | None = None) -> None:
        # Redis (fast access)
        await self.short_term.add_message(session_id, role, content, metadata)

        # MySQL (persistent audit trail)
        if self.db:
            await _persist_message(self.db, session_id, role, content, metadata)

    async def save_state(self, session_id: str, state: dict) -> None:
        await self.short_term.set_state(session_id, state)

    async def end_session(self, session_id: str, user_id: str | None = None, summary: str = "") -> None:
        if user_id and summary:
            self.long_term.upsert_user_profile(user_id, summary)
        await self.short_term.clear(session_id)


async def _persist_message(
    db: AsyncSession,
    conversation_id: str,
    role: str,
    content: str,
    metadata: dict | None = None,
) -> None:
    """Insert a message row into MySQL messages table."""
    try:
        await db.execute(
            text(
                "INSERT INTO messages (id, conversation_id, role, content, metadata_json) "
                "VALUES (:id, :conv_id, :role, :content, :meta)"
            ),
            {
                "id": str(uuid.uuid4()),
                "conv_id": conversation_id,
                "role": role,
                "content": content,
                "meta": _json_dumps(metadata) if metadata else None,
            },
        )
        await db.commit()
    except Exception:
        await db.rollback()  # Message persistence is best-effort, don't crash the chat


def _json_dumps(obj: dict) -> str:
    import json
    return json.dumps(obj, ensure_ascii=False)
