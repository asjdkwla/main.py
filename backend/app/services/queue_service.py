from redis.asyncio import Redis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.employee import Employee
from app.models.ticket import ServiceTicket

QUEUE_KEY = "handoff_queue"


async def enqueue_ticket(redis: Redis, ticket_id: str) -> None:
    import time
    await redis.zadd(QUEUE_KEY, {ticket_id: time.time()})


async def dequeue_ticket(redis: Redis) -> str | None:
    """FIFO pop: remove and return the oldest pending ticket from Redis queue."""
    result = await redis.zpopmin(QUEUE_KEY, 1)
    if result:
        return result[0][0]
    return None


async def claim_ticket(redis: Redis, ticket_id: str) -> bool:
    removed = await redis.zrem(QUEUE_KEY, ticket_id)
    return removed > 0


async def get_queue_length(redis: Redis) -> int:
    return await redis.zcard(QUEUE_KEY)


async def auto_dispatch(db: AsyncSession, redis: Redis) -> dict | None:
    """Auto-assign oldest pending ticket to an online agent with spare capacity.
    Uses the original dequeue_ticket FIFO mechanism for fairness.
    Returns {ticket_id, agent_id, agent_name} or None if no match."""
    # Find oldest pending ticket (from MySQL for agent assignment details)
    result = await db.execute(
        select(ServiceTicket)
        .where(ServiceTicket.status == "pending_human")
        .order_by(ServiceTicket.created_at.asc())
        .limit(1)
    )
    ticket = result.scalar_one_or_none()
    if not ticket:
        return None

    # Find online agent with lowest load who has spare capacity
    result = await db.execute(
        select(Employee)
        .where(Employee.role == "agent")
        .where(Employee.status == "online")
        .where(Employee.current_load < Employee.max_load)
        .order_by(Employee.current_load.asc())
        .limit(1)
    )
    agent = result.scalar_one_or_none()
    if not agent:
        return None

    # Assign ticket and update loads
    ticket.assigned_agent_id = agent.id
    ticket.status = "in_progress"
    agent.current_load = (agent.current_load or 0) + 1
    await db.commit()

    # Remove from Redis queue (same as manual claim)
    await dequeue_ticket(redis)

    return {"ticket_id": ticket.id, "agent_id": agent.id, "agent_name": agent.name}
