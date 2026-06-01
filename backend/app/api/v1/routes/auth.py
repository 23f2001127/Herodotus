"""Authentication routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.auth import AuthService
from app.core.config import Settings, get_settings
from app.infrastructure.database.session import get_session
from app.schemas.auth import (
    LoginRequest,
    LogoutRequest,
    LogoutResponse,
    RefreshRequest,
    RegisterRequest,
    TokenPairResponse,
)

router = APIRouter(prefix="/auth")


def get_auth_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AuthService:
    """Build the auth service for request handlers."""
    return AuthService(session, settings)


@router.post("/register", response_model=TokenPairResponse, status_code=201)
async def register(
    payload: RegisterRequest,
    request: Request,
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> TokenPairResponse:
    """Register a user and issue an initial token pair."""
    return await service.register(payload, request)


@router.post("/login", response_model=TokenPairResponse)
async def login(
    payload: LoginRequest,
    request: Request,
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> TokenPairResponse:
    """Authenticate a user and issue a token pair."""
    return await service.login(payload.email, payload.password, request)


@router.post("/refresh", response_model=TokenPairResponse)
async def refresh(
    payload: RefreshRequest,
    request: Request,
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> TokenPairResponse:
    """Rotate a refresh token and issue a fresh token pair."""
    return await service.refresh(payload.refresh_token, request)


@router.post("/logout", response_model=LogoutResponse)
async def logout(
    payload: LogoutRequest,
    request: Request,
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> LogoutResponse:
    """Revoke a refresh token."""
    return LogoutResponse(revoked=await service.logout(payload.refresh_token, request))
