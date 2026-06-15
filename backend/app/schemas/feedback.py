from datetime import datetime
from pydantic import BaseModel, field_validator


class FeedbackItem(BaseModel):
    id: str
    ticket_id: str
    agent_id: str | None
    scores: dict | None
    created_at: datetime | None

    class Config:
        from_attributes = True


class FeedbackDetail(BaseModel):
    id: str
    ticket_id: str
    agent_id: str | None
    conversation_json: dict | None
    ai_response: str | None
    human_response: str | None
    scores: dict | None
    knowledge_gaps: dict | None

    @field_validator("knowledge_gaps", mode="before")
    @classmethod
    def coerce_knowledge_gaps(cls, v):
        if isinstance(v, str):
            return {"gap": v}
        return v

    class Config:
        from_attributes = True


class FeedbackReport(BaseModel):
    total_evaluated: int
    avg_scores: dict  # {accuracy, completeness, friendliness, efficiency} averages
    weak_categories: list[dict]  # [{category, avg_score, count}]
