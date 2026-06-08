"""Security helper tests."""

from uuid import uuid4

import pytest
from jwt import InvalidTokenError

from app.core.config import Settings
from app.core.security import create_access_token, decode_access_token, hash_password, verify_password
from app.core.token_hashing import hash_refresh_token


def test_password_hashing_uses_non_plaintext_verifiable_hash() -> None:
    """Password hashes should not expose the original password and must verify."""
    password = "correct horse battery staple"

    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrong-password", hashed)


def test_access_token_contains_expected_claims() -> None:
    """Access tokens should round-trip key identity claims."""
    user_id = uuid4()
    settings = Settings(JWT_SECRET_KEY="test-secret-with-at-least-32-bytes")

    token = create_access_token(user_id, "patient", settings)
    claims = decode_access_token(token, settings)

    assert claims["sub"] == str(user_id)
    assert claims["role"] == "patient"
    assert claims["type"] == "access"
    assert "jti" in claims


def test_access_token_rejects_wrong_secret() -> None:
    """JWT validation must reject tokens signed by a different secret."""
    token = create_access_token(uuid4(), "doctor", Settings(JWT_SECRET_KEY="secret-a-with-at-least-32-bytes-ok"))

    with pytest.raises(InvalidTokenError):
        decode_access_token(token, Settings(JWT_SECRET_KEY="secret-b-with-at-least-32-bytes-ok"))


def test_refresh_token_hash_is_stable_and_not_plaintext() -> None:
    """Refresh token storage should use a deterministic one-way hash."""
    token = "opaque-refresh-token"

    token_hash = hash_refresh_token(token)

    assert token_hash == hash_refresh_token(token)
    assert token_hash != token
    assert len(token_hash) == 64
