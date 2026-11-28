"""Abstract base class and data models for Speech-to-Text service."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import BinaryIO, Optional, Union


@dataclass
class STTResult:
    """Standardized speech recognition output."""

    transcript: str
    detected_language: str
    confidence: float
    duration_seconds: float
    is_empty: bool = False
    provider: str = "whisper"


class BaseSpeechToText(ABC):
    """Abstract interface for STT models."""

    @abstractmethod
    def transcribe(
        self,
        audio_data: Union[bytes, BinaryIO, str],
        language_hint: Optional[str] = None,
    ) -> STTResult:
        """Transcribe audio into text."""
        pass
