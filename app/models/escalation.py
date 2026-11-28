"""Human agent escalation queue ORM model."""

from datetime import datetime
from typing import Optional
from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, generate_uuid


class Escalation(Base, TimestampMixin):
    """Escalation case record for human call-center operator review."""

    __tablename__ = "escalations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    conversation_id: Mapped[str] = mapped_column(String(36), ForeignKey("conversations.id", ondelete="CASCADE"), unique=True, nullable=False)
    call_id: Mapped[str] = mapped_column(String(36), ForeignKey("call_sessions.id", ondelete="CASCADE"), nullable=False)
    reason: Mapped[str] = mapped_column(String(100), nullable=False)  # USER_REQUEST, LOW_CONFIDENCE, OUT_OF_SCOPE, SYSTEM_ERROR
    status: Mapped[str] = mapped_column(String(30), default="PENDING", index=True, nullable=False)  # PENDING, IN_REVIEW, RESOLVED, REJECTED
    priority: Mapped[str] = mapped_column(String(20), default="MEDIUM", nullable=False)  # LOW, MEDIUM, HIGH, URGENT
    user_query_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    assigned_agent: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    agent_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    conversation = relationship("Conversation", back_populates="escalation")
    call_session = relationship("CallSession", back_populates="escalations")

    def __repr__(self) -> str:
        return f"<Escalation {self.id} status={self.status} priority={self.priority}>"
