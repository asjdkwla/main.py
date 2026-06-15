from sqlalchemy import String, Enum
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base, TimestampMixin


class Employee(Base, TimestampMixin):
    __tablename__ = "employees"

    id: Mapped[str] = mapped_column(String(20), primary_key=True)  # 工号
    password_hash: Mapped[str] = mapped_column(String(255))
    name: Mapped[str] = mapped_column(String(100))
    role: Mapped[str] = mapped_column(Enum("admin", "agent"), default="agent")
    status: Mapped[str] = mapped_column(Enum("online", "offline", "busy"), default="offline")
    current_load: Mapped[int] = mapped_column(default=0)
    max_load: Mapped[int] = mapped_column(default=5)
