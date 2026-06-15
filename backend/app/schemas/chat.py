from pydantic import BaseModel


class ChatRequest(BaseModel):
    message: str
    session_id: str
    customer_id: str | None = None


class ChatResponse(BaseModel):
    session_id: str
    message: str
    tier: str | None = None
    category: str | None = None
    handoff: bool = False
    ticket_id: str | None = None
