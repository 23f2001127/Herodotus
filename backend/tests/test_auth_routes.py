"""Auth route contract tests with service dependencies overridden."""

from uuid import uuid4

from fastapi.testclient import TestClient

from app.api.v1.routes.auth import get_auth_service
from app.domain.enums import UserRole, UserStatus
from app.main import create_app
from app.schemas.auth import AuthenticatedUserResponse, TokenPairResponse


class FakeAuthService:
    """Small fake service for API contract tests."""

    async def register(self, payload, request) -> TokenPairResponse:
        """Return a deterministic token pair for registration."""
        return _token_pair(payload.email, payload.role)

    async def login(self, email: str, password: str, request) -> TokenPairResponse:
        """Return a deterministic token pair for login."""
        return _token_pair(email, UserRole.PATIENT)

    async def refresh(self, refresh_token: str, request) -> TokenPairResponse:
        """Return a deterministic rotated token pair."""
        return _token_pair("patient@example.com", UserRole.PATIENT, access_token="rotated-access")

    async def logout(self, refresh_token: str, request) -> bool:
        """Return a successful revocation result."""
        return True


def _token_pair(email: str, role: UserRole, access_token: str = "access-token") -> TokenPairResponse:
    """Build a token response used by fake auth service methods."""
    return TokenPairResponse(
        access_token=access_token,
        refresh_token="refresh-token",
        expires_in_seconds=900,
        user=AuthenticatedUserResponse(
            user_id=uuid4(),
            email=email,
            role=role,
            status=UserStatus.ACTIVE,
        ),
    )


def test_register_route_returns_token_pair() -> None:
    """Registration should expose the documented token response shape."""
    app = create_app()
    app.dependency_overrides[get_auth_service] = lambda: FakeAuthService()
    client = TestClient(app)

    response = client.post(
        "/api/v1/auth/register",
        json={"email": "patient@example.com", "password": "long-secure-password", "role": "patient"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["access_token"] == "access-token"
    assert body["token_type"] == "bearer"
    assert body["user"]["role"] == "patient"


def test_login_refresh_and_logout_routes_return_contracts() -> None:
    """Login, refresh, and logout routes should expose stable response shapes."""
    app = create_app()
    app.dependency_overrides[get_auth_service] = lambda: FakeAuthService()
    client = TestClient(app)

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "patient@example.com", "password": "long-secure-password"},
    )
    refresh = client.post("/api/v1/auth/refresh", json={"refresh_token": "refresh-token-value-long-enough-32"})
    logout = client.post("/api/v1/auth/logout", json={"refresh_token": "refresh-token-value-long-enough-32"})

    assert login.status_code == 200
    assert login.json()["user"]["email"] == "patient@example.com"
    assert refresh.status_code == 200
    assert refresh.json()["access_token"] == "rotated-access"
    assert logout.status_code == 200
    assert logout.json() == {"revoked": True}
