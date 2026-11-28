"""Human agent escalation ticket routing and lifecycle management."""

from datetime import datetime, timezone
from typing import Optional
from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.models.conversation import Conversation
from app.models.escalation import Escalation
from app.models.session import CallSession

logger = get_logger("gsssb.escalation_service")


class EscalationService:
    """Manages escalation queue, prioritization, and operator assignments."""

    PRIORITY_MAP = {
        "USER_REQUEST": "HIGH",
        "NO_GROUNDING_EVIDENCE": "MEDIUM",
        "PAYMENT_DISPUTE": "URGENT",
        "LOW_CONFIDENCE": "MEDIUM",
        "SYSTEM_ERROR": "HIGH",
    }

    def trigger_escalation(
        self,
        conversation_id: str,
        call_id: str,
        reason: str,
        user_query_summary: Optional[str],
        db: Session,
    ) -> Escalation:
        """Create or update escalation ticket for a conversation."""
        existing = db.query(Escalation).filter(Escalation.conversation_id == conversation_id).first()
        if existing:
            existing.user_query_summary = user_query_summary or existing.user_query_summary
            db.commit()
            return existing

        priority = self.PRIORITY_MAP.get(reason, "MEDIUM")

        esc = Escalation(
            conversation_id=conversation_id,
            call_id=call_id,
            reason=reason,
            status="PENDING",
            priority=priority,
            user_query_summary=user_query_summary,
        )
        db.add(esc)

        # Update Conversation & CallSession
        conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
        if conv:
            conv.is_escalated = True
            conv.resolution_status = "ESCALATED"

        call = db.query(CallSession).filter(CallSession.id == call_id).first()
        if call:
            call.status = "ESCALATED"

        db.commit()
        db.refresh(esc)
        logger.info(f"Escalation ticket created: {esc.id} [Priority: {priority}, Reason: {reason}]")
        return esc

    def resolve_escalation(
        self,
        escalation_id: str,
        assigned_agent: str,
        agent_notes: str,
        db: Session,
    ) -> Optional[Escalation]:
        """Mark an escalation ticket as resolved by an operator."""
        esc = db.query(Escalation).filter(Escalation.id == escalation_id).first()
        if not esc:
            return None

        esc.status = "RESOLVED"
        esc.assigned_agent = assigned_agent
        esc.agent_notes = agent_notes
        esc.resolved_at = datetime.now(timezone.utc)

        if esc.conversation:
            esc.conversation.resolution_status = "RESOLVED"

        db.commit()
        db.refresh(esc)
        logger.info(f"Escalation {escalation_id} resolved by {assigned_agent}")
        return esc


_escalation_singleton = EscalationService()


def get_escalation_service() -> EscalationService:
    return _escalation_singleton
