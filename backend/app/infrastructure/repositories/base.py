"""Reusable repository helpers for patient-scoped persistence."""

from typing import Generic, TypeVar
from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database.base import Base

ModelT = TypeVar("ModelT", bound=Base)


class Repository(Generic[ModelT]):
    """Base repository with shared async database helpers."""

    model: type[ModelT]

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, entity_id: UUID) -> ModelT | None:
        """Fetch a model by primary key."""
        return await self.session.get(self.model, entity_id)

    def select(self) -> Select[tuple[ModelT]]:
        """Create a typed select statement for the repository model."""
        return select(self.model)


class PatientScopedRepository(Repository[ModelT]):
    """Repository helper that forces patient-scoped queries."""

    async def get_for_patient(self, patient_id: UUID, entity_id: UUID) -> ModelT | None:
        """Fetch a model by ID only when it belongs to the requested patient."""
        statement = self.select().where(
            self.model.id == entity_id,
            self.model.patient_id == patient_id,  # type: ignore[attr-defined]
        )
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

