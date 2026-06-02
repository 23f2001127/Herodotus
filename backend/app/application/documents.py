"""Document business logic and orchestration."""

import hashlib
from uuid import UUID

from fastapi import BackgroundTasks, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.enums import DocumentStatus, DocumentType
from app.infrastructure.database.models import Document
from app.infrastructure.storage.base import ObjectStorageService
from app.workers.document_processor import process_document_task


async def determine_document_type(filename: str) -> DocumentType:
    """Infer document type from filename for MVP. Could be enhanced with AI later."""
    lower_name = filename.lower()
    if "lab" in lower_name or "blood" in lower_name:
        return DocumentType.LAB_REPORT
    if "prescription" in lower_name or "rx" in lower_name:
        return DocumentType.PRESCRIPTION
    if "discharge" in lower_name:
        return DocumentType.DISCHARGE_SUMMARY
    if "consultation" in lower_name or "note" in lower_name:
        return DocumentType.CONSULTATION_NOTE
    if "scan" in lower_name or "imaging" in lower_name:
        return DocumentType.IMAGING_REPORT
    return DocumentType.OTHER


async def ingest_document(
    session: AsyncSession,
    storage: ObjectStorageService,
    background_tasks: BackgroundTasks,
    file: UploadFile,
    patient_id: UUID,
    uploader_id: UUID,
) -> Document:
    """
    Handle the full flow of uploading a document:
    1. Read and hash file
    2. Upload to storage
    3. Save DB record
    4. Queue processing task
    """
    # Read entire file into memory for hashing and upload.
    # For large files in a real production app, this should be chunked.
    file_content = await file.read()
    file_hash = hashlib.sha256(file_content).hexdigest()

    # Create safe storage key
    extension = file.filename.split(".")[-1] if file.filename and "." in file.filename else "bin"
    storage_key = f"patients/{patient_id}/documents/{file_hash}.{extension}"

    # Upload to storage
    content_type = file.content_type or "application/octet-stream"
    await storage.upload_file(file_content, storage_key, content_type)

    # Determine type
    doc_type = await determine_document_type(file.filename or "")

    # Create DB record
    document = Document(
        patient_id=patient_id,
        uploaded_by_user_id=uploader_id,
        document_type=doc_type,
        original_filename=file.filename or "unknown",
        content_type=content_type,
        storage_key=storage_key,
        sha256_hash=file_hash,
        status=DocumentStatus.UPLOADED,
    )
    session.add(document)
    await session.commit()
    await session.refresh(document)

    # Queue processing
    background_tasks.add_task(process_document_task, document.id)

    return document
