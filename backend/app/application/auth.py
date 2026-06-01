"""Authentication use cases for registration, login, refresh, and logout."""

from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi import HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.application.audit import AuditService
from app.core.config import Settings
from app.core.security import create_access_token, generate_refresh_token, hash_password, verify_password
from app.core.token_hashing import hash_refresh_token
from app.domain.enums import UserRole, UserStatus
from app.infrastructure.database.models import Doctor, Patient, RefreshToken, User
from app.schemas.auth import AuthenticatedUserResponse, RegisterRequest, TokenPairResponse


class AuthService:
    """Coordinates authentication workflows and token persistence."""

    def __init__(self, session: AsyncSession, settings: Settings) -> None:
        self._session = session
        self._settings = settings
        self._audit = AuditService(session)

    async def register(self, payload: RegisterRequest, request: Request | None = None) -> TokenPairResponse:
        """Create a new user and matching role profile."""
        existing = await self._session.scalar(select(User).where(User.email == payload.email.lower()))
        if existing:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered.")

        user = User(
            email=payload.email.lower(),
            password_hash=hash_password(payload.password),
            role=payload.role,
            status=UserStatus.ACTIVE
            if payload.role in {UserRole.PATIENT, UserRole.ADMIN}
            else UserStatus.PENDING_VERIFICATION,
        )
        self._session.add(user)
        await self._session.flush()

        if payload.role == UserRole.PATIENT:
            self._session.add(Patient(user_id=user.id))
        elif payload.role == UserRole.DOCTOR:
            self._session.add(Doctor(user_id=user.id, display_name=payload.display_name or payload.email))

        await self._audit.record(
            actor_user_id=user.id,
            action="auth.register",
            resource_type="user",
            resource_id=user.id,
            ip_address=_client_ip(request),
            user_agent=_user_agent(request),
            metadata={"role": user.role.value},
        )
        await self._session.commit()
        await self._session.refresh(user)
        return await self._issue_token_pair(user)

    async def login(self, email: str, password: str, request: Request | None = None) -> TokenPairResponse:
        """Authenticate a user and issue a new token pair."""
        user = await self._session.scalar(select(User).where(User.email == email.lower()))
        if not user or not verify_password(password, user.password_hash):
            await self._audit.record(
                action="auth.login_failed",
                resource_type="user",
                ip_address=_client_ip(request),
                user_agent=_user_agent(request),
                metadata={"email": email.lower()},
            )
            await self._session.commit()
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials.")

        if user.status == UserStatus.DISABLED:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User account is disabled.")

        user.last_login_at = datetime.now(UTC)
        await self._audit.record(
            actor_user_id=user.id,
            action="auth.login",
            resource_type="user",
            resource_id=user.id,
            ip_address=_client_ip(request),
            user_agent=_user_agent(request),
        )
        await self._session.commit()
        await self._session.refresh(user)
        return await self._issue_token_pair(user)

    async def refresh(self, refresh_token: str, request: Request | None = None) -> TokenPairResponse:
        """Rotate a valid refresh token and issue a fresh token pair."""
        stored_token = await self._get_active_refresh_token(refresh_token)
        user = stored_token.user
        if user.status == UserStatus.DISABLED:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User account is disabled.")

        stored_token.revoked_at = datetime.now(UTC)
        token_pair = await self._issue_token_pair(user, commit=False)
        new_token = await self._get_active_refresh_token(token_pair.refresh_token)
        stored_token.replaced_by_token_id = new_token.id
        await self._audit.record(
            actor_user_id=user.id,
            action="auth.refresh",
            resource_type="refresh_token",
            resource_id=stored_token.id,
            ip_address=_client_ip(request),
            user_agent=_user_agent(request),
        )
        await self._session.commit()
        return token_pair

    async def logout(self, refresh_token: str, request: Request | None = None) -> bool:
        """Revoke a refresh token if it exists and is still active."""
        token_hash = hash_refresh_token(refresh_token)
        stored_token = await self._session.scalar(
            select(RefreshToken).where(RefreshToken.token_hash == token_hash)
        )
        if not stored_token or stored_token.revoked_at is not None:
            return False

        stored_token.revoked_at = datetime.now(UTC)
        await self._audit.record(
            actor_user_id=stored_token.user_id,
            action="auth.logout",
            resource_type="refresh_token",
            resource_id=stored_token.id,
            ip_address=_client_ip(request),
            user_agent=_user_agent(request),
        )
        await self._session.commit()
        return True

    async def _issue_token_pair(self, user: User, commit: bool = True) -> TokenPairResponse:
        """Persist a refresh token and return the matching token response."""
        access_token = create_access_token(user.id, user.role.value, self._settings)
        refresh_token = generate_refresh_token()
        stored_token = RefreshToken(
            user_id=user.id,
            token_hash=hash_refresh_token(refresh_token),
            expires_at=datetime.now(UTC) + timedelta(days=self._settings.refresh_token_days),
        )
        self._session.add(stored_token)
        await self._session.flush()
        if commit:
            await self._session.commit()

        return TokenPairResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in_seconds=self._settings.access_token_minutes * 60,
            user=AuthenticatedUserResponse(
                user_id=user.id,
                email=user.email,
                role=user.role,
                status=user.status,
            ),
        )

    async def _get_active_refresh_token(self, refresh_token: str) -> RefreshToken:
        """Load and validate a refresh token from server-side storage."""
        token_hash = hash_refresh_token(refresh_token)
        stored_token = await self._session.scalar(
            select(RefreshToken).options(selectinload(RefreshToken.user)).where(RefreshToken.token_hash == token_hash)
        )
        now = datetime.now(UTC)
        if not stored_token or stored_token.revoked_at is not None or stored_token.expires_at <= now:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token.")
        return stored_token


def _client_ip(request: Request | None) -> str | None:
    """Read client IP from a FastAPI request when available."""
    return request.client.host if request and request.client else None


def _user_agent(request: Request | None) -> str | None:
    """Read user agent from a FastAPI request when available."""
    return request.headers.get("user-agent") if request else None


def user_id_from_claims(claims: dict) -> UUID:
    """Extract a user UUID from validated JWT claims."""
    return UUID(str(claims["sub"]))
