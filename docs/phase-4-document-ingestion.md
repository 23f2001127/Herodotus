# Phase 4 Document Ingestion

Phase 4 introduces the foundation for document ingestion, enabling patients to upload their medical records for processing. The system stores the files, creates tracking records, and queues background jobs to extract text.

## Delivered Scope

- Document ingestion endpoint: `POST /api/v1/patients/{patient_id}/documents`
- Document list endpoint: `GET /api/v1/patients/{patient_id}/documents`
- Local filesystem implementation of the `ObjectStorageService` protocol.
- Background worker `process_document_task` for async text extraction using `pypdf`.
- Document schema tracking file metadata and status (`UPLOADED`, `PROCESSING`, `PROCESSED`, `FAILED`).
- Security validation to ensure users only access their own documents (via `authorize_patient_access`).

## Upload Workflow

1. Patient uploads a file (PDF, PNG, JPG).
2. The endpoint hashes the file, assigns a secure storage key, and streams it to local storage.
3. A `Document` database record is created with `status="uploaded"`.
4. A FastAPI background task is dispatched to process the file.
5. The worker updates the status to `processing`.
6. For PDFs, the worker extracts text and saves it as `DocumentPage` records.
7. The status is marked as `processed` (or `failed` upon error).

## Security Notes

- Storage paths use UUIDs to segregate patient data.
- The `authorize_patient_access` dependency blocks unauthorized attempts to read or upload documents to another patient's profile.
- Allowed file types are currently restricted to common image formats and PDF to prevent executable injection.
- Object storage is currently configured to use local disk (`storage_dir` setting) for MVP portability, but the `ObjectStorageService` protocol can be easily swapped for AWS S3.

## Intentional Deferrals

- Image OCR is deferred in the MVP, handling only PDF text extraction for now.
- File sizes are not currently capped at the application level (expected to be handled by the reverse proxy in production).
- Storage encryption at rest should be handled by the underlying infrastructure (e.g. S3 KMS) in a true production environment.
- Deletion API routes are deferred until necessary for storage cleanup logic.
