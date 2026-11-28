"""Reusable FastAPI dependencies for authentication, database, and permissions."""

from typing import Generator, Optional
from fastapi import Depends, Header, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import ForbiddenException, UnauthorizedException
from app.core.security import decode_access_token
from app.database.session import get_db
from app.models.admin import AdminUser
from app.schemas.auth import TokenPayload

# OAuth2 scheme pointing to login endpoint
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/auth/login",
    auto_error=False,
)


def get_current_admin_user(
    db: Session = Depends(get_db),
    token: Optional[str] = Depends(oauth2_scheme),
) -> AdminUser:
    """Validate JWT token and return authenticated AdminUser."""
    if not token:
        raise UnauthorizedException("Authentication credentials were not provided.")

    payload = decode_access_token(token)
    if not payload:
        raise UnauthorizedException("Invalid or expired authentication token.")

    user_id: Optional[str] = payload.get("sub")
    if not user_id:
        raise UnauthorizedException("Could not validate credentials.")

    user = db.query(AdminUser).filter(AdminUser.id == user_id).first()
    if not user:
        raise UnauthorizedException("User not found or has been deactivated.")

    if not user.is_active:
        raise ForbiddenException("User account is inactive.")

    return user


def get_current_active_admin(
    current_user: AdminUser = Depends(get_current_admin_user),
) -> AdminUser:
    """Ensure authenticated user has active admin privileges."""
    return current_user


def require_role(required_role: str):
    """Dependency factory to enforce specific roles (e.g. SUPER_ADMIN)."""
    def role_checker(current_user: AdminUser = Depends(get_current_admin_user)) -> AdminUser:
        if current_user.role != required_role and current_user.role != "SUPER_ADMIN":
            raise ForbiddenException(f"Operation requires '{required_role}' privileges.")
        return current_user
    return role_checker
