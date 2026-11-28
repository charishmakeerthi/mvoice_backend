"""Voice transcription and speech synthesis Pydantic schemas."""

from typing import Optional
from pydantic import BaseModel, Field


class TranscriptionResponse(BaseModel):
    """Result of speech-to-text recognition."""

    transcript: str
    detected_language: str  # gu, hi, en
    confidence: float
    duration_seconds: float


class SynthesisRequest(BaseModel):
    """Text-to-speech synthesis request payload."""

    text: str = Field(..., min_length=1, max_length=2000)
    language: str = Field(default="gu", description="gu, hi, en")
    voice_id: Optional[str] = None
    speed: float = Field(default=1.0, ge=0.5, le=2.0)


class SynthesisResponse(BaseModel):
    """Result of text-to-speech synthesis."""

    audio_base64: str
    content_type: str = "audio/mp3"
    duration_seconds: float
    language: str
    voice_used: str
