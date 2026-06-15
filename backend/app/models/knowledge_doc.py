from sqlalchemy import String, Integer, Text, JSON, Float, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base, TimestampMixin, gen_uuid


class KnowledgeDoc(Base, TimestampMixin):
    __tablename__ = "knowledge_docs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    title: Mapped[str | None] = mapped_column(String(255))
    source_file: Mapped[str | None] = mapped_column(String(500))
    chunk_index: Mapped[int | None] = mapped_column(Integer)
    content_hash: Mapped[str | None] = mapped_column(String(64), unique=True)
    chroma_id: Mapped[str | None] = mapped_column(String(255))


class HumanFeedback(Base, TimestampMixin):
    __tablename__ = "human_feedback"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    ticket_id: Mapped[str] = mapped_column(String(36), ForeignKey("service_tickets.id"))
    agent_id: Mapped[str | None] = mapped_column(String(20), ForeignKey("employees.id"))
    conversation_json: Mapped[dict | None] = mapped_column(JSON)
    ai_response: Mapped[str | None] = mapped_column(Text)
    human_response: Mapped[str | None] = mapped_column(Text)
    scores: Mapped[dict | None] = mapped_column(JSON)  # {accuracy, completeness, friendliness, efficiency}
    knowledge_gaps: Mapped[dict | None] = mapped_column(JSON)
    improvement_actions: Mapped[dict | None] = mapped_column(JSON)


class KnowledgeGap(Base, TimestampMixin):
    __tablename__ = "knowledge_gaps"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    query: Mapped[str | None] = mapped_column(Text)
    category: Mapped[str | None] = mapped_column(String(20))
    frequency: Mapped[int] = mapped_column(Integer, default=1)
    max_similarity: Mapped[float | None] = mapped_column(Float)
    suggested_content: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Enum("open", "resolved"), default="open")
