"""Human escalation case Pydantic schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class EscalationCreate(BaseModel):
    """Payload to trigger human escalation."""

    conversation_id: str
    call_id: str
    reason: str = Field(..., description="USER_REQUEST, LOW_CONFIDENCE, OUT_OF_SCOPE, SYSTEM_ERROR")
    priority: str = Field(default="MEDIUM", description="LOW, MEDIUM, HIGH, URGENT")
    user_query_summary: Optional[str] = None


class EscalationUpdate(BaseModel):
    """Payload for human agent to update case status."""

    status: Optional[str] = Field(None, description="PENDING, IN_REVIEW, RESOLVED, REJECTED")
    priority: Optional[str] = None
    assigned_agent: Optional[str] = None
    agent_notes: Optional[str] = None


class EscalationResponse(BaseModel):
    """Escalation case detail representation."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    conversation_id: str
    call_id: str
    reason: str
    status: str
    priority: str
    user_query_summary: Optional[str] = None
    assigned_agent: Optional[str] = None
    agent_notes: Optional[str] = None
    created_at: datetime
    resolved_at: Optional[datetime] = None
