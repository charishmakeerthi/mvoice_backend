"""Authentication and Admin user Pydantic schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class LoginRequest(BaseModel):
    """Admin login payload."""

    username: str = Field(..., min_length=3, max_length=50, json_schema_extra={"example": "admin"})
    password: str = Field(..., min_length=6, json_schema_extra={"example": "AdminPassword@GSSSB2026"})


class Token(BaseModel):
    """JWT Token response payload."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user_id: str
    username: str
    role: str


class TokenPayload(BaseModel):
    """Decoded JWT payload data."""

    sub: Optional[str] = None
    role: Optional[str] = None
    exp: Optional[int] = None


class AdminUserCreate(BaseModel):
    """Payload to register a new admin/operator."""

    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: Optional[str] = None
    role: str = "ADMIN"


class AdminUserResponse(BaseModel):
    """Admin user profile response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    username: str
    email: str
    full_name: Optional[str] = None
    role: str
    is_active: bool
    created_at: datetime
