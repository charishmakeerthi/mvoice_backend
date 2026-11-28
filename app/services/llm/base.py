"""Base interface and data models for Grounded LLM service."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from app.schemas.chat import RetrievedSource


@dataclass
class GroundedResponse:
    """Standardized response from the grounded LLM generator."""

    response_text: str
    target_language: str
    sources: List[RetrievedSource] = field(default_factory=list)
    is_grounded: bool = True
    confidence_score: float = 0.95
    requires_escalation: bool = False
    escalation_reason: Optional[str] = None
    follow_up_required: bool = False
    follow_up_question: Optional[str] = None
    provider_used: str = "internal_grounded_engine"


class BaseLLMService(ABC):
    """Abstract interface for LLM response generation."""

    @abstractmethod
    def generate_grounded_response(
        self,
        query: str,
        sources: List[RetrievedSource],
        language: str = "gu",
        conversation_history: Optional[List[Dict[str, str]]] = None,
        slots: Optional[Dict[str, Any]] = None,
    ) -> GroundedResponse:
        """Generate a factual response strictly bounded by retrieved evidence."""
        pass
