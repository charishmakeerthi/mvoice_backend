"""Admin dashboard analytics and reporting Pydantic schemas."""

from typing import Dict, List
from pydantic import BaseModel


class OverviewMetrics(BaseModel):
    """Key performance indicators for call-center dashboard."""

    total_calls: int = 0
    ai_handled_calls: int = 0
    human_escalations: int = 0
    resolution_rate: float = 0.0  # percentage
    escalation_rate: float = 0.0  # percentage
    avg_response_time_ms: float = 0.0
    active_documents: int = 0


class LanguageDistribution(BaseModel):
    """Breakdown of interactions by applicant language."""

    gujarati: int = 0
    hindi: int = 0
    english: int = 0
    other: int = 0


class IntentCount(BaseModel):
    """Count of queries per recognized intent."""

    intent: str
    count: int
    percentage: float


class CallVolumeTrend(BaseModel):
    """Daily call volume breakdown."""

    date: str
    total_calls: int
    ai_resolved: int
    escalated: int


class AnalyticsSummary(BaseModel):
    """Complete aggregated analytics payload for dashboard graphs."""

    metrics: OverviewMetrics
    language_distribution: LanguageDistribution
    top_intents: List[IntentCount]
    volume_trend: List[CallVolumeTrend]
