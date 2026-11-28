"""Pydantic schemas package."""

from app.schemas.common import ApiResponse, PaginatedData, PaginatedResponse, ErrorDetail
from app.schemas.auth import LoginRequest, Token, TokenPayload, AdminUserCreate, AdminUserResponse
from app.schemas.chat import (
    RetrievedSource,
    SlotState,
    SessionStartRequest,
    SessionStartResponse,
    ChatRequest,
    ChatResponse,
    MessageResponse,
    ConversationResponse,
)
from app.schemas.voice import TranscriptionResponse, SynthesisRequest, SynthesisResponse
from app.schemas.document import DocumentResponse, DocumentChunkResponse, DocumentDetailResponse, DocumentIndexStatus
from app.schemas.escalation import EscalationCreate, EscalationUpdate, EscalationResponse
from app.schemas.analytics import OverviewMetrics, LanguageDistribution, IntentCount, CallVolumeTrend, AnalyticsSummary

__all__ = [
    "ApiResponse",
    "PaginatedData",
    "PaginatedResponse",
    "ErrorDetail",
    "LoginRequest",
    "Token",
    "TokenPayload",
    "AdminUserCreate",
    "AdminUserResponse",
    "RetrievedSource",
    "SlotState",
    "SessionStartRequest",
    "SessionStartResponse",
    "ChatRequest",
    "ChatResponse",
    "MessageResponse",
    "ConversationResponse",
    "TranscriptionResponse",
    "SynthesisRequest",
    "SynthesisResponse",
    "DocumentResponse",
    "DocumentChunkResponse",
    "DocumentDetailResponse",
    "DocumentIndexStatus",
    "EscalationCreate",
    "EscalationUpdate",
    "EscalationResponse",
    "OverviewMetrics",
    "LanguageDistribution",
    "IntentCount",
    "CallVolumeTrend",
    "AnalyticsSummary",
]
