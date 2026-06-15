from sqlalchemy import String, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base, TimestampMixin, gen_uuid


class Conversation(Base, TimestampMixin):
    __tablename__ = "conversations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    customer_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("customers.id"))
    session_id: Mapped[str] = mapped_column(String(64), index=True)
    status: Mapped[str] = mapped_column(Enum("active", "ended", "handoff"), default="active")
    channel: Mapped[str] = mapped_column(Enum("web", "api", "wechat"), default="web")
