import json
from redis.asyncio import Redis

TTL_SECONDS = 1800  # 30 min
MAX_MESSAGES = 50


class ShortTermMemory:
    def __init__(self, redis: Redis):
        self.redis = redis

    def _msg_key(self, session_id: str) -> str:
        return f"session:{session_id}:messages"

    def _state_key(self, session_id: str) -> str:
        return f"session:{session_id}:state"

    async def add_message(self, session_id: str, role: str, content: str, metadata: dict | None = None) -> None:
        key = self._msg_key(session_id)
        from datetime import datetime
        meta = metadata or {}
        msg_data = {"role": role, "content": content, "metadata": meta, "timestamp": datetime.now().isoformat()}
        # Surface agent_name to top level for frontend display
        if meta.get("agent_name"):
            msg_data["agent_name"] = meta["agent_name"]
        msg = json.dumps(msg_data)
        await self.redis.rpush(key, msg)
        await self.redis.ltrim(key, -MAX_MESSAGES, -1)
        await self.redis.expire(key, TTL_SECONDS)

    async def get_history(self, session_id: str, last_n: int = 20) -> list[dict]:
        key = self._msg_key(session_id)
        items = await self.redis.lrange(key, -last_n, -1)
        return [json.loads(item) for item in items]

    async def set_state(self, session_id: str, state: dict) -> None:
        key = self._state_key(session_id)
        await self.redis.hset(key, mapping=state)
        await self.redis.expire(key, TTL_SECONDS)

    async def get_state(self, session_id: str) -> dict:
        key = self._state_key(session_id)
        return await self.redis.hgetall(key)

    async def clear(self, session_id: str) -> None:
        await self.redis.delete(self._msg_key(session_id), self._state_key(session_id))
