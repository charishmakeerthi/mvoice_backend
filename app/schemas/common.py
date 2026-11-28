"""Standardized API Response models and pagination envelopes."""

from datetime import datetime, timezone
from typing import Any, Generic, List, Optional, TypeVar
from pydantic import BaseModel, Field

DataT = TypeVar("DataT")


def current_utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class ApiResponse(BaseModel, Generic[DataT]):
    """Standardized API response wrapper."""

    success: bool = True
    message: str = "Operation completed successfully."
    data: Optional[DataT] = None
    timestamp: str = Field(default_factory=current_utc_iso)
    request_id: Optional[str] = None


class PaginatedData(BaseModel, Generic[DataT]):
    """Standard paginated payload structure."""

    items: List[DataT]
    total: int
    page: int
    page_size: int
    total_pages: int


class PaginatedResponse(ApiResponse[PaginatedData[DataT]], Generic[DataT]):
    """Standard paginated API response."""
    pass


class ErrorDetail(BaseModel):
    """Structured error message details."""

    error_code: str
    message: str
    details: Optional[Any] = None
    timestamp: str = Field(default_factory=current_utc_iso)
