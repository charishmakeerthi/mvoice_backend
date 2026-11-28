"""Conversation and Chat request/response Pydantic schemas."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class RetrievedSource(BaseModel):
    """Source reference from RAG vector search."""

    document_id: str
    document_name: str
    advertisement_number: Optional[str] = None
    page_number: int
    section: Optional[str] = None
    chunk_text: str
    relevance_score: float = Field(default=0.0)
    is_demo_data: bool = False


class SlotState(BaseModel):
    """Extracted entity slots for recruitment context."""

    advertisement_number: Optional[str] = None
    post_name: Optional[str] = None
    qualification: Optional[str] = None
    age: Optional[int] = None
    category: Optional[str] = None  # GENERAL, SEBC, SC, ST, EWS
    gender: Optional[str] = None


class SessionStartRequest(BaseModel):
    """Request payload to initiate a new voice or text session."""

    channel: str = Field(default="WEB_VOICE", description="WEB_VOICE, TELEPHONY, CHAT")
    preferred_language: str = Field(default="gu", description="gu, hi, en")


class SessionStartResponse(BaseModel):
    """Response returned upon starting a session."""

    session_id: str
    session_token: str
    conversation_id: str
    preferred_language: str
    greeting_message: str


class ChatRequest(BaseModel):
    """Applicant query request payload."""

    session_id: str
    query_text: str = Field(..., min_length=1)
    language: Optional[str] = Field(default=None, description="Auto-detected if null")
    audio_base64: Optional[str] = Field(default=None, description="Optional raw audio base64")


class ChatResponse(BaseModel):
    """Assistant grounded response payload."""

    conversation_id: str
    session_id: str
    query_text: str
    detected_language: str
    intent: str
    response_text: str
    audio_url: Optional[str] = None
    confidence_score: float
    sources: List[RetrievedSource] = []
    slots: Dict[str, Any] = {}
    is_escalated: bool = False
    escalation_reason: Optional[str] = None
    follow_up_required: bool = False
    follow_up_question: Optional[str] = None
    response_time_ms: float


class MessageResponse(BaseModel):
    """Turn response representation in conversation logs."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    sender_type: str
    text_content: str
    audio_url: Optional[str] = None
    detected_language: Optional[str] = None
    intent: Optional[str] = None
    confidence_score: Optional[float] = None
    retrieved_sources: Optional[List[Dict[str, Any]]] = None
    response_time_ms: Optional[float] = None
    created_at: datetime


class ConversationResponse(BaseModel):
    """Full conversation history representation."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    session_id: str
    language: str
    current_advertisement: Optional[str] = None
    current_intent: Optional[str] = None
    slot_state: Dict[str, Any] = {}
    is_escalated: bool = False
    resolution_status: str
    created_at: datetime
    messages: List[MessageResponse] = []
