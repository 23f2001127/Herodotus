# Phase 1 Decisions

This document captures the primary architecture decisions for the MVP.

## ADR-001: Use FastAPI for Backend

Decision: Use FastAPI with Pydantic and SQLAlchemy.

Reasoning: FastAPI gives strong request validation, OpenAPI generation, async support, and a Python-native path for AI and document-processing libraries.

## ADR-002: Use PostgreSQL with pgvector

Decision: Use PostgreSQL as the relational database and `pgvector` as the MVP vector store.

Reasoning: The product requires strong clinical data consistency and patient-scoped authorization. Keeping vectors in PostgreSQL simplifies transactions, backups, local development, and deployment. A dedicated vector database can be introduced later if scale requires it.

## ADR-003: Use S3-Compatible Object Storage

Decision: Store raw documents in S3-compatible object storage, with MinIO for local development.

Reasoning: Uploaded medical documents should not live in the application container or database. S3-compatible storage provides encryption, signed URLs, lifecycle policies, and a clean local-to-cloud path.

## ADR-004: Use Background Workers for Ingestion

Decision: Use Celery and Redis for background document ingestion, extraction, embeddings, insights, and graph generation.

Reasoning: OCR, parsing, embedding, and AI extraction can be slow or unreliable. Queue-backed workflows keep user-facing APIs responsive and make retries observable.

## ADR-005: Treat AI as a Bounded Service Layer

Decision: Put AI prompts, retrieval, tool calls, and safety checks behind application services and provider abstractions.

Reasoning: Clinical software needs deterministic boundaries. Provider abstraction lets the MVP swap LLM, OCR, or embedding vendors without rewriting product logic.

## ADR-006: Enforce Source Traceability

Decision: Every extracted clinical fact must be tied to a `clinical_source_refs` row when it comes from a document or AI extraction.

Reasoning: Doctors need provenance. Traceability also supports audit, debugging, hallucination prevention, and patient correction workflows.

## ADR-007: Build Doctor and Patient UI in One React App

Decision: Use one React app with role-aware routes.

Reasoning: This keeps the MVP compact while preserving route-level separation for patient, doctor, and admin workflows.

