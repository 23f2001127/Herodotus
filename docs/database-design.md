# Database Design

The MVP database will use PostgreSQL with the `pgvector` extension. The schema is normalized around identity, clinical records, source traceability, conversations, retrieval, and auditability.

## Entity Relationship Overview

```mermaid
erDiagram
    users ||--o| patients : owns
    users ||--o| doctors : owns
    patients ||--o{ documents : uploads
    patients ||--o{ diagnoses : has
    patients ||--o{ symptoms : reports
    patients ||--o{ medications : takes
    patients ||--o{ lab_results : has
    patients ||--o{ visits : attends
    patients ||--o{ conversations : has
    documents ||--o{ document_chunks : contains
    document_chunks ||--o{ embeddings : indexes
    documents ||--o{ clinical_source_refs : supports
    clinical_source_refs }o--|| diagnoses : traces
    clinical_source_refs }o--|| symptoms : traces
    clinical_source_refs }o--|| medications : traces
    clinical_source_refs }o--|| lab_results : traces
    conversations ||--o{ conversation_messages : contains
    patients ||--o{ graph_relationships : maps
    users ||--o{ audit_logs : causes
```

## Core Tables

### users

- `id` UUID primary key
- `email` unique, indexed
- `password_hash`
- `role` enum: `patient`, `doctor`, `admin`
- `status` enum: `active`, `disabled`, `pending_verification`
- `mfa_enabled`
- `created_at`, `updated_at`, `last_login_at`

### patients

- `id` UUID primary key
- `user_id` foreign key to `users`
- `date_of_birth`
- `sex_at_birth`
- `phone`
- `emergency_contact_json`
- `profile_completeness_score`
- `created_at`, `updated_at`

### doctors

- `id` UUID primary key
- `user_id` foreign key to `users`
- `display_name`
- `license_number`
- `specialty`
- `organization`
- `verified_at`
- `created_at`, `updated_at`

### patient_doctor_access

- `id` UUID primary key
- `patient_id`
- `doctor_id`
- `access_level` enum: `read`, `collaborator`
- `granted_by_user_id`
- `expires_at`
- `revoked_at`
- `created_at`

### documents

- `id` UUID primary key
- `patient_id`
- `uploaded_by_user_id`
- `document_type` enum: `prescription`, `lab_report`, `imaging_report`, `discharge_summary`, `consultation_note`, `other`
- `original_filename`
- `content_type`
- `storage_key`
- `sha256_hash`
- `status` enum: `uploaded`, `processing`, `processed`, `failed`
- `processed_at`
- `created_at`, `updated_at`

### document_pages

- `id` UUID primary key
- `document_id`
- `page_number`
- `text`
- `ocr_confidence`
- `image_storage_key`
- `created_at`

### document_chunks

- `id` UUID primary key
- `document_id`
- `page_start`, `page_end`
- `chunk_index`
- `text`
- `token_count`
- `metadata_json`
- `created_at`

### embeddings

- `id` UUID primary key
- `chunk_id`
- `patient_id`
- `embedding_model`
- `embedding vector`
- `created_at`

Use an HNSW or IVFFlat index depending on final vector dimensions and dataset size.

## Clinical Tables

Clinical facts are source-backed and confidence-scored.

### diagnoses

- `id` UUID primary key
- `patient_id`
- `name`
- `code_system`
- `code`
- `status`
- `onset_date`
- `resolved_date`
- `confidence`
- `created_at`, `updated_at`

### symptoms

- `id` UUID primary key
- `patient_id`
- `name`
- `severity`
- `started_at`
- `ended_at`
- `status`
- `confidence`
- `created_at`, `updated_at`

### allergies

- `id` UUID primary key
- `patient_id`
- `substance`
- `reaction`
- `severity`
- `status`
- `confidence`
- `created_at`, `updated_at`

### medications

- `id` UUID primary key
- `patient_id`
- `name`
- `generic_name`
- `dose`
- `route`
- `frequency`
- `started_at`
- `ended_at`
- `status`
- `prescriber`
- `confidence`
- `created_at`, `updated_at`

### lab_results

- `id` UUID primary key
- `patient_id`
- `test_name`
- `loinc_code`
- `value_numeric`
- `value_text`
- `unit`
- `reference_range_low`
- `reference_range_high`
- `abnormal_flag`
- `collected_at`
- `reported_at`
- `confidence`
- `created_at`, `updated_at`

### vitals

- `id` UUID primary key
- `patient_id`
- `vital_type`
- `value_numeric`
- `unit`
- `measured_at`
- `source`
- `confidence`
- `created_at`, `updated_at`

### visits

- `id` UUID primary key
- `patient_id`
- `visit_type`
- `facility`
- `provider`
- `started_at`
- `ended_at`
- `reason`
- `summary`
- `created_at`, `updated_at`

### procedures

- `id` UUID primary key
- `patient_id`
- `name`
- `code_system`
- `code`
- `performed_at`
- `facility`
- `confidence`
- `created_at`, `updated_at`

### clinical_source_refs

- `id` UUID primary key
- `patient_id`
- `document_id`
- `document_page_id`
- `chunk_id`
- `entity_table`
- `entity_id`
- `quote`
- `page_number`
- `char_start`
- `char_end`
- `extraction_method`
- `confidence`
- `created_at`

This table provides traceability for extracted diagnoses, symptoms, medications, allergies, labs, vitals, visits, and procedures.

## Conversations

### conversations

- `id` UUID primary key
- `patient_id`
- `conversation_type` enum: `patient_intake`, `doctor_copilot`
- `created_by_user_id`
- `status`
- `summary`
- `created_at`, `updated_at`

### conversation_messages

- `id` UUID primary key
- `conversation_id`
- `sender_role` enum: `user`, `assistant`, `system`, `tool`
- `content`
- `structured_payload_json`
- `citations_json`
- `created_at`

## Knowledge Graph

### graph_nodes

- `id` UUID primary key
- `patient_id`
- `node_type` enum: `disease`, `symptom`, `medication`, `lab_finding`, `allergy`, `procedure`
- `label`
- `entity_table`
- `entity_id`
- `metadata_json`
- `created_at`, `updated_at`

### graph_relationships

- `id` UUID primary key
- `patient_id`
- `source_node_id`
- `target_node_id`
- `relationship_type` enum: `causes`, `associated_with`, `treated_by`, `observed_in`, `related_to`
- `confidence`
- `source_document_id`
- `reasoning`
- `created_at`, `updated_at`

## Safety, Operations, and Engagement

### medication_safety_checks

- `id` UUID primary key
- `patient_id`
- `doctor_id`
- `proposed_medication`
- `risk_level` enum: `low`, `moderate`, `high`, `critical`
- `warnings_json`
- `reasoning`
- `created_at`

### ai_insights

- `id` UUID primary key
- `patient_id`
- `insight_type`
- `title`
- `body`
- `severity`
- `evidence_json`
- `status`
- `created_at`, `updated_at`

### audit_logs

- `id` UUID primary key
- `actor_user_id`
- `patient_id`
- `action`
- `resource_type`
- `resource_id`
- `ip_address`
- `user_agent`
- `metadata_json`
- `created_at`

### appointments

- `id` UUID primary key
- `patient_id`
- `doctor_id`
- `scheduled_at`
- `status`
- `reason`
- `notes`
- `created_at`, `updated_at`

### notifications

- `id` UUID primary key
- `user_id`
- `type`
- `title`
- `body`
- `read_at`
- `created_at`

## Indexing Strategy

- Unique index on `users.email`.
- Composite indexes on all patient-scoped tables by `patient_id, created_at`.
- Composite index on `documents.patient_id, status`.
- Full-text index on `document_chunks.text`.
- Vector index on `embeddings.embedding`.
- Audit index on `audit_logs.actor_user_id, created_at`.
- Access-control index on `patient_doctor_access.patient_id, doctor_id`.

## Data Retention and Deletion

The MVP will support soft deletion for user-facing clinical records and hard deletion workflows for object storage cleanup. Audit logs remain immutable except where applicable privacy law requires redaction.

