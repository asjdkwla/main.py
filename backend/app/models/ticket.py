from datetime import datetime
from sqlalchemy import String, Enum, ForeignKey, Text, Float, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base, TimestampMixin, gen_uuid


class ServiceTicket(Base, TimestampMixin):
    __tablename__ = "service_tickets"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    conversation_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("conversations.id"))
    customer_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("customers.id"))
    assigned_agent_id: Mapped[str | None] = mapped_column(String(20), ForeignKey("employees.id"))

    # classification
    category: Mapped[str | None] = mapped_column(String(20))  # refund/logistics/account/complaint/product/invoice/other
    complexity: Mapped[str | None] = mapped_column(String(10))  # tier1/tier2/tier3
    intent: Mapped[str | None] = mapped_column(String(50))
    sentiment: Mapped[str | None] = mapped_column(String(20))  # positive/neutral/negative/strong_negative
    classifier_confidence: Mapped[float | None] = mapped_column(Float)

    # status
    status: Mapped[str] = mapped_column(
        Enum("pending_ai", "pending_human", "in_progress", "resolved", "closed"),
        default="pending_ai"
    )
    priority: Mapped[str] = mapped_column(Enum("low", "medium", "high", "urgent"), default="medium")
    resolution_type: Mapped[str | None] = mapped_column(Enum("ai", "human"))

    # content
    subject: Mapped[str | None] = mapped_column(String(255))
    summary: Mapped[str | None] = mapped_column(Text)
    resolution: Mapped[str | None] = mapped_column(Text)
    handoff_reason: Mapped[str | None] = mapped_column(String(50))  # complaint/low_confidence/knowledge_gap/iteration_limit/user_request/agent_handoff/strong_negative

    closed_at: Mapped[datetime | None] = mapped_column(DateTime)
