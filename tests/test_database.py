"""Database models, relationships, and CRUD operation unit tests."""

from datetime import datetime, timezone
import uuid
from sqlalchemy.orm import Session

from app.models.admin import AdminUser
from app.models.audit import AuditLog
from app.models.conversation import Conversation, Message
from app.models.document import Document, DocumentChunk
from app.models.escalation import Escalation
from app.models.session import CallSession


def test_create_and_query_document(db_session: Session):
    """Verify Document and DocumentChunk creation and relationships."""
    doc = Document(
        title="GSSSB Advertisement No. 212/2026",
        advertisement_number="212/2026",
        category="ADVERTISEMENT",
        file_path="/data/advertisements/advt_212.pdf",
        total_pages=5,
        file_hash="hash_212_test_abcdef123456",
        status="INDEXED",
        is_demo_data=True,
    )
    db_session.add(doc)
    db_session.commit()
    db_session.refresh(doc)

    assert doc.id is not None

    chunk1 = DocumentChunk(
        document_id=doc.id,
        chunk_index=0,
        page_number=1,
        section_title="Eligibility & Age Criteria",
        chunk_text="Applicant must be between 18 and 35 years old as on closing date.",
        chunk_metadata={"advertisement_number": "212/2026"},
    )
    chunk2 = DocumentChunk(
        document_id=doc.id,
        chunk_index=1,
        page_number=2,
        section_title="Educational Qualifications",
        chunk_text="Bachelor's degree from a recognized university or equivalent.",
        chunk_metadata={"advertisement_number": "212/2026"},
    )
    db_session.add_all([chunk1, chunk2])
    db_session.commit()

    queried_doc = db_session.query(Document).filter(Document.advertisement_number == "212/2026").first()
    assert queried_doc is not None
    assert len(queried_doc.chunks) == 2
    assert queried_doc.chunks[0].section_title == "Eligibility & Age Criteria"


def test_create_call_session_and_messages(db_session: Session):
    """Verify CallSession, Conversation, and Message relational integrity."""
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
        current_advertisement="212/2026",
        slot_state={"advertisement_number": "212/2026"},
    )
    db_session.add(conv)
    db_session.commit()

    user_msg = Message(
        conversation_id=conv.id,
        sender_type="USER",
        text_content="મારા માટે વયમર્યાદા શું છે?",
        detected_language="gu",
        intent="AGE_LIMIT",
    )
    assistant_msg = Message(
        conversation_id=conv.id,
        sender_type="ASSISTANT",
        text_content="જાહેરાત ક્રમાંક 212/2026 મુજબ વયમર્યાદા 18 થી 35 વર્ષ છે.",
        detected_language="gu",
        intent="AGE_LIMIT",
        confidence_score=0.98,
        response_time_ms=150.0,
    )
    db_session.add_all([user_msg, assistant_msg])
    db_session.commit()

    queried_session = db_session.query(CallSession).filter(CallSession.id == session.id).first()
    assert queried_session is not None
    assert queried_session.conversation is not None
    assert len(queried_session.conversation.messages) == 2
    assert queried_session.conversation.messages[0].sender_type == "USER"
    assert queried_session.conversation.messages[1].sender_type == "ASSISTANT"


def test_escalation_flow(db_session: Session):
    """Verify Escalation creation linked to conversation and session."""
    session = CallSession(
        session_token=str(uuid.uuid4()),
        channel="WEB_VOICE",
        applicant_language="en",
        status="ACTIVE",
        started_at=datetime.now(timezone.utc),
    )
    db_session.add(session)
    db_session.commit()

    conv = Conversation(
        session_id=session.id,
        language="en",
    )
    db_session.add(conv)
    db_session.commit()

    esc = Escalation(
        conversation_id=conv.id,
        call_id=session.id,
        reason="USER_REQUEST",
        priority="HIGH",
        user_query_summary="Applicant requesting human operator for fee payment dispute.",
    )
    db_session.add(esc)
    db_session.commit()

    queried_esc = db_session.query(Escalation).filter(Escalation.conversation_id == conv.id).first()
    assert queried_esc is not None
    assert queried_esc.status == "PENDING"
    assert queried_esc.priority == "HIGH"
    assert queried_esc.conversation.id == conv.id
