# Phase 2 Backend Foundation

Phase 2 establishes the backend service foundation for later authentication, ingestion, RAG, and dashboard work.

## Delivered Scope

- FastAPI backend scaffold.
- Environment-backed configuration.
- Health endpoint at `/api/v1/health`.
- SQLAlchemy declarative models for the MVP schema.
- Alembic migration for PostgreSQL and `pgvector`.
- Repository base classes.
- Dockerfile for the API.
- Docker Compose stack with PostgreSQL, Redis, MinIO, and API.
- Backend tests for health and metadata registration.

## Intentional Deferrals

- Authentication implementation is Phase 3.
- Document upload and object storage adapters are Phase 4.
- RAG retrieval and embedding clients are Phase 5.
- Celery worker implementation is Phase 4 and Phase 5.

## Local Commands

Install backend dependencies:

```powershell
.\venv\Scripts\python.exe -m pip install -e .\backend[dev]
```

Run tests:

```powershell
Set-Location backend
pytest
```

Run local infrastructure:

```powershell
docker compose -f infra/docker-compose.yml up --build
```

Run migrations:

```powershell
Set-Location backend
alembic upgrade head
```

