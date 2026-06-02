"""Endpoints for document ingestion and retrieval."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import authorize_patient_access, get_current_user
from app.application.documents import ingest_document
from app.infrastructure.database.models import Document, User
from app.infrastructure.database.session import get_session
from app.infrastructure.storage.base import ObjectStorageService
from app.infrastructure.storage.local import get_storage_service
from app.schemas.document import DocumentListResponse, DocumentResponse

router = APIRouter(prefix="/patients/{patient_id}/documents", tags=["documents"])

# Accepted file types for MVP
ALLOWED_CONTENT_TYPES = [
    "application/pdf",
    "image/jpeg",
    "image/png",
    "image/jpg",
]

@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    patient_id: Annotated[UUID, Depends(authorize_patient_access)],
    background_tasks: BackgroundTasks,
    file: Annotated[UploadFile, File(...)],
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
    storage: Annotated[ObjectStorageService, Depends(get_storage_service)],
) -> Document:
    """Upload a medical document for processing."""
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type. Allowed types: {', '.join(ALLOWED_CONTENT_TYPES)}",
        )

    document = await ingest_document(
        session=session,
        storage=storage,
        background_tasks=background_tasks,
        file=file,
        patient_id=patient_id,
        uploader_id=current_user.id,
    )

    return document

@router.get("", response_model=DocumentListResponse)
async def list_documents(
    patient_id: Annotated[UUID, Depends(authorize_patient_access)],
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
    skip: int = 0,
    limit: int = 100,
) -> DocumentListResponse:
    """List documents for a patient."""
    count_stmt = select(func.count()).select_from(Document).where(Document.patient_id == patient_id)
    total = await session.scalar(count_stmt) or 0

    stmt = (
        select(Document)
        .where(Document.patient_id == patient_id)
        .order_by(Document.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await session.execute(stmt)
    documents = list(result.scalars().all())

    return DocumentListResponse(items=documents, total=total)
