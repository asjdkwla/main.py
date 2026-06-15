import uuid
from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.ticket import ServiceTicket


async def create_ticket(
    db: AsyncSession,
    conversation_id: str | None = None,
    customer_id: str | None = None,
    category: str | None = None,
    complexity: str | None = None,
    sentiment: str | None = None,
    handoff_reason: str | None = None,
    summary: str | None = None,
    classifier_confidence: float | None = None,
    resolution_type: str | None = None,
) -> ServiceTicket:
    ticket = ServiceTicket(
        id=str(uuid.uuid4()),
        conversation_id=conversation_id,
        customer_id=customer_id,
        category=category,
        complexity=complexity,
        sentiment=sentiment,
        handoff_reason=handoff_reason,
        summary=summary,
        classifier_confidence=classifier_confidence,
        resolution_type=resolution_type,
        status="pending_human" if handoff_reason else ("resolved" if resolution_type == "ai" else "pending_ai"),
    )
    db.add(ticket)
    await db.commit()
    await db.refresh(ticket)
    return ticket


async def get_tickets(
    db: AsyncSession,
    status: str | None = None,
    category: str | None = None,
    complexity: str | None = None,
    assigned_agent_id: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[ServiceTicket]:
    query = select(ServiceTicket)
    if status:
        query = query.where(ServiceTicket.status == status)
    if category:
        query = query.where(ServiceTicket.category == category)
    if complexity:
        query = query.where(ServiceTicket.complexity == complexity)
    if assigned_agent_id:
        query = query.where(ServiceTicket.assigned_agent_id == assigned_agent_id)
    query = query.order_by(ServiceTicket.created_at.desc()).offset(offset).limit(limit)
    result = await db.execute(query)
    return list(result.scalars().all())


async def get_ticket(db: AsyncSession, ticket_id: str) -> ServiceTicket | None:
    result = await db.execute(select(ServiceTicket).where(ServiceTicket.id == ticket_id))
    return result.scalar_one_or_none()


async def update_ticket(db: AsyncSession, ticket_id: str, data: dict) -> ServiceTicket | None:
    ticket = await get_ticket(db, ticket_id)
    if not ticket:
        return None
    for key, value in data.items():
        if hasattr(ticket, key) and value is not None:
            setattr(ticket, key, value)
    if data.get("status") in ("resolved", "closed") and not ticket.closed_at:
        ticket.closed_at = datetime.utcnow()
    await db.commit()
    await db.refresh(ticket)
    return ticket


async def get_queue_count(db: AsyncSession) -> int:
    result = await db.execute(
        select(func.count()).select_from(ServiceTicket).where(ServiceTicket.status == "pending_human")
    )
    return result.scalar() or 0
