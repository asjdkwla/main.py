from datetime import datetime
from pydantic import BaseModel


class TicketResponse(BaseModel):
    id: str
    conversation_id: str | None
    customer_id: str | None
    assigned_agent_id: str | None
    category: str | None
    complexity: str | None
    intent: str | None
    sentiment: str | None
    classifier_confidence: float | None
    status: str
    priority: str
    resolution_type: str | None
    subject: str | None
    summary: str | None
    handoff_reason: str | None
    created_at: datetime | None
    closed_at: datetime | None

    class Config:
        from_attributes = True


class TicketUpdate(BaseModel):
    status: str | None = None
    assigned_agent_id: str | None = None
    resolution: str | None = None
    priority: str | None = None
