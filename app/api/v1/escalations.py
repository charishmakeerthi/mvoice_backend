"""Human operator escalation queue API endpoints."""

from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_admin, get_db
from app.core.exceptions import NotFoundException, ResourceConflictException
from app.models.admin import AdminUser
from app.models.audit import AuditLog
from app.models.conversation import Conversation
from app.models.escalation import Escalation
from app.models.session import CallSession
from app.schemas.common import ApiResponse, PaginatedData, PaginatedResponse
from app.schemas.escalation import EscalationCreate, EscalationResponse, EscalationUpdate

router = APIRouter(prefix="/escalations", tags=["Human Escalation Queue"])


@router.post("", response_model=ApiResponse[EscalationResponse], status_code=status.HTTP_201_CREATED)
def create_escalation(
    payload: EscalationCreate,
    db: Session = Depends(get_db),
) -> ApiResponse[EscalationResponse]:
    """Create an escalation ticket for human agent intervention."""
    # Flexible lookup by Conversation ID or Session ID
    conv = db.query(Conversation).filter(
        (Conversation.id == payload.conversation_id) |
        (Conversation.session_id == payload.conversation_id) |
        (Conversation.session_id == payload.call_id)
    ).first()
    if not conv:
        raise NotFoundException("Conversation not found.")

    call = db.query(CallSession).filter(
        (CallSession.id == payload.call_id) |
        (CallSession.id == conv.session_id)
    ).first()
    if not call:
        raise NotFoundException("Call session not found.")

    existing = db.query(Escalation).filter(Escalation.conversation_id == conv.id).first()
    if existing:
        return ApiResponse(
            success=True,
            message="Escalation case already active for this conversation.",
            data=EscalationResponse.model_validate(existing),
        )

    escalation = Escalation(
        conversation_id=conv.id,
        call_id=call.id,
        reason=payload.reason,
        status="PENDING",
        priority=payload.priority,
        user_query_summary=payload.user_query_summary,
    )
    db.add(escalation)

    # Mark conversation as escalated
    conv.is_escalated = True
    conv.resolution_status = "ESCALATED"
    call.status = "ESCALATED"

    db.commit()
    db.refresh(escalation)

    return ApiResponse(
        success=True,
        message="Escalation ticket created successfully.",
        data=EscalationResponse.model_validate(escalation),
    )


@router.get("", response_model=PaginatedResponse[EscalationResponse])
def list_escalations(
    status: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(15, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_active_admin),
) -> PaginatedResponse[EscalationResponse]:
    """List escalation cases in queue with status/priority filters."""
    query = db.query(Escalation)
    if status:
        query = query.filter(Escalation.status == status.upper())
    if priority:
        query = query.filter(Escalation.priority == priority.upper())

    total = query.count()
    items = query.order_by(Escalation.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    total_pages = (total + page_size - 1) // page_size if total > 0 else 1

    return PaginatedResponse(
        success=True,
        message="Escalations retrieved.",
        data=PaginatedData(
            items=[EscalationResponse.model_validate(e) for e in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        ),
    )


@router.patch("/{escalation_id}", response_model=ApiResponse[EscalationResponse])
def update_escalation(
    escalation_id: str,
    payload: EscalationUpdate,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_active_admin),
) -> ApiResponse[EscalationResponse]:
    """Update escalation status, assign agent, or record resolution notes."""
    esc = db.query(Escalation).filter(Escalation.id == escalation_id).first()
    if not esc:
        raise NotFoundException(f"Escalation ticket '{escalation_id}' not found.")

    if payload.status:
        esc.status = payload.status.upper()
        if esc.status == "RESOLVED":
            esc.resolved_at = datetime.now(timezone.utc)
            if esc.conversation:
                esc.conversation.resolution_status = "RESOLVED"
    if payload.priority:
        esc.priority = payload.priority.upper()
    if payload.assigned_agent is not None:
        esc.assigned_agent = payload.assigned_agent
    if payload.agent_notes is not None:
        esc.agent_notes = payload.agent_notes

    db.commit()
    db.refresh(esc)

    audit = AuditLog(
        admin_id=current_user.id,
        action="ESCALATION_UPDATE",
        target_entity="ESCALATION",
        target_id=escalation_id,
        details={"status": esc.status, "agent_notes": esc.agent_notes},
    )
    db.add(audit)
    db.commit()

    return ApiResponse(
        success=True,
        message="Escalation ticket updated.",
        data=EscalationResponse.model_validate(esc),
    )
