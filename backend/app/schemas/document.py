"""Pydantic schemas for document ingestion and retrieval."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.domain.enums import DocumentStatus, DocumentType


class DocumentResponse(BaseModel):
    """Output schema for a document."""

    id: UUID
    patient_id: UUID
    uploaded_by_user_id: UUID
    document_type: DocumentType
    original_filename: str
    content_type: str
    status: DocumentStatus
    processed_at: datetime | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentListResponse(BaseModel):
    """Output schema for a list of documents."""

    items: list[DocumentResponse]
    total: int
