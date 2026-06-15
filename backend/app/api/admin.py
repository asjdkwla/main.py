from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.dependencies import get_db
from app.services import ticket_service

router = APIRouter(prefix="/admin", tags=["admin"])


# Ticket management
@router.get("/tickets")
async def list_tickets(
    status: str | None = None,
    category: str | None = None,
    complexity: str | None = None,
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    tickets = await ticket_service.get_tickets(db, status, category, complexity, limit=limit, offset=offset)
    return {"tickets": tickets, "total": len(tickets)}


@router.get("/tickets/{ticket_id}")
async def ticket_detail(ticket_id: str, db: AsyncSession = Depends(get_db)):
    ticket = await ticket_service.get_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    from app.schemas.ticket import TicketResponse
    return {"ticket": TicketResponse.model_validate(ticket).model_dump()}


@router.patch("/tickets/{ticket_id}/assign")
async def assign_ticket(ticket_id: str, agent_id: str, db: AsyncSession = Depends(get_db)):
    ticket = await ticket_service.update_ticket(db, ticket_id, {"assigned_agent_id": agent_id, "status": "in_progress"})
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    from app.schemas.ticket import TicketResponse
    return {"ticket": TicketResponse.model_validate(ticket).model_dump(), "message": "派单成功"}
