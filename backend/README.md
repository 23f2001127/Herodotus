# Backend

The backend is a FastAPI service that owns authentication, patient-scoped clinical data, document metadata, retrieval indexes, audit logging, and health checks.

## Local Development

Install dependencies:

```powershell
.\venv\Scripts\python.exe -m pip install -e .[dev]
```

Run the API:

```powershell
uvicorn app.main:app --reload
```

Run tests:

```powershell
pytest
```

## Database

The MVP uses PostgreSQL with the `pgvector` extension. Alembic migrations live in `backend/alembic`.

