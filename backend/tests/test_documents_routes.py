"""API contract tests for document routes."""

from datetime import UTC, datetime
from uuid import uuid4

from fastapi import status
from fastapi.testclient import TestClient

from app.api.dependencies import authorize_patient_access, get_current_user
from app.domain.enums import DocumentStatus, DocumentType, UserRole, UserStatus
from app.infrastructure.database.models import Document, User
from app.main import create_app

PATIENT_ID = uuid4()
USER_ID = uuid4()
DOC_ID = uuid4()


async def mock_get_current_user():
    return User(id=USER_ID, email="patient@example.com", password_hash="dummy", role=UserRole.PATIENT, status=UserStatus.ACTIVE)


async def mock_authorize_patient_access():
    return PATIENT_ID


async def mock_ingest_document(*args, **kwargs):
    return Document(
        id=DOC_ID,
        patient_id=PATIENT_ID,
        uploaded_by_user_id=USER_ID,
        document_type=DocumentType.OTHER,
        original_filename="test.pdf",
        content_type="application/pdf",
        storage_key="dummy_key",
        sha256_hash="dummy_hash",
        status=DocumentStatus.UPLOADED,
        created_at=datetime.now(UTC)
    )

def test_upload_document_success() -> None:
    app = create_app()
    app.dependency_overrides[get_current_user] = mock_get_current_user
    app.dependency_overrides[authorize_patient_access] = mock_authorize_patient_access
    
    # We must patch the application logic or session since we don't have DB in these unit tests
    from unittest.mock import patch
    with patch("app.api.v1.routes.documents.ingest_document", side_effect=mock_ingest_document):
        client = TestClient(app)
        
        # Test file upload
        files = {"file": ("test.pdf", b"dummy content", "application/pdf")}
        response = client.post(f"/api/v1/patients/{PATIENT_ID}/documents", files=files)
        
        assert response.status_code == status.HTTP_201_CREATED
        body = response.json()
        assert body["id"] == str(DOC_ID)
        assert body["original_filename"] == "test.pdf"
        assert body["status"] == DocumentStatus.UPLOADED.value

def test_upload_document_unsupported_type() -> None:
    app = create_app()
    app.dependency_overrides[get_current_user] = mock_get_current_user
    app.dependency_overrides[authorize_patient_access] = mock_authorize_patient_access
    
    client = TestClient(app)
    
    # Test invalid file type
    files = {"file": ("test.txt", b"dummy content", "text/plain")}
    response = client.post(f"/api/v1/patients/{PATIENT_ID}/documents", files=files)
    
    assert response.status_code == status.HTTP_415_UNSUPPORTED_MEDIA_TYPE

def test_list_documents() -> None:
    app = create_app()
    app.dependency_overrides[get_current_user] = mock_get_current_user
    app.dependency_overrides[authorize_patient_access] = mock_authorize_patient_access

    from unittest.mock import AsyncMock, MagicMock

    mock_session = AsyncMock()
    mock_session.scalar.return_value = 1
    mock_result = MagicMock()
    doc = Document(
        id=DOC_ID,
        patient_id=PATIENT_ID,
        uploaded_by_user_id=USER_ID,
        document_type=DocumentType.OTHER,
        original_filename="test.pdf",
        content_type="application/pdf",
        storage_key="dummy_key",
        sha256_hash="dummy_hash",
        status=DocumentStatus.UPLOADED,
        created_at=datetime.now(UTC)
    )
    mock_result.scalars.return_value.all.return_value = [doc]
    mock_session.execute.return_value = mock_result
    
    from app.infrastructure.database.session import get_session
    app.dependency_overrides[get_session] = lambda: mock_session

    client = TestClient(app)
    response = client.get(f"/api/v1/patients/{PATIENT_ID}/documents")
    
    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert body["total"] == 1
    assert len(body["items"]) == 1
    assert body["items"][0]["id"] == str(DOC_ID)

