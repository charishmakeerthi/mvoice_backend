"""Admin authentication and profile management endpoints."""

from datetime import timedelta
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_admin, get_db, require_role
from app.core.config import settings
from app.core.exceptions import ResourceConflictException, UnauthorizedException
from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.admin import AdminUser
from app.models.audit import AuditLog
from app.schemas.auth import AdminUserCreate, AdminUserResponse, LoginRequest, Token
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=ApiResponse[Token])
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> ApiResponse[Token]:
    """Authenticate administrator and generate JWT access token."""
    user = db.query(AdminUser).filter(AdminUser.username == payload.username).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise UnauthorizedException("Invalid username or password.")

    if not user.is_active:
        raise UnauthorizedException("Your admin account is currently disabled.")

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    token_str = create_access_token(
        subject=user.id,
        expires_delta=access_token_expires,
        extra_claims={"role": user.role, "username": user.username},
    )

    # Log successful login to audit
    audit = AuditLog(
        admin_id=user.id,
        action="LOGIN_SUCCESS",
        target_entity="USER",
        target_id=user.id,
        details={"username": user.username, "role": user.role},
    )
    db.add(audit)
    db.commit()

    return ApiResponse(
        success=True,
        message="Authentication successful.",
        data=Token(
            access_token=token_str,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user_id=user.id,
            username=user.username,
            role=user.role,
        ),
    )


@router.get("/me", response_model=ApiResponse[AdminUserResponse])
def get_current_user_profile(
    current_user: AdminUser = Depends(get_current_active_admin),
) -> ApiResponse[AdminUserResponse]:
    """Retrieve details for the currently logged-in administrator."""
    return ApiResponse(
        success=True,
        message="Admin profile retrieved.",
        data=AdminUserResponse.model_validate(current_user),
    )


@router.post("/register", response_model=ApiResponse[AdminUserResponse], status_code=status.HTTP_201_CREATED)
def register_admin_user(
    payload: AdminUserCreate,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(require_role("SUPER_ADMIN")),
) -> ApiResponse[AdminUserResponse]:
    """Register a new administrator or call-center agent (SUPER_ADMIN only)."""
    existing_user = db.query(AdminUser).filter(
        (AdminUser.username == payload.username) | (AdminUser.email == payload.email)
    ).first()
    if existing_user:
        raise ResourceConflictException("A user with this username or email already exists.")

    new_user = AdminUser(
        username=payload.username,
        email=payload.email,
        hashed_password=get_password_hash(payload.password),
        full_name=payload.full_name,
        role=payload.role,
        is_active=True,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    audit = AuditLog(
        admin_id=current_user.id,
        action="CREATE_ADMIN_USER",
        target_entity="USER",
        target_id=new_user.id,
        details={"created_username": new_user.username, "role": new_user.role},
    )
    db.add(audit)
    db.commit()

    return ApiResponse(
        success=True,
        message="Admin user registered successfully.",
        data=AdminUserResponse.model_validate(new_user),
    )
