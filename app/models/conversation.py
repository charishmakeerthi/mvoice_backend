"""Conversation and Message history ORM models."""

from typing import Any, Dict, List, Optional
from sqlalchemy import Boolean, Float, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, generate_uuid


class Conversation(Base, TimestampMixin):
    """Conversation state manager tracking active slots and context across turns."""

    __tablename__ = "conversations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    session_id: Mapped[str] = mapped_column(String(36), ForeignKey("call_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    current_advertisement: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    current_intent: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    language: Mapped[str] = mapped_column(String(10), default="gu", nullable=False)
    slot_state: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    is_escalated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    resolution_status: Mapped[str] = mapped_column(String(20), default="UNRESOLVED", nullable=False)  # RESOLVED, UNRESOLVED, ESCALATED

    # Relationships
    call_session = relationship("CallSession", back_populates="conversation")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan", order_by="Message.created_at")
    escalation = relationship("Escalation", back_populates="conversation", uselist=False, cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Conversation {self.id} lang={self.language} advt={self.current_advertisement}>"


class Message(Base, TimestampMixin):
    """Individual turn in a conversation (user query or assistant response)."""

    __tablename__ = "messages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    conversation_id: Mapped[str] = mapped_column(String(36), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False, index=True)
    sender_type: Mapped[str] = mapped_column(String(20), nullable=False)  # USER, ASSISTANT, SYSTEM
    text_content: Mapped[str] = mapped_column(Text, nullable=False)
    audio_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    detected_language: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    intent: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    confidence_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    retrieved_sources: Mapped[Optional[List[Dict[str, Any]]]] = mapped_column(JSON, nullable=True)
    response_time_ms: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Relationships
    conversation = relationship("Conversation", back_populates="messages")

    def __repr__(self) -> str:
        return f"<Message {self.id} [{self.sender_type}] intent={self.intent}>"
