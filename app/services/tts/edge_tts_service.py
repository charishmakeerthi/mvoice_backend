"""Multilingual Text-to-Speech service using Microsoft Edge-TTS with gTTS fallback."""

import asyncio
import base64
import io
import os
import tempfile
from typing import Optional
from app.core.logging import get_logger
from app.services.tts.base import BaseTextToSpeech, TTSResult

logger = get_logger("gsssb.tts")

DEFAULT_VOICES = {
    "gu": "gu-IN-DhwaniNeural",
    "hi": "hi-IN-SwaraNeural",
    "en": "en-IN-NeerjaNeural",
}


class EdgeTTSService(BaseTextToSpeech):
    """High-fidelity Neural Text-to-Speech synthesis for Gujarati, Hindi, and English."""

    _instance: Optional["EdgeTTSService"] = None

    def _synthesize_edge_sync(self, text: str, voice: str, rate_str: str) -> bytes:
        """Run edge_tts async communicate safely in isolated worker thread context."""
        import edge_tts
        import concurrent.futures

        async def _run():
            communicate = edge_tts.Communicate(text, voice, rate=rate_str)
            audio_buffer = io.BytesIO()
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_buffer.write(chunk["data"])
            return audio_buffer.getvalue()

        def _worker():
            return asyncio.run(_run())

        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(_worker)
            return future.result(timeout=6.0)

    def _synthesize_gtts(self, text: str, language: str) -> bytes:
        """Fallback to Google TTS."""
        from gtts import gTTS

        lang_code = language if language in ["gu", "hi", "en"] else "gu"
        tts = gTTS(text=text, lang=lang_code, slow=False)
        audio_buffer = io.BytesIO()
        tts.write_to_fp(audio_buffer)
        return audio_buffer.getvalue()

    def synthesize(
        self,
        text: str,
        language: str = "gu",
        voice_id: Optional[str] = None,
        speed: float = 1.0,
    ) -> TTSResult:
        """Synthesize text into MP3 audio."""
        if not text or not text.strip():
            return TTSResult(
                audio_base64="",
                audio_bytes=b"",
                content_type="audio/mp3",
                duration_seconds=0.0,
                language=language,
                voice_used="none",
                provider="empty",
            )

        clean_text = text.strip()
        lang_key = language if language in DEFAULT_VOICES else "gu"
        voice = voice_id or DEFAULT_VOICES[lang_key]

        # Rate format for edge-tts (e.g. +0%, +10%, -10%)
        rate_percent = int((speed - 1.0) * 100)
        rate_str = f"+{rate_percent}%" if rate_percent >= 0 else f"{rate_percent}%"

        try:
            logger.info(f"Synthesizing TTS with Edge-TTS voice '{voice}' ({len(clean_text)} chars)...")
            audio_bytes = self._synthesize_edge_sync(clean_text, voice, rate_str)
            if len(audio_bytes) > 0:
                b64_str = base64.b64encode(audio_bytes).decode("utf-8")
                duration = round(len(clean_text) * 0.06, 2)
                return TTSResult(
                    audio_base64=b64_str,
                    audio_bytes=audio_bytes,
                    content_type="audio/mp3",
                    duration_seconds=duration,
                    language=lang_key,
                    voice_used=voice,
                    provider="edge_tts",
                )
        except Exception as e:
            logger.warning(f"Edge-TTS synthesis error: {e}. Falling back to gTTS...")

        # Fallback to gTTS
        try:
            audio_bytes = self._synthesize_gtts(clean_text, lang_key)
            b64_str = base64.b64encode(audio_bytes).decode("utf-8")
            duration = round(len(clean_text) * 0.06, 2)
            return TTSResult(
                audio_base64=b64_str,
                audio_bytes=audio_bytes,
                content_type="audio/mp3",
                duration_seconds=duration,
                language=lang_key,
                voice_used=f"gtts-{lang_key}",
                provider="gtts_fallback",
            )
        except Exception as e:
            logger.error(f"TTS synthesis completely failed: {e}", exc_info=True)
            return TTSResult(
                audio_base64="",
                audio_bytes=b"",
                content_type="audio/mp3",
                duration_seconds=0.0,
                language=lang_key,
                voice_used="failed",
                provider="error",
            )


_tts_singleton: Optional[EdgeTTSService] = None


def get_tts_service() -> EdgeTTSService:
    global _tts_singleton
    if _tts_singleton is None:
        _tts_singleton = EdgeTTSService()
    return _tts_singleton
