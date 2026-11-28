"""Call-center and Voice Bot Analytics API endpoints."""

from typing import Dict, List
from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_admin, get_db
from app.models.admin import AdminUser
from app.models.conversation import Conversation, Message
from app.models.document import Document
from app.models.escalation import Escalation
from app.models.session import CallSession
from app.schemas.analytics import (
    AnalyticsSummary,
    CallVolumeTrend,
    IntentCount,
    LanguageDistribution,
    OverviewMetrics,
)
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/analytics", tags=["Admin Analytics & Reporting"])


@router.get("/overview", response_model=ApiResponse[OverviewMetrics])
def get_overview_metrics(
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_active_admin),
) -> ApiResponse[OverviewMetrics]:
    """Retrieve top-level KPI metrics for the GSSSB recruitment dashboard."""
    total_calls = db.query(CallSession).count()
    escalated_calls = db.query(CallSession).filter(CallSession.status == "ESCALATED").count()
    ai_handled_calls = total_calls - escalated_calls

    resolved_convs = db.query(Conversation).filter(Conversation.resolution_status == "RESOLVED").count()
    total_convs = db.query(Conversation).count()

    resolution_rate = round((resolved_convs / total_convs * 100), 1) if total_convs > 0 else 100.0
    escalation_rate = round((escalated_calls / total_calls * 100), 1) if total_calls > 0 else 0.0

    # Avg response time
    avg_resp = db.query(func.avg(Message.response_time_ms)).filter(Message.sender_type == "ASSISTANT").scalar()
    avg_response_time_ms = round(float(avg_resp), 1) if avg_resp else 0.0

    active_docs = db.query(Document).filter(Document.status != "FAILED").count()

    return ApiResponse(
        success=True,
        message="Overview metrics calculated.",
        data=OverviewMetrics(
            total_calls=total_calls,
            ai_handled_calls=ai_handled_calls,
            human_escalations=escalated_calls,
            resolution_rate=resolution_rate,
            escalation_rate=escalation_rate,
            avg_response_time_ms=avg_response_time_ms,
            active_documents=active_docs,
        ),
    )


@router.get("/languages", response_model=ApiResponse[LanguageDistribution])
def get_language_distribution(
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_active_admin),
) -> ApiResponse[LanguageDistribution]:
    """Retrieve applicant query volume categorized by language."""
    gu_count = db.query(CallSession).filter(CallSession.applicant_language == "gu").count()
    hi_count = db.query(CallSession).filter(CallSession.applicant_language == "hi").count()
    en_count = db.query(CallSession).filter(CallSession.applicant_language == "en").count()
    other_count = db.query(CallSession).filter(~CallSession.applicant_language.in_(["gu", "hi", "en"])).count()

    return ApiResponse(
        success=True,
        message="Language distribution retrieved.",
        data=LanguageDistribution(
            gujarati=gu_count,
            hindi=hi_count,
            english=en_count,
            other=other_count,
        ),
    )


@router.get("/intents", response_model=ApiResponse[List[IntentCount]])
def get_intent_distribution(
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_active_admin),
) -> ApiResponse[List[IntentCount]]:
    """Retrieve breakdown of user queries by recruitment intent."""
    results = (
        db.query(Message.intent, func.count(Message.id))
        .filter(Message.intent.isnot(None), Message.sender_type == "USER")
        .group_by(Message.intent)
        .all()
    )

    total = sum(count for _, count in results) or 1
    items = [
        IntentCount(
            intent=intent or "UNKNOWN",
            count=count,
            percentage=round(count / total * 100, 1),
        )
        for intent, count in results
    ]

    return ApiResponse(
        success=True,
        message="Intent distribution retrieved.",
        data=items,
    )


@router.get("/summary", response_model=ApiResponse[AnalyticsSummary])
def get_analytics_summary(
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_active_admin),
) -> ApiResponse[AnalyticsSummary]:
    """Retrieve consolidated analytics payload for single-call dashboard rendering."""
    # Metrics
    total_calls = db.query(CallSession).count()
    escalated_calls = db.query(CallSession).filter(CallSession.status == "ESCALATED").count()
    ai_handled_calls = total_calls - escalated_calls
    resolved_convs = db.query(Conversation).filter(Conversation.resolution_status == "RESOLVED").count()
    total_convs = db.query(Conversation).count()
    resolution_rate = round((resolved_convs / total_convs * 100), 1) if total_convs > 0 else 100.0
    escalation_rate = round((escalated_calls / total_calls * 100), 1) if total_calls > 0 else 0.0
    avg_resp = db.query(func.avg(Message.response_time_ms)).filter(Message.sender_type == "ASSISTANT").scalar()
    avg_response_time_ms = round(float(avg_resp), 1) if avg_resp else 0.0
    active_docs = db.query(Document).filter(Document.status != "FAILED").count()

    metrics = OverviewMetrics(
        total_calls=total_calls,
        ai_handled_calls=ai_handled_calls,
        human_escalations=escalated_calls,
        resolution_rate=resolution_rate,
        escalation_rate=escalation_rate,
        avg_response_time_ms=avg_response_time_ms,
        active_documents=active_docs,
    )

    # Languages
    lang_dist = LanguageDistribution(
        gujarati=db.query(CallSession).filter(CallSession.applicant_language == "gu").count(),
        hindi=db.query(CallSession).filter(CallSession.applicant_language == "hi").count(),
        english=db.query(CallSession).filter(CallSession.applicant_language == "en").count(),
        other=db.query(CallSession).filter(~CallSession.applicant_language.in_(["gu", "hi", "en"])).count(),
    )

    # Top Intents
    results = (
        db.query(Message.intent, func.count(Message.id))
        .filter(Message.intent.isnot(None), Message.sender_type == "USER")
        .group_by(Message.intent)
        .all()
    )
    total_intents = sum(count for _, count in results) or 1
    intents = [
        IntentCount(
            intent=intent or "UNKNOWN",
            count=count,
            percentage=round(count / total_intents * 100, 1),
        )
        for intent, count in results
    ]

    return ApiResponse(
        success=True,
        message="Analytics summary retrieved.",
        data=AnalyticsSummary(
            metrics=metrics,
            language_distribution=lang_dist,
            top_intents=intents,
            volume_trend=[],
        ),
    )
