"""Applicant conversation and chat session API endpoints."""

from datetime import datetime, timezone
import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.exceptions import NotFoundException
from app.models.conversation import Conversation, Message
from app.models.session import CallSession
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    ConversationResponse,
    MessageResponse,
    SessionStartRequest,
    SessionStartResponse,
)
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/chat", tags=["Applicant Chat & Conversation"])

GREETINGS = {
    "gu": "નમસ્તે! હું GSSSB (ગુજરાત ગૌણ સેવા પસંદગી મંડળ) ભરતી સહાયક છું. હું તમને ભરતી જાહેરાતો, લાયકાત, વયમર્યાદા, સિલેબસ કે પરીક્ષા બાબતે કેવી રીતે મદદ કરી શકું?",
    "hi": "नमस्ते! मैं GSSSB (गुजरात अधीनस्थ सेवा चयन बोर्ड) भर्ती सहायक हूँ। मैं भर्ती विज्ञापन, पात्रता, आयु सीमा, पाठ्यक्रम या परीक्षा संबंधी आपकी क्या सहायता कर सकता हूँ?",
    "en": "Hello! I am the GSSSB Recruitment Voice Assistant. How may I assist you regarding recruitment advertisements, eligibility, age limits, syllabus, or examinations?",
}


@router.post("/session", response_model=ApiResponse[SessionStartResponse], status_code=status.HTTP_201_CREATED)
def start_session(payload: SessionStartRequest, db: Session = Depends(get_db)) -> ApiResponse[SessionStartResponse]:
    """Start a new applicant call or chat session."""
    lang = payload.preferred_language if payload.preferred_language in ["gu", "hi", "en"] else "gu"
    session_token = str(uuid.uuid4())

    call_session = CallSession(
        session_token=session_token,
        channel=payload.channel,
        applicant_language=lang,
        status="ACTIVE",
        duration_seconds=0.0,
        started_at=datetime.now(timezone.utc),
    )
    db.add(call_session)
    db.commit()
    db.refresh(call_session)

    conversation = Conversation(
        session_id=call_session.id,
        language=lang,
        slot_state={},
        is_escalated=False,
        resolution_status="UNRESOLVED",
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    # Initial greeting message
    greeting_text = GREETINGS.get(lang, GREETINGS["gu"])
    initial_msg = Message(
        conversation_id=conversation.id,
        sender_type="ASSISTANT",
        text_content=greeting_text,
        detected_language=lang,
        intent="GREETING",
        confidence_score=1.0,
        response_time_ms=0.0,
    )
    db.add(initial_msg)
    db.commit()

    return ApiResponse(
        success=True,
        message="Session initialized successfully.",
        data=SessionStartResponse(
            session_id=call_session.id,
            session_token=session_token,
            conversation_id=conversation.id,
            preferred_language=lang,
            greeting_message=greeting_text,
        ),
    )


@router.get("/session/{session_id}", response_model=ApiResponse[ConversationResponse])
def get_session_history(session_id: str, db: Session = Depends(get_db)) -> ApiResponse[ConversationResponse]:
    """Retrieve complete conversation history for a session."""
    call_session = db.query(CallSession).filter(CallSession.id == session_id).first()
    if not call_session or not call_session.conversation:
        raise NotFoundException("Call session or conversation not found.")

    conversation = call_session.conversation
    return ApiResponse(
        success=True,
        message="Conversation history retrieved.",
        data=ConversationResponse.model_validate(conversation),
    )


@router.post("/message", response_model=ApiResponse[ChatResponse])
def send_chat_message(payload: ChatRequest, db: Session = Depends(get_db)) -> ApiResponse[ChatResponse]:
    """Process an applicant text message through Conversation Engine, Intent, RAG & LLM."""
    from app.services.conversation.state_manager import get_conversation_manager

    manager = get_conversation_manager()
    chat_response = manager.process_turn(
        session_id=payload.session_id,
        user_query=payload.query_text,
        db=db,
        explicit_language=payload.language,
    )

    return ApiResponse(
        success=True,
        message="Message processed successfully.",
        data=chat_response,
    )
