"""Health endpoint tests."""

from fastapi.testclient import TestClient

from app.main import create_app


def test_health_endpoint_returns_service_metadata() -> None:
    """The health endpoint should be unauthenticated and stable."""
    client = TestClient(create_app())

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "Herodotus Clinical Copilot API",
        "version": "0.1.0",
        "environment": "local",
    }

