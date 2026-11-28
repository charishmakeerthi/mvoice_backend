"""Speech-to-Text and Text-to-Speech service tests."""

import io
from app.services.stt.whisper_stt import get_stt_service
from app.services.tts.edge_tts_service import get_tts_service


def test_tts_synthesis_gujarati():
    """Verify neural TTS synthesis for Gujarati text."""
    tts = get_tts_service()
    text = "નમસ્તે! GSSSB ભરતી સહાયકમાં તમારું સ્વાગત છે."
    res = tts.synthesize(text, language="gu")

    assert res.audio_base64 is not None
    assert len(res.audio_base64) > 0
    assert len(res.audio_bytes) > 100
    assert res.language == "gu"
    assert res.content_type == "audio/mp3"


def test_tts_synthesis_hindi():
    """Verify neural TTS synthesis for Hindi text."""
    tts = get_tts_service()
    text = "नमस्ते! भर्ती संबंधी किसी भी प्रश्न के लिए पूछें।"
    res = tts.synthesize(text, language="hi")

    assert len(res.audio_base64) > 0
    assert res.language == "hi"


def test_tts_synthesis_english():
    """Verify neural TTS synthesis for English text."""
    tts = get_tts_service()
    text = "The application deadline for Advertisement 212 is 28th February 2026."
    res = tts.synthesize(text, language="en")

    assert len(res.audio_base64) > 0
    assert res.language == "en"


def test_stt_empty_audio_handling():
    """Verify STT service handles empty or corrupt audio gracefully without throwing."""
    stt = get_stt_service()
    res = stt.transcribe(b"", language_hint="gu")
    assert res.is_empty is True
    assert res.confidence == 0.0
