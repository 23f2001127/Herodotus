# Architecture

This document defines the Phase 1 target architecture for the Herodotus clinical copilot MVP. Later phases should implement against these boundaries unless a documented architecture decision record supersedes them.

## System Context

```mermaid
flowchart LR
    Patient[Patient] --> Web[React Web App]
    Doctor[Doctor] --> Web
    Admin[Admin] --> Web
    Web --> API[FastAPI Backend]
    API --> DB[(PostgreSQL + pgvector)]
    API --> ObjectStore[(S3 or MinIO)]
    API --> Redis[(Redis)]
    API --> Workers[Celery Workers]
    Workers --> OCR[OCR and Document Parsers]
    Workers --> AI[LLM and Embedding Providers]
    Workers --> DB
    Workers --> ObjectStore
```

## Backend Architecture

The backend will follow clean architecture with explicit boundaries:

- `api`: FastAPI routers, request validation, response models, dependency wiring
- `application`: use cases, orchestration, transaction boundaries
- `domain`: clinical entities, policies, value objects, business rules
- `infrastructure`: database repositories, object storage, OCR, LLM, embeddings, queue adapters
- `workers`: asynchronous ingestion, extraction, embedding, insight, and notification jobs
- `tests`: unit, integration, API, and safety tests

The backend will expose REST APIs for deterministic application flows and streaming endpoints for chat experiences.

## Frontend Architecture

The frontend will be a role-aware React application:

- Patient workspace: uploads, profile, timeline, intake chat, summaries
- Doctor workspace: patient overview, clinical summary, timelines, charts, graph, copilot
- Admin workspace: user management, audit review, system health

Frontend modules will be organized by feature, not by technical file type, while shared primitives remain centralized.

## Proposed Folder Structure

```text
Herodotus/
  backend/
    app/
      api/
      application/
      domain/
      infrastructure/
      workers/
      core/
    alembic/
    tests/
    pyproject.toml
    Dockerfile
  frontend/
    src/
      app/
      features/
      components/
      routes/
      services/
      styles/
      tests/
    package.json
    Dockerfile
  infra/
    docker-compose.yml
    postgres/
    nginx/
    minio/
  docs/
    architecture.md
    api-contracts.md
    database-design.md
    security-compliance.md
    delivery-plan.md
  .env.example
```

## AI Pipeline

```mermaid
flowchart TD
    Upload[Document Uploaded] --> Persist[Store Original File]
    Persist --> Parse[Parse Text and Metadata]
    Parse --> OCR[OCR if Needed]
    OCR --> Extract[Clinical Entity Extraction]
    Extract --> Normalize[Normalize Structured Data]
    Normalize --> Trace[Attach Source Traceability]
    Trace --> Chunk[Chunk Document Text]
    Chunk --> Embed[Create Embeddings]
    Embed --> Index[Store Vectors in pgvector]
    Trace --> Insights[Generate AI Insights]
    Index --> RAG[RAG Answers with Citations]
```

## RAG Design

RAG will use PostgreSQL with `pgvector` for MVP simplicity and transactional consistency. Each answer must be grounded in retrieved chunks and return citations that identify document, page, section, and character offsets when available.

Retrieval strategy:

- Semantic search over document chunks.
- Metadata filters by patient, document type, date range, and source.
- Optional hybrid search using PostgreSQL full-text search.
- Reranking abstraction for later provider-specific ranking.

Generation strategy:

- Constrained prompts that require source-backed answers.
- Refusal when retrieval confidence is insufficient.
- Structured response containing answer text, citations, confidence, and limitations.

## Agentic Workflows

Agentic behavior will be bounded and auditable. Agents may ask questions, extract fields, call retrieval tools, create draft summaries, and update patient profile records. Agents may not diagnose, prescribe, or write irreversible clinical facts without source attribution or user confirmation.

Key agents:

- Patient intake assistant
- Document extraction assistant
- Doctor clinical copilot
- Insight generation assistant
- Medication safety assistant

## Core Domain Modules

- Identity and access
- Patient profiles
- Doctor panels
- Document ingestion
- Clinical extraction
- RAG retrieval and citations
- Intake conversations
- Clinical summaries
- Lab and vital trends
- Medication safety
- Knowledge graph
- Audit and compliance

## Non-Functional Requirements

- API p95 latency under 500 ms for non-AI reads.
- Chat first token under 5 seconds for warm paths.
- Background ingestion status visible to users.
- Every sensitive action audited.
- All protected queries scoped by role and patient access.
- Database migrations are required for every schema change.
- CI must run linting, type checks, unit tests, and migration checks.

