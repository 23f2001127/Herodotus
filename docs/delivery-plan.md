# Delivery Plan

This plan breaks the MVP into approval-gated phases. Each phase should include implementation, tests, and documentation updates.

## Phase 1: Architecture and Planning

Deliverables:

- Architecture diagrams
- Proposed folder structure
- Database schema plan
- API contracts
- Security model
- Delivery roadmap

Exit criteria:

- Architecture is documented.
- Technology choices are fixed for MVP.
- Implementation boundaries are clear.

## Phase 2: Database and Backend

Deliverables:

- FastAPI backend scaffold
- SQLAlchemy models
- Alembic migrations
- PostgreSQL and pgvector setup
- Repository pattern
- Health check endpoint
- Backend test harness

Tests:

- Migration upgrade test
- Model relationship tests
- Health endpoint test

## Phase 3: Authentication

Deliverables:

- Registration and login
- JWT access tokens
- Refresh token rotation
- Role-based access dependencies
- Password hashing
- Audit logging foundation

Tests:

- Registration, login, refresh, logout
- Role authorization
- Patient scoping
- Audit log creation

## Phase 4: Document Ingestion

Deliverables:

- Secure multi-file upload
- Object storage integration
- Document status model
- Background processing queue
- PDF and image text extraction adapters
- Source reference capture

Tests:

- Upload validation
- Storage key safety
- Processing status transitions
- Parser adapter tests

## Phase 5: RAG Pipeline

Deliverables:

- Document chunking
- Embedding abstraction
- pgvector indexing
- Semantic retrieval
- Citation retrieval
- Grounded answer generator

Tests:

- Chunking determinism
- Embedding persistence
- Retrieval patient isolation
- Citation response shape
- No-evidence refusal behavior

## Phase 6: Patient Chatbot

Deliverables:

- Intake conversation state machine
- Adaptive question generation
- Structured profile updates
- Missing-information tracking
- Conversation history UI

Tests:

- Conversation state transitions
- Profile update validation
- Guardrail tests
- Patient authorization tests

## Phase 7: Doctor Dashboard

Deliverables:

- Doctor patient list
- Patient overview
- Timeline
- Medication history
- Lab trends
- Document explorer
- Conversation history

Tests:

- Doctor access control
- Chart data transformation
- Timeline ordering
- UI component tests

## Phase 8: Clinical Copilot

Deliverables:

- Doctor-facing RAG chat
- Streaming responses
- Cited answers
- Table and chart response modes
- Missing information analysis

Tests:

- Patient-scoped retrieval
- Citation enforcement
- Unsupported question refusal
- Streaming contract tests

## Phase 9: Knowledge Graph

Deliverables:

- Graph node generation
- Relationship extraction
- Evidence-backed edges
- Interactive graph visualization
- Graph filtering

Tests:

- Node deduplication
- Edge source attribution
- Patient isolation
- Graph API contract

## Phase 10: Deployment and Testing

Deliverables:

- Docker Compose
- Production Dockerfiles
- Environment templates
- CI workflow
- Observability hooks
- Deployment documentation
- Security checklist

Tests:

- Full-stack smoke test
- API integration suite
- Frontend build
- Container health checks
- Security regression checks

## Definition of Done

Every implementation phase must include:

- Working code
- Tests run locally
- Documentation update
- Clear migration path
- Security review for touched surfaces
- No unrelated workspace churn

