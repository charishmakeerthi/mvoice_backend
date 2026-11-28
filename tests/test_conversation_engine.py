"""Conversation Engine, Intent, Slot Tracking & Multi-turn context tests."""

from sqlalchemy.orm import Session
from app.models.session import CallSession
from app.models.conversation import Conversation
from app.services.conversation.state_manager import get_conversation_manager
from datetime import datetime, timezone
import uuid


def test_multiturn_context_retention(db_session: Session):
    """Test that advertisement number context persists across consecutive turns."""
    manager = get_conversation_manager()

    # Initialize Session & Conversation
    session = CallSession(
        session_token=str(uuid.uuid4()),
        channel="WEB_VOICE",
        applicant_language="gu",
        status="ACTIVE",
        started_at=datetime.now(timezone.utc),
    )
    db_session.add(session)
    db_session.commit()

    conv = Conversation(
        session_id=session.id,
        language="gu",
        slot_state={},
    )
    db_session.add(conv)
    db_session.commit()

    # Turn 1: User mentions Advertisement 212
    resp1 = manager.process_turn(session.id, "જાહેરાત ક્રમાંક 212 જુનિયર ક્લાર્ક વિશે જણાવો", db_session)
    assert resp1.slots.get("advertisement_number") == "212/2025-26"
    assert "212" in resp1.response_text or "જુનિયર ક્લાર્ક" in resp1.response_text or "2,600" in resp1.response_text

    # Turn 2: User asks follow-up referring to "આ" (this) without repeating 212
    resp2 = manager.process_turn(session.id, "આ માટે ઉંમરની મર્યાદા કેટલી છે?", db_session)
    assert resp2.slots.get("advertisement_number") == "212/2025-26"
    assert "20" in resp2.response_text or "35" in resp2.response_text


def test_dynamic_language_switching(db_session: Session):
    """Test switching languages mid-conversation."""
    manager = get_conversation_manager()

    session = CallSession(
        session_token=str(uuid.uuid4()),
        channel="WEB_VOICE",
        applicant_language="en",
        status="ACTIVE",
        started_at=datetime.now(timezone.utc),
    )
    db_session.add(session)
    db_session.commit()

    conv = Conversation(session_id=session.id, language="en", slot_state={})
    db_session.add(conv)
    db_session.commit()

    # Turn 1: English
    resp1 = manager.process_turn(session.id, "What is the exam syllabus for CCE?", db_session)
    assert resp1.detected_language == "en"

    # Turn 2: Switch to Hindi
    resp2 = manager.process_turn(session.id, "क्या आप यह हिंदी में समझा सकते हैं?", db_session)
    assert resp2.detected_language == "hi"

    # Turn 3: Next query remains in Hindi
    resp3 = manager.process_turn(session.id, "परीक्षा में कितने अंक होंगे?", db_session)
    assert resp3.detected_language == "hi"


def test_human_escalation_intent(db_session: Session):
    """Test user requesting human operator triggers escalation."""
    manager = get_conversation_manager()

    session = CallSession(
        session_token=str(uuid.uuid4()),
        channel="WEB_VOICE",
        applicant_language="gu",
        status="ACTIVE",
        started_at=datetime.now(timezone.utc),
    )
    db_session.add(session)
    db_session.commit()

    conv = Conversation(session_id=session.id, language="gu", slot_state={})
    db_session.add(conv)
    db_session.commit()

    resp = manager.process_turn(session.id, "મારે હેલ્પડેસ્ક માનવ અધિકારી સાથે વાત કરવી છે", db_session)
    assert resp.is_escalated is True
    assert resp.intent == "HUMAN_ESCALATION"
    assert "Human Agent" in resp.response_text or "માનવ પ્રતિનિધિ" in resp.response_text
