"""Database metadata tests for the initial schema."""

from app.infrastructure.database import models  # noqa: F401
from app.infrastructure.database.base import Base


def test_required_tables_are_registered() -> None:
    """SQLAlchemy metadata should include the MVP's core tables."""
    required_tables = {
        "users",
        "refresh_tokens",
        "patients",
        "doctors",
        "documents",
        "diagnoses",
        "symptoms",
        "allergies",
        "medications",
        "lab_results",
        "visits",
        "conversations",
        "embeddings",
        "graph_relationships",
        "audit_logs",
        "notifications",
        "appointments",
    }

    assert required_tables.issubset(Base.metadata.tables.keys())
