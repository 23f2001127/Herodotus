# Security and Compliance

Herodotus handles sensitive health information. The MVP will be designed with HIPAA-aligned safeguards even before formal compliance certification.

## Security Principles

- Least privilege for users, services, database roles, and object storage policies.
- Patient-scoped authorization at repository and API layers.
- Auditable access to clinical records.
- Encryption in transit and at rest.
- Source attribution for AI outputs.
- No diagnosis or prescription generation.

## Authentication

- JWT access tokens with short expiration.
- Refresh token rotation and revocation.
- Password hashing with Argon2id.
- Server-side refresh-token rotation using hashed opaque tokens.
- Optional MFA-ready schema.
- Rate limits on login, registration, upload, and chat endpoints.

## Authorization

Roles:

- `patient`: own records, own documents, own intake conversations
- `doctor`: records for patients with active access grants
- `admin`: user and operational management with audited clinical access

Authorization must be enforced in backend dependencies and repository filters. Frontend hiding is not a security boundary.

## Audit Logging

Audit logs are required for:

- Login and logout
- Failed login attempts
- Document upload, view, download, delete
- Clinical profile view
- Doctor summary view
- Copilot chat
- Medication safety checks
- Access grant and revocation
- Admin actions

Audit entries must include actor, patient scope, resource, action, timestamp, IP, user agent, and metadata.

## Data Protection

- TLS for all deployed traffic.
- PostgreSQL volume encryption at infrastructure layer.
- Object storage server-side encryption.
- Secure object keys, never user-controlled paths.
- File checksum verification.
- Malware scanning hook in the ingestion pipeline.
- Signed URLs only when direct downloads are required.

## AI Safety

AI responses must:

- Use patient-scoped retrieval.
- Return citations for clinical claims.
- State when evidence is missing.
- Label AI-generated insights clearly.
- Avoid diagnosis, prescription, or emergency-care replacement.
- Include clinician-review language where relevant.

AI responses must not:

- Invent lab values, dates, medications, diagnoses, or procedures.
- Use one patient's data in another patient's context.
- Persist chain-of-thought or hidden reasoning.

## Input Validation

- Validate all JSON with Pydantic.
- Restrict file types to PDF, PNG, JPG, JPEG.
- Enforce max file size.
- Normalize MIME type detection server-side.
- Sanitize extracted text before display.
- Use parameterized SQL through SQLAlchemy.

## Secrets

Secrets are never committed. Required environment variables will be documented in `.env.example` during implementation.

Expected secret classes:

- JWT signing secret
- Database credentials
- Object storage credentials
- LLM provider API keys
- OCR provider API keys
- Encryption keys

## Compliance Gaps for MVP

Before production with real patient data, the following are required:

- Business Associate Agreements with infrastructure and AI vendors where applicable.
- Formal risk assessment.
- Incident response plan.
- Data processing agreements.
- Backup and restore validation.
- Retention policy approval.
- Penetration testing.
- Privacy policy and terms reviewed by counsel.
