"""Schemas for authentication and authorization APIs."""

from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.domain.enums import UserRole, UserStatus


class RegisterRequest(BaseModel):
    """Request payload for account registration."""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    role: UserRole
    display_name: str | None = Field(default=None, max_length=200)


class LoginRequest(BaseModel):
    """Request payload for password login."""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class RefreshRequest(BaseModel):
    """Request payload for refresh-token rotation."""

    model_config = ConfigDict(extra="forbid")

    refresh_token: str = Field(min_length=32)


class LogoutRequest(BaseModel):
    """Request payload for refresh-token revocation."""

    model_config = ConfigDict(extra="forbid")

    refresh_token: str = Field(min_length=32)


class AuthenticatedUserResponse(BaseModel):
    """Public user shape returned by auth endpoints."""

    model_config = ConfigDict(extra="forbid")

    user_id: UUID
    email: EmailStr
    role: UserRole
    status: UserStatus


class TokenPairResponse(BaseModel):
    """Access and refresh token response."""

    model_config = ConfigDict(extra="forbid")

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in_seconds: int
    user: AuthenticatedUserResponse


class LogoutResponse(BaseModel):
    """Logout response."""

    model_config = ConfigDict(extra="forbid")

    revoked: bool

