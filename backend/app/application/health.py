"""Health-check application service."""

from app.core.config import Settings, get_settings
from app.schemas.health import HealthResponse


class HealthService:
    """Collects lightweight service health metadata."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def check(self) -> HealthResponse:
        """Return readiness information for load balancers and smoke tests."""
        return HealthResponse(
            status="ok",
            service=self._settings.app_name,
            version=self._settings.app_version,
            environment=self._settings.environment,
        )


def get_health_service() -> HealthService:
    """Build a health service from application settings."""
    return HealthService(get_settings())

