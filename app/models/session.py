"""Call and voice interaction session ORM model."""

from datetime import datetime
from typing import Optional
from sqlalchemy import DateTime, Float, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, generate_uuid


class CallSession(Base, TimestampMixin):
    """Voice or web call session tracking."""

    __tablename__ = "call_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    session_token: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    channel: Mapped[str] = mapped_column(String(20), default="WEB_VOICE", nullable=False)  # WEB_VOICE, TELEPHONY, CHAT
    applicant_language: Mapped[str] = mapped_column(String(10), default="gu", nullable=False)  # gu, hi, en
    status: Mapped[str] = mapped_column(String(20), default="ACTIVE", nullable=False)  # ACTIVE, COMPLETED, ESCALATED, FAILED
    duration_seconds: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    conversation = relationship("Conversation", back_populates="call_session", uselist=False, cascade="all, delete-orphan")
    escalations = relationship("Escalation", back_populates="call_session", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<CallSession {self.id} [{self.channel}] status={self.status}>"
