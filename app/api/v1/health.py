"""Health check and system status API endpoint."""

import time
from typing import Any, Dict
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.session import get_db
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/health", tags=["Health & Status"])

START_TIME = time.time()


@router.get("", response_model=ApiResponse[Dict[str, Any]])
def health_check(db: Session = Depends(get_db)) -> ApiResponse[Dict[str, Any]]:
    """Verify backend status, database connection, and configuration."""
    db_status = "healthy"
    try:
        db.execute(text("SELECT 1"))
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"

    uptime_seconds = round(time.time() - START_TIME, 2)

    return ApiResponse(
        success=True,
        message="GSSSB Multilingual Voice Bot Backend is active and healthy.",
        data={
            "service": settings.PROJECT_NAME,
            "version": settings.VERSION,
            "status": "OPERATIONAL",
            "database_status": db_status,
            "uptime_seconds": uptime_seconds,
            "supported_languages": ["gu", "hi", "en"],
            "default_language": settings.DEFAULT_LANGUAGE,
        },
    )
