"""Abstract base class and data models for Text-to-Speech service."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class TTSResult:
    """Standardized speech synthesis result."""

    audio_base64: str
    audio_bytes: bytes
    content_type: str = "audio/mp3"
    duration_seconds: float = 0.0
    language: str = "gu"
    voice_used: str = "default"
    provider: str = "edge_tts"


class BaseTextToSpeech(ABC):
    """Abstract interface for TTS models."""

    @abstractmethod
    def synthesize(
        self,
        text: str,
        language: str = "gu",
        voice_id: Optional[str] = None,
        speed: float = 1.0,
    ) -> TTSResult:
        """Synthesize text into speech audio."""
        pass
