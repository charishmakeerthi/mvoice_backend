"""Voice processing API endpoints (STT, TTS, and full audio conversational pipeline)."""

import time
from typing import Optional
from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.exceptions import ValidationException
from app.core.logging import get_logger
from app.schemas.common import ApiResponse
from app.schemas.voice import SynthesisRequest, SynthesisResponse, TranscriptionResponse
from app.services.conversation.state_manager import get_conversation_manager
from app.services.stt.whisper_stt import get_stt_service
from app.services.tts.edge_tts_service import get_tts_service

router = APIRouter(prefix="/voice", tags=["Voice Engine"])
logger = get_logger("gsssb.voice_api")


@router.post("/transcribe", response_model=ApiResponse[TranscriptionResponse])
async def transcribe_audio(
    file: UploadFile = File(...),
    language: Optional[str] = Form(None),
) -> ApiResponse[TranscriptionResponse]:
    """Transcribe applicant speech audio file using Whisper."""
    content = await file.read()
    if not content or len(content) < 50:
        raise ValidationException("Audio file is empty or too short.")

    stt = get_stt_service()
    result = stt.transcribe(content, language_hint=language)

    return ApiResponse(
        success=True,
        message="Audio transcribed successfully.",
        data=TranscriptionResponse(
            transcript=result.transcript,
            detected_language=result.detected_language,
            confidence=result.confidence,
            duration_seconds=result.duration_seconds,
        ),
    )


@router.post("/synthesize", response_model=ApiResponse[SynthesisResponse])
def synthesize_speech(payload: SynthesisRequest) -> ApiResponse[SynthesisResponse]:
    """Synthesize response text into natural neural speech audio."""
    tts = get_tts_service()
    result = tts.synthesize(
        text=payload.text,
        language=payload.language,
        voice_id=payload.voice_id,
        speed=payload.speed,
    )

    return ApiResponse(
        success=True,
        message="Speech synthesized successfully.",
        data=SynthesisResponse(
            audio_base64=result.audio_base64,
            content_type=result.content_type,
            duration_seconds=result.duration_seconds,
            language=result.language,
            voice_used=result.voice_used,
        ),
    )


@router.post("/process")
async def process_voice_turn(
    file: UploadFile = File(...),
    session_id: str = Form(...),
    preferred_language: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    """
    End-to-End Voice Pipeline:
    Audio Input -> STT -> Language -> Intent -> Context -> RAG -> LLM -> TTS -> Audio Response.
    """
    start_time = time.time()
    audio_content = await file.read()
    if not audio_content or len(audio_content) < 50:
        raise ValidationException("Audio recording was empty. Please try speaking again.")

    # 1. Speech to Text
    stt = get_stt_service()
    stt_res = stt.transcribe(audio_content, language_hint=preferred_language)
    transcript = stt_res.transcript.strip()
    target_lang = preferred_language or stt_res.detected_language or "gu"
    if target_lang not in ["gu", "hi", "en"]:
        target_lang = "gu"

    if not transcript or stt_res.is_empty or len(transcript) < 2:
        logger.info("STT returned empty or inaudible audio; returning clarification prompt.")
        clarification_text = (
            "માફ કરશો, તમારો અવાજ સ્પષ્ટ સંભળાયો નથી. કૃપા કરીને માઇક્રોફોન નજીક રાખી ફરીથી બોલો અથવા નીચે પ્રશ્ન ટાઈપ કરો."
            if target_lang == "gu"
            else "क्षमा करें, आपकी आवाज़ स्पष्ट नहीं सुनाई दी। कृपया माइक्रोफ़ोन के पास आकर पुनः बोलें या नीचे लिखें।"
            if target_lang == "hi"
            else "Sorry, I could not hear your speech clearly. Please speak closer to the microphone or type your query below."
        )
        tts = get_tts_service()
        tts_res = tts.synthesize(text=clarification_text, language=target_lang)
        total_time_ms = round((time.time() - start_time) * 1000, 2)
        return ApiResponse(
            success=True,
            message="Speech audio was unclear.",
            data={
                "transcript": "(Inaudible / Empty Audio)",
                "detected_language": target_lang,
                "intent": "INCOMPLETE_AUDIO",
                "response_text": clarification_text,
                "audio_base64": tts_res.audio_base64,
                "audio_duration_seconds": tts_res.duration_seconds,
                "sources": [],
                "slots": {},
                "is_escalated": False,
                "escalation_reason": None,
                "follow_up_required": False,
                "follow_up_question": None,
                "confidence_score": 0.0,
                "total_latency_ms": total_time_ms,
            },
        )

    logger.info(f"STT Transcript: '{transcript}' (Lang: {stt_res.detected_language})")

    # 2. Process turn in Conversation State Manager (Intent + RAG + LLM)
    manager = get_conversation_manager()
    chat_response = manager.process_turn(
        session_id=session_id,
        user_query=transcript,
        db=db,
        explicit_language=preferred_language or stt_res.detected_language,
    )

    # 3. Text to Speech Synthesis
    tts = get_tts_service()
    tts_res = tts.synthesize(
        text=chat_response.response_text,
        language=chat_response.detected_language,
    )

    total_time_ms = round((time.time() - start_time) * 1000, 2)

    return ApiResponse(
        success=True,
        message="Voice pipeline completed successfully.",
        data={
            "transcript": transcript,
            "detected_language": chat_response.detected_language,
            "intent": chat_response.intent,
            "response_text": chat_response.response_text,
            "audio_base64": tts_res.audio_base64,
            "audio_duration_seconds": tts_res.duration_seconds,
            "sources": [s.model_dump() for s in chat_response.sources],
            "slots": chat_response.slots,
            "is_escalated": chat_response.is_escalated,
            "escalation_reason": chat_response.escalation_reason,
            "follow_up_required": chat_response.follow_up_required,
            "follow_up_question": chat_response.follow_up_question,
            "confidence_score": chat_response.confidence_score,
            "total_latency_ms": total_time_ms,
        },
    )
