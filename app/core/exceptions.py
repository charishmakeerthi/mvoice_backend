"""Standardized custom exceptions and error envelopes."""

from typing import Any, Dict, Optional
from fastapi import HTTPException, status


class AppException(HTTPException):
    """Base application exception with error code and detail."""

    def __init__(
        self,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail: str = "An unexpected error occurred.",
        error_code: str = "INTERNAL_ERROR",
        extra_data: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(status_code=status_code, detail=detail)
        self.error_code = error_code
        self.extra_data = extra_data or {}


class NotFoundException(AppException):
    """Resource not found exception (404)."""

    def __init__(self, detail: str = "Resource not found.", error_code: str = "NOT_FOUND"):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail,
            error_code=error_code,
        )


class UnauthorizedException(AppException):
    """Unauthorized exception (401)."""

    def __init__(self, detail: str = "Invalid or expired credentials.", error_code: str = "UNAUTHORIZED"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            error_code=error_code,
        )


class ForbiddenException(AppException):
    """Forbidden exception (403)."""

    def __init__(self, detail: str = "Access forbidden.", error_code: str = "FORBIDDEN"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
            error_code=error_code,
        )


class ValidationException(AppException):
    """Input validation exception (422)."""

    def __init__(
        self,
        detail: str = "Validation failed.",
        error_code: str = "VALIDATION_ERROR",
        extra_data: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail,
            error_code=error_code,
            extra_data=extra_data,
        )


class ResourceConflictException(AppException):
    """Resource conflict exception (409)."""

    def __init__(self, detail: str = "Resource already exists.", error_code: str = "CONFLICT"):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail,
            error_code=error_code,
        )
