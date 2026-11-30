# Nexus Analytics

Multi-source business intelligence platform. The long-term product connects
PostgreSQL, MySQL, MongoDB, Excel, and CSV sources, prepares governed datasets,
and answers business questions with traceable results.

**Current status: Phase 1 foundation, partially verified.** The backend API,
domain models, initial migration, local authentication, job records, and a
Next.js foundation UI are implemented. Docker-backed infrastructure, Redis/Celery
worker execution, and hosted authentication are not yet verified. See
[Verified status](#verified-status) and [Known limitations](#known-limitations).

## Stack

| Area | Technology |
| --- | --- |
| API | Python 3.13, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic |
| Background work | Celery with Redis broker (worker integration not yet verified) |
| Control-plane database | PostgreSQL 16 (SQLite used for automated tests and migration verification) |
| Frontend | Next.js 16 App Router, React 19, TypeScript, Tailwind CSS 4, TanStack Query, Zod |
| Object storage | MinIO (compose service prepared; not yet exercised) |

## Repository layout

```
backend/app/
  api/          Middleware, dependencies, versioned routers and endpoints
  core/         Settings, database, logging, errors, security
  modules/      Domain modules (organizations, workspaces, connections, ingestion, governance)
  workers/      Celery application and task entry points
backend/tests/  Unit, integration, and tenant-security tests
migrations/     Alembic environment and versioned migrations
frontend/
  app/          App Router layout, overview page, error/loading/not-found states
  components/   Shared UI primitives and layout
  features/     Feature-specific components and hooks
  services/     Typed API client
  tests/        Vitest tests
context/        Product, architecture, design, rules, task, and memory documents
```

## Local setup

### Prerequisites

- Python 3.13
- Node.js 24+ and npm 11+
- Docker Desktop (required for PostgreSQL, Redis, and MinIO)

### Backend

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
docker compose up -d
python -m alembic upgrade head
python -m uvicorn app.main:app --app-dir backend --reload --port 8000
```

Health endpoints:

- `http://localhost:8000/health/live`
- `http://localhost:8000/health/ready` (requires a reachable database)

API documentation is available at `http://localhost:8000/docs` in development.

### Frontend

```powershell
cd frontend
npm install
Copy-Item .env.example .env.local
npm run dev
```

Open `http://localhost:3000`. The health indicator calls the backend; start the
API first.

### Development token and seed workspace

The current authentication provider is a provisional local JWT verifier for
development. It is not a production identity system.

```powershell
python -m app.cli seed-dev
python -m app.cli issue-token --user-id local-dev-user
python -m app.cli enqueue-debug --workspace-id <workspace-id> --execute
```

`seed-dev` creates an organization, workspace, and owner membership, then prints
a bearer token. CLI commands refuse to run when `ENVIRONMENT=production`.

### No-Docker fallback

Automated tests use SQLite. To exercise the API without Docker, point the app at
a local SQLite file before migrating and starting:

```powershell
$env:DATABASE_URL = "sqlite+pysqlite:///./dev.db"
python -m alembic upgrade head
python -m app.cli seed-dev
python -m uvicorn app.main:app --app-dir backend --reload --port 8000
```

This path is for development only and does not validate PostgreSQL behavior.

## Checks

Backend, from the repository root:

```powershell
python -m pytest
python -m ruff check backend migrations
python -m mypy
```

Frontend, from `frontend/`:

```powershell
npm run lint
npm run typecheck
npm run test
npm run build
```

### Verified status

Verified on 2026-11-30 in this workspace:

| Check | Result |
| --- | --- |
| Backend pytest | 32 passed (1 non-blocking Starlette/httpx deprecation warning) |
| Ruff | Pass |
| mypy | Pass, 38 source files |
| Alembic `upgrade head` | Pass against clean SQLite; PostgreSQL not run |
| Frontend Vitest | 7 passed |
| Frontend ESLint | Pass |
| TypeScript `tsc --noEmit` | Pass |
| Next.js production build | Pass (`/` and `/_not-found` prerendered) |
| Docker services | Not run; Docker daemon unavailable in this environment |
| Redis/Celery worker | Not run; requires Redis |

## API foundation

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health/live` | Process liveness |
| GET | `/health/ready` | Readiness including database check |
| GET | `/api/v1/workspaces` | List workspaces for the authenticated principal |
| POST | `/api/v1/workspaces` | Create an organization/workspace and owner membership |
| GET | `/api/v1/workspaces/{workspace_id}` | Read a workspace |
| GET | `/api/v1/members?workspace_id=...` | List workspace members |
| PATCH | `/api/v1/members/{member_id}/role` | Change a member role |

Errors use a stable envelope:

```json
{
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "Workspace was not found.",
    "request_id": "req-...",
    "retryable": false
  }
}
```

Roles are `owner`, `admin`, `analyst`, and `viewer`. Authorization is enforced
server-side; cross-tenant access is rejected and non-membership is reported as
not found to avoid leaking resource existence.

## Design and frontend conventions

- Colors and typography follow `context/Design.md` and are defined as
  Tailwind theme tokens in `frontend/app/globals.css` (Night Black, Moon
  White, Bioluminescent Blue; Space Grotesk headings, Inter body text).
- Shared primitives live in `frontend/components/ui`; feature-specific
  components and hooks live under `frontend/features`; app layout lives in
  `frontend/components/layout`.
- Remote state uses TanStack Query; API calls live in typed service modules
  (`frontend/services/api-client.ts`) and responses are validated at the
  boundary.
- Async surfaces have loading, empty, success, and recoverable error states.
  Unimplemented navigation items are labeled and disabled rather than implied
  to work.

## Security notes

- Development JWT secrets are placeholders. Production settings reject the
  default secret and enabled debug mode.
- Source credentials must be stored as secret references, never plaintext.
- Tenant checks belong in backend services, not the browser.
- Uploaded files and generated queries are not implemented yet; no ingestion or
  natural-language endpoint exists.
- Do not commit `.env` files, tokens, local databases, or generated artifacts.

## Known limitations

- Docker daemon was unavailable, so PostgreSQL/Redis/MinIO startup, backend
  connectivity, and the Celery worker were not verified.
- The initial migration and all backend tests ran against SQLite only.
- Hosted authentication (for example Clerk) is undecided; the frontend has no
  sign-in flow and stores no credentials.
- The frontend health check is unit-tested with stubbed responses; it has not
  been exercised in a browser against a live backend in this environment.
- No source connectors, ingestion, profiling, semantic layer, query engine, or
  AI analytics exist yet. Planned navigation items are labeled and disabled.
- The repository is not yet initialized as a git repository.

## Next milestone

M1 requires a running local stack with authenticated users, verified workspace
isolation, and operational API/worker infrastructure. After that, Phase 2 starts
with the first end-to-end slice: CSV and PostgreSQL ingestion, raw preservation,
Parquet publication, profiling, and relationship review.

See `context/Memory.md` for the current verified state and open decisions.
