"""Schemas for health-check responses."""

from pydantic import BaseModel, ConfigDict


class HealthResponse(BaseModel):
    """Public health-check response."""

    model_config = ConfigDict(extra="forbid")

    status: str
    service: str
    version: str
    environment: str

