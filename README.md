# Herodotus Clinical Copilot

Herodotus is a full-stack AI clinical copilot platform for turning patient medical records, intake conversations, and longitudinal health data into doctor-ready clinical context. The product is designed to assist patients and clinicians with organization, retrieval, summarization, visualization, and safety checks. It does not diagnose, prescribe, or replace clinical judgment.

## Phase Status

Current phase: Phase 3, authentication and authorization.

This repository will be built in controlled phases:

1. Architecture and planning
2. Database and backend foundation
3. Authentication and authorization
4. Document ingestion
5. RAG pipeline
6. Patient intake chatbot
7. Doctor dashboard
8. Clinical copilot
9. Knowledge graph
10. Deployment and testing hardening

## Architecture Decisions

The MVP will use:

- Backend: Python, FastAPI, SQLAlchemy 2, Alembic, Pydantic, Celery, Redis
- Frontend: React, TypeScript, Vite, TanStack Query, React Router, Recharts, Cytoscape.js
- Database: PostgreSQL with `pgvector` for vector search
- Object storage: S3-compatible storage, with MinIO for local development
- AI layer: provider-abstracted LLM and embedding clients
- OCR and parsing: pluggable local and cloud adapters
- Deployment: Docker Compose for local and MVP deployment, Kubernetes-ready service boundaries

## Documentation

- [Architecture](docs/architecture.md)
- [Database Design](docs/database-design.md)
- [API Contracts](docs/api-contracts.md)
- [Security and Compliance](docs/security-compliance.md)
- [Delivery Plan](docs/delivery-plan.md)
- [Phase 2 Backend Foundation](docs/phase-2-backend.md)
- [Phase 3 Authentication](docs/phase-3-authentication.md)

## Product Guardrails

Herodotus must:

- Cite source documents for AI-generated clinical answers.
- Clearly label AI-generated insights.
- Avoid unsupported medical claims.
- Refuse to diagnose, prescribe, or replace a doctor.
- Maintain traceability from extracted clinical fields to source documents.
- Apply role-based access control across every protected endpoint.
