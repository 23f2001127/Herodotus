# Herodotus Clinical Copilot

Herodotus is the backend for a clinical copilot. It is meant to turn a patient's scattered medical records and intake conversations into organised, source-cited context that a doctor can review. It does not diagnose, prescribe or replace clinical judgment.

> **Work in progress.** Do not use it with real patient data. All patient records used during development are synthetic: they were written by a language model, using a script that is still in the commit history. They describe no real person.

## Status

| Phase | Scope | State |
| --- | --- | --- |
| 1 | Architecture and planning | Done |
| 2 | Database and backend foundation | Written, but the first migration needs a fix |
| 3 | Login, token refresh and role-based access | Working, with one access gap listed below |
| 4 | Document upload and PDF text extraction | Upload works, processing stops at the indexing step |
| 5 | Search over records, with cited answers | Written, not yet working on a real database |
| 6 | Patient intake chatbot | Written, not yet working on a real database |
| 7 | Doctor dashboard | Read-only API started, no interface |
| 8–10 | Clinical copilot, knowledge graph, deployment | Not started |

There is no front end yet.

## How it is designed to work

1. A patient uploads a PDF. The file is stored and its text is extracted page by page.
2. The text is split into chunks of 500 tokens, and each chunk is stored with an embedding.
3. A question retrieves the closest chunks for that patient only.
4. The model is told to answer from those chunks alone, cite them, and say when the records don't contain the answer.
5. The intake chatbot uses the same search to ask follow-up questions.

## Tech stack

| Area | Technology |
| --- | --- |
| API | Python, FastAPI, Pydantic |
| Database | PostgreSQL with pgvector, SQLAlchemy 2, Alembic |
| Login | JWT access tokens, rotating refresh tokens, Argon2 password hashing |
| AI | OpenAI `text-embedding-3-small` and `gpt-4o-mini` |
| Documents | pypdf, local file storage |

## Run the tests

You need Python 3.11 or newer. The tests use stand-ins for the database and OpenAI, so they need neither.

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -e ".[dev]"
pytest
```

To browse the API, start the server and open http://localhost:8000/docs:

```bash
uvicorn app.main:app --reload
```

The endpoints that store data need PostgreSQL, and setting that up is blocked by the first issue below.

## Known issues

Found by running the API against a real PostgreSQL database. The unit tests don't catch them.

- **Migration:** `alembic upgrade head` fails on an empty database because the enum types are created twice.
- **Admin sign-up:** anyone can register with the `admin` role, and admins can open every patient's records.
- **Search:** the custom `Vector` column type can't save embeddings or run the similarity search, so uploaded documents don't finish processing.
- **Intake chatbot:** opening a conversation fails while loading its messages, and sending a message fails at the search step.
- **OpenAI key:** the mock replies meant for running without a key don't work with the current `openai` package.

Images can be uploaded, but their text is not read. Nothing fills in the diagnoses, medications, visits and lab results behind the doctor endpoints yet, and there is no endpoint for giving a doctor access to a patient.

## Project layout

| Path | Contents |
| --- | --- |
| `backend/app/api/` | Endpoints and access checks |
| `backend/app/application/` | Login, documents, search, intake and doctor logic |
| `backend/app/infrastructure/` | Database models, AI clients and file storage |
| `backend/alembic/` | Database migrations |
| `backend/tests/` | Unit tests |
| `infra/` | Docker Compose file for local services |
| `docs/` | Design documents and notes for each phase |

## Documentation

- [Architecture](docs/architecture.md)
- [Database design](docs/database-design.md)
- [API contracts](docs/api-contracts.md)
- [Security and compliance](docs/security-compliance.md)
- [Delivery plan](docs/delivery-plan.md)
- Phase notes: [2](docs/phase-2-backend.md), [3](docs/phase-3-authentication.md), [4](docs/phase-4-document-ingestion.md), [5](docs/phase-5-rag-pipeline.md), [6](docs/phase-6-patient-chatbot.md)

The design documents describe the full plan, so they cover parts that are not built yet.
