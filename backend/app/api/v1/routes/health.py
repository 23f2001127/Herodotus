"""Health and readiness endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.application.health import HealthService, get_health_service
from app.schemas.health import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check(service: Annotated[HealthService, Depends(get_health_service)]) -> HealthResponse:
    """Return service health without requiring authentication."""
    return await service.check()
