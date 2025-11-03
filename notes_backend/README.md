# Notes Backend (FastAPI)

FastAPI backend for a simple Notes management API with SQLite persistence.

- Endpoints:
  - POST /notes
  - GET /notes?page=1&page_size=10
  - GET /notes/{id}
  - PUT /notes/{id}
  - DELETE /notes/{id}
  - POST /notes/seed (seed demo data if DB is empty)
- OpenAPI docs: /docs
- Health: GET /

Database is a local SQLite file under notes_backend/data/notes.db by default (override with DATABASE_URL env if needed).

Run (example):
- uvicorn src.api.main:app --host 0.0.0.0 --port 3001

```sh
# Seed demo:
curl -X POST http://localhost:3001/notes/seed
```
