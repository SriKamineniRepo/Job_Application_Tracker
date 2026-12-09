# Job Application Tracker (FastAPI + React)

A small full-stack CRUD app: create, view, edit, search, filter and delete job applications.

- **Backend:** Python, FastAPI, SQLAlchemy 2, Pydantic v2, pytest
- **Frontend:** React 19 + Vite
- **Database:** SQLite by default (no setup), PostgreSQL through Docker

```
jobtracker/
  backend/    FastAPI app (app/), tests (tests/), Dockerfile
  frontend/   React + Vite app (src/)
  docker-compose.yml   PostgreSQL + backend
```

## Run it (SQLite, easiest)

You need Python 3.11+ and Node 20+.

**Terminal 1: backend**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000
```
API docs (Swagger UI): http://localhost:8000/docs

**Terminal 2: frontend**
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. The Vite dev server forwards `/api` requests to port 8000.

## Run with PostgreSQL

```bash
docker compose up --build        # starts PostgreSQL and the API on :8000
cd frontend && npm install && npm run dev
```
Or point the backend at any PostgreSQL server:
```bash
export DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/jobtracker
```

## Run the tests

```bash
cd backend
pytest
```
The tests use an in-memory SQLite database, so they don't touch your data.

## API

| Method | Path | What it does |
|---|---|---|
| POST | `/api/applications` | Create (201) |
| GET | `/api/applications?status=&q=&skip=&limit=` | List, filter by status, search company/role/location |
| GET | `/api/applications/{id}` | Read one (404 if missing) |
| PUT | `/api/applications/{id}` | Replace all fields |
| PATCH | `/api/applications/{id}` | Update only the fields you send |
| DELETE | `/api/applications/{id}` | Delete (204) |
| GET | `/api/health` | Health check |

Fields: `company` and `role` (required), `location`, `status` (Wishlist, Applied, Interview, Offer, Rejected), `applied_date`, `job_url`, `notes`.

## Ideas to extend it (good for interviews)

1. **Alembic migrations** instead of `create_all` on startup.
2. **Authentication** (JWT login, each user sees only their own rows).
3. **Pagination** in the UI using the `skip` and `limit` parameters.
4. **Frontend tests** with Vitest and React Testing Library.
5. **CI** with GitHub Actions: run `pytest` and `npm run build` on every push.
6. **Deploy** the API and frontend to Azure App Service or AWS.
