"""Audit log retrieval API endpoints for administrative compliance and security monitoring."""

from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_admin, get_db
from app.models.admin import AdminUser
from app.models.audit import AuditLog
from app.schemas.common import PaginatedData, PaginatedResponse

router = APIRouter(prefix="/audit-logs", tags=["Audit & Security Logs"])


@router.get("", response_model=PaginatedResponse[dict])
def list_audit_logs(
    action: Optional[str] = Query(None),
    target_entity: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_active_admin),
) -> PaginatedResponse[dict]:
    """List system audit log events with filtering and pagination."""
    query = db.query(AuditLog)
    if action:
        query = query.filter(AuditLog.action == action.upper())
    if target_entity:
        query = query.filter(AuditLog.target_entity == target_entity.upper())

    total = query.count()
    items = query.order_by(AuditLog.timestamp.desc()).offset((page - 1) * page_size).limit(page_size).all()
    total_pages = (total + page_size - 1) // page_size if total > 0 else 1

    records = [
        {
            "id": log.id,
            "admin_id": log.admin_id,
            "admin_username": log.admin_user.username if log.admin_user else "System",
            "action": log.action,
            "target_entity": log.target_entity,
            "target_id": log.target_id,
            "ip_address": log.ip_address,
            "details": log.details,
            "timestamp": log.timestamp.isoformat() if log.timestamp else None,
        }
        for log in items
    ]

    return PaginatedResponse(
        success=True,
        message="Audit logs retrieved successfully.",
        data=PaginatedData(
            items=records,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        ),
    )
