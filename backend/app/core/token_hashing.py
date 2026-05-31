"""Hash helpers for opaque refresh tokens."""

from hashlib import sha256


def hash_refresh_token(token: str) -> str:
    """Return a stable SHA-256 hash for refresh token lookup."""
    return sha256(token.encode("utf-8")).hexdigest()

