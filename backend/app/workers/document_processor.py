"""Background worker for extracting text from uploaded documents."""

import io
import logging
from uuid import UUID

from pypdf import PdfReader
from sqlalchemy import select

from app.application.rag import index_document_pages
from app.domain.enums import DocumentStatus
from app.infrastructure.ai.embeddings import get_embedding_service
from app.infrastructure.database.models import Document, DocumentPage
from app.infrastructure.database.session import AsyncSessionLocal
from app.infrastructure.storage.local import get_storage_service

logger = logging.getLogger(__name__)


async def extract_pdf_text(file_content: bytes) -> list[str]:
    """Extract text from a PDF file."""
    pages = []
    try:
        reader = PdfReader(io.BytesIO(file_content))
        for page in reader.pages:
            text = page.extract_text()
            pages.append(text if text else "")
    except Exception as e:
        logger.error(f"Failed to extract PDF text: {e}")
        raise
    return pages


async def process_document_task(document_id: UUID) -> None:
    """Background task to extract text and update document status."""
    storage_service = get_storage_service()

    async with AsyncSessionLocal() as session:
        # Fetch document
        doc_query = await session.execute(select(Document).where(Document.id == document_id))
        document = doc_query.scalar_one_or_none()

        if not document:
            logger.error(f"Document {document_id} not found for processing.")
            return

        try:
            # Mark processing
            document.status = DocumentStatus.PROCESSING
            await session.commit()

            # Retrieve file
            file_content = await storage_service.get_file(document.storage_key)

            extracted_pages = []
            if document.content_type == "application/pdf":
                extracted_pages = await extract_pdf_text(file_content)
            else:
                # Basic handling for images/unsupported text for MVP
                extracted_pages = ["(Text extraction not fully supported for this file type in MVP)"]

            # Save pages
            pages = []
            for index, page_text in enumerate(extracted_pages, start=1):
                page = DocumentPage(
                    document_id=document.id,
                    page_number=index,
                    text=page_text.strip(),
                    ocr_confidence=None,  # Not calculating for pypdf
                )
                session.add(page)
                pages.append(page)
                
            # Embed and index pages
            embedding_service = get_embedding_service()
            await index_document_pages(
                session=session,
                embedding_service=embedding_service,
                document_id=document.id,
                patient_id=document.patient_id,
                pages=pages
            )

            # Mark processed
            document.status = DocumentStatus.PROCESSED
            await session.commit()
            logger.info(f"Successfully processed document {document_id}")

        except Exception as e:
            logger.error(f"Error processing document {document_id}: {e}")
            document.status = DocumentStatus.FAILED
            await session.commit()
