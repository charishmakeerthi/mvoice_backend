"""Telephony and IVR Gateway abstraction layer."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from app.core.logging import get_logger

logger = get_logger("gsssb.voice_gateway")


class BaseVoiceGateway(ABC):
    """Abstract Voice Gateway enabling easy pluggability for telephony / IVR providers."""

    @abstractmethod
    def receive_audio(self, payload: Any) -> bytes:
        """Extract PCM/WAV/MP3 audio payload from incoming channel."""
        pass

    @abstractmethod
    def send_audio(self, audio_bytes: bytes, destination: str) -> Dict[str, Any]:
        """Transmit synthesized audio stream to caller channel."""
        pass


class WebVoiceGateway(BaseVoiceGateway):
    """Web Browser / Web Audio API Gateway."""

    def receive_audio(self, payload: bytes) -> bytes:
        return payload

    def send_audio(self, audio_bytes: bytes, destination: str = "web_client") -> Dict[str, Any]:
        return {"status": "DELIVERED", "channel": "WEB_VOICE", "bytes_sent": len(audio_bytes)}


class TelephonyIVRGateway(BaseVoiceGateway):
    """Telephony / IVR Gateway adapter (Twilio, Exotel, Asterisk SIP)."""

    def receive_audio(self, payload: Dict[str, Any]) -> bytes:
        logger.info(f"Telephony audio stream received from CallSid: {payload.get('CallSid')}")
        # In telephony deployment, decode mulaw/base64 audio payload from WebSocket/Webhook
        return payload.get("raw_audio_bytes", b"")

    def send_audio(self, audio_bytes: bytes, destination: str) -> Dict[str, Any]:
        logger.info(f"Streaming {len(audio_bytes)} audio bytes to Telephony CallSid: {destination}")
        return {
            "status": "QUEUED_FOR_IVR",
            "channel": "TELEPHONY",
            "destination_call_sid": destination,
            "bytes_streamed": len(audio_bytes),
        }
