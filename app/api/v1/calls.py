"""Call and voice interaction history API endpoints."""

from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_admin, get_db
from app.core.exceptions import NotFoundException
from app.models.admin import AdminUser
from app.models.session import CallSession
from app.schemas.chat import ConversationResponse
from app.schemas.common import ApiResponse, PaginatedData, PaginatedResponse

router = APIRouter(prefix="/calls", tags=["Call Sessions & Conversations"])


@router.get("", response_model=PaginatedResponse[dict])
def list_calls(
    language: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(15, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_active_admin),
) -> PaginatedResponse[dict]:
    """List recent applicant calls with pagination and status filters."""
    query = db.query(CallSession)
    if language:
        query = query.filter(CallSession.applicant_language == language)
    if status:
        query = query.filter(CallSession.status == status.upper())

    total = query.count()
    sessions = query.order_by(CallSession.started_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    total_pages = (total + page_size - 1) // page_size if total > 0 else 1

    items = [
        {
            "id": s.id,
            "session_token": s.session_token,
            "channel": s.channel,
            "applicant_language": s.applicant_language,
            "status": s.status,
            "duration_seconds": s.duration_seconds,
            "started_at": s.started_at.isoformat() if s.started_at else None,
            "ended_at": s.ended_at.isoformat() if s.ended_at else None,
            "is_escalated": s.conversation.is_escalated if s.conversation else False,
            "resolution_status": s.conversation.resolution_status if s.conversation else "UNKNOWN",
            "message_count": len(s.conversation.messages) if s.conversation else 0,
        }
        for s in sessions
    ]

    return PaginatedResponse(
        success=True,
        message="Call sessions retrieved.",
        data=PaginatedData(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        ),
    )


@router.get("/{call_id}", response_model=ApiResponse[dict])
def get_call_detail(
    call_id: str,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_active_admin),
) -> ApiResponse[dict]:
    """Retrieve full details and turn-by-turn messages of a call session."""
    session = db.query(CallSession).filter(CallSession.id == call_id).first()
    if not session:
        raise NotFoundException(f"Call session '{call_id}' not found.")

    conversation_data = ConversationResponse.model_validate(session.conversation).model_dump() if session.conversation else None

    return ApiResponse(
        success=True,
        message="Call session details retrieved.",
        data={
            "session": {
                "id": session.id,
                "session_token": session.session_token,
                "channel": session.channel,
                "applicant_language": session.applicant_language,
                "status": session.status,
                "duration_seconds": session.duration_seconds,
                "started_at": session.started_at.isoformat() if session.started_at else None,
                "ended_at": session.ended_at.isoformat() if session.ended_at else None,
            },
            "conversation": conversation_data,
        },
    )
