# API Contracts

The backend will expose versioned REST APIs under `/api/v1`. Chat endpoints may use Server-Sent Events for streaming responses.

## Authentication

### POST `/auth/register`

Creates a patient, doctor, or admin account. Doctor accounts remain unverified until approved.

Request:

```json
{
  "email": "patient@example.com",
  "password": "strong-password",
  "role": "patient"
}
```

Response:

```json
{
  "access_token": "jwt",
  "refresh_token": "opaque-token",
  "token_type": "bearer",
  "expires_in_seconds": 900,
  "user": {
    "user_id": "uuid",
    "email": "patient@example.com",
    "role": "patient",
    "status": "active"
  }
}
```

### POST `/auth/login`

Returns access and refresh tokens using the same response shape as registration.

### POST `/auth/refresh`

Rotates refresh token and returns a new access and refresh token pair.

### POST `/auth/logout`

Revokes the provided refresh token.

## Patient APIs

### GET `/patients/me`

Returns the authenticated patient's profile, completeness score, key diagnoses, medications, allergies, and recent labs.

### PATCH `/patients/me`

Updates patient demographics and profile fields.

### GET `/patients/{patient_id}/timeline`

Returns a normalized clinical timeline. Doctors require active access to the patient.

## Document APIs

### POST `/documents`

Uploads one or more documents. Supported file types: PDF, PNG, JPG, JPEG.

Request: multipart form data with `files[]` and optional `document_type`.

Response:

```json
{
  "documents": [
    {
      "id": "uuid",
      "filename": "lab-report.pdf",
      "status": "uploaded"
    }
  ]
}
```

### GET `/documents`

Lists documents visible to the current user.

### GET `/documents/{document_id}`

Returns document metadata, processing status, extracted entities, and source references.

### POST `/documents/{document_id}/reprocess`

Queues document parsing, extraction, chunking, and embedding.

## Clinical Data APIs

### GET `/patients/{patient_id}/diagnoses`

Returns source-backed diagnoses.

### GET `/patients/{patient_id}/medications`

Returns active and historical medications.

### GET `/patients/{patient_id}/labs`

Returns lab results filtered by test name and date range.

Query parameters:

- `test_name`
- `from`
- `to`

### GET `/patients/{patient_id}/vitals`

Returns vital sign trends.

## Intake Conversation APIs

### POST `/patients/{patient_id}/intake/conversations`

Starts or resumes an intake conversation.

### POST `/conversations/{conversation_id}/messages`

Adds a patient response and returns the next adaptive question.

Response:

```json
{
  "message_id": "uuid",
  "assistant_message": "How often do you monitor blood sugar?",
  "updated_profile_fields": [
    "diabetes_monitoring_frequency"
  ],
  "missing_information": [
    "recent_hba1c_date"
  ]
}
```

## Doctor Dashboard APIs

### GET `/doctor/patients`

Returns patients accessible to the authenticated doctor.

### GET `/doctor/patients/{patient_id}/overview`

Returns summary, risk alerts, recent changes, timeline highlights, medication history, and lab trend metadata.

### GET `/doctor/patients/{patient_id}/summary`

Returns a doctor-ready source-cited clinical summary.

### GET `/doctor/patients/{patient_id}/analytics/labs`

Returns chart-ready lab trend series.

### GET `/doctor/patients/{patient_id}/graph`

Returns graph nodes and edges for interactive visualization.

## Clinical Copilot APIs

### POST `/doctor/patients/{patient_id}/copilot/chat`

Answers doctor questions using patient-scoped RAG.

Request:

```json
{
  "message": "Show all abnormal HbA1c results and summarize the trend."
}
```

Response:

```json
{
  "answer": "The available HbA1c records show...",
  "citations": [
    {
      "document_id": "uuid",
      "document_name": "lab-report.pdf",
      "page_number": 2,
      "chunk_id": "uuid"
    }
  ],
  "confidence": "medium",
  "limitations": [
    "No HbA1c records were found after 2025-09-01."
  ]
}
```

### POST `/doctor/patients/{patient_id}/copilot/stream`

Streams the same response shape using Server-Sent Events.

## Medication Safety APIs

### POST `/doctor/patients/{patient_id}/medication-safety/check`

Checks a proposed medication against known medications, allergies, contraindications, duplicate therapies, and interactions.

Request:

```json
{
  "medication_name": "example",
  "dose": "10 mg",
  "frequency": "daily"
}
```

Response:

```json
{
  "risk_level": "moderate",
  "warnings": [
    {
      "type": "interaction",
      "message": "Potential interaction with an existing medication.",
      "evidence": []
    }
  ],
  "reasoning": "This is a safety-support result and requires clinician review."
}
```

## Error Format

All errors use a consistent response:

```json
{
  "error": {
    "code": "forbidden",
    "message": "You do not have access to this patient.",
    "details": {}
  }
}
```

## Access Rules

- Patients can access only their own records.
- Doctors can access records only through active `patient_doctor_access`.
- Admins can perform operational actions but clinical record access must be audited.
- Every patient-scoped query must apply patient authorization before data access.
