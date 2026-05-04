# Story 1.1: Project Scaffolding & Development Environment

Status: ready-for-dev

## Story

As a **developer**,
I want a fully configured monorepo with backend, frontend, database, and dev tooling,
so that I can begin building features on a solid foundation.

## Acceptance Criteria

1. **AC1: Docker Compose PostgreSQL** — Running `docker-compose up -d` starts PostgreSQL 16 on port 5432 with a `jira2rally` database.
2. **AC2: Backend health** — `GET /health` returns `{"status": "ok"}` from FastAPI on port 8000.
3. **AC3: Database health** — `GET /health/db` returns `{"status": "ok"}` confirming live PostgreSQL connectivity.
4. **AC4: Alembic migrations** — Alembic is initialized with a migration script creating `migrations`, `migration_items`, and `id_mappings` tables matching the architecture schema.
5. **AC5: Structured logging** — structlog is configured with JSON output; all log entries are valid JSON to stdout.
6. **AC6: Frontend loads** — `npm run dev` serves the frontend on port 5173 with Ant Design ConfigProvider using Optum brand color `#FF612B` as primary.
7. **AC7: Vite proxy** — Frontend `vite.config.ts` proxies `/api/*` requests to `http://localhost:8000`.
8. **AC8: Dev workflow** — A developer can clone the repo, run `docker-compose up -d`, start backend and frontend dev servers, and see both health endpoints return ok.

## Tasks / Subtasks

- [ ] **Task 1: Repository root setup** (AC: 1, 8)
  - [ ] 1.1 Create `.gitignore` (Python, Node, .env, __pycache__, node_modules, dist, .vite)
  - [ ] 1.2 Create `.env.example` with `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `POSTGRES_HOST`, `POSTGRES_PORT`, `DATABASE_URL`, `FERNET_KEY`
  - [ ] 1.3 Create `docker-compose.yml` — PostgreSQL 16 service only, volume for data persistence, port 5432

- [ ] **Task 2: Backend project structure** (AC: 2, 3, 5)
  - [ ] 2.1 Create `backend/pyproject.toml` with dependencies: `fastapi>=0.136.1,<0.137`, `uvicorn[standard]`, `sqlmodel>=0.0.38,<0.1`, `alembic`, `psycopg2-binary`, `pyral`, `jira`, `cryptography`, `structlog`, `pydantic-settings`, `httpx` (test)
  - [ ] 2.2 Create `backend/app/__init__.py`
  - [ ] 2.3 Create `backend/app/core/__init__.py`
  - [ ] 2.4 Create `backend/app/core/config.py` — Pydantic Settings loading from env vars (`DATABASE_URL`, `FERNET_KEY`)
  - [ ] 2.5 Create `backend/app/core/database.py` — sync SQLModel engine + session factory (`get_session` dependency)
  - [ ] 2.6 Create `backend/app/core/logging.py` — structlog JSON processor configuration
  - [ ] 2.7 Create `backend/app/core/security.py` — placeholder (Fernet init from config, encrypt/decrypt functions)
  - [ ] 2.8 Create `backend/app/main.py` — FastAPI app instance, CORS middleware, include health router
  - [ ] 2.9 Create `backend/app/api/__init__.py`
  - [ ] 2.10 Create `backend/app/api/health.py` — `GET /health` and `GET /health/db` endpoints
  - [ ] 2.11 Create `backend/app/models/__init__.py`
  - [ ] 2.12 Create `backend/app/services/__init__.py`

- [ ] **Task 3: Database models & Alembic** (AC: 4)
  - [ ] 3.1 Create `backend/app/models/migration.py` — `Migration` SQLModel with fields: `id`, `status` (enum: pending/in_progress/completed/failed), `jira_project_key`, `rally_project_name`, `encrypted_jira_token`, `encrypted_rally_token`, `created_at`, `started_at`, `completed_at`, `total_items`, `current_entity_type`, `current_item_key`
  - [ ] 3.2 Create `backend/app/models/migration_item.py` — `MigrationItem` SQLModel: `id`, `migration_id` (FK), `jira_key`, `rally_oid`, `entity_type` (enum: Iteration/Feature/UserStory/Defect/Task), `status` (enum: pending/success/failed/skipped), `error_message`, `skip_reason`, `created_at`, `updated_at`
  - [ ] 3.3 Create `backend/app/models/id_mapping.py` — `IDMapping` SQLModel: `id`, `migration_id` (FK), `jira_key`, `rally_oid`, `entity_type`, `jira_project_key`, `rally_project_name`, `created_at`
  - [ ] 3.4 Create `backend/alembic.ini` pointing to `alembic/` directory
  - [ ] 3.5 Run `alembic init alembic` and configure `env.py` to use SQLModel metadata and `DATABASE_URL` from config
  - [ ] 3.6 Generate initial Alembic migration for all 3 tables
  - [ ] 3.7 Add indexes: `ix_migration_items_jira_key`, `ix_migration_items_migration_id`, `ix_id_mappings_jira_key`, `ix_id_mappings_migration_id`

- [ ] **Task 4: Frontend scaffolding** (AC: 6, 7)
  - [ ] 4.1 Run `npm create vite@latest frontend -- --template react-ts`
  - [ ] 4.2 Install deps: `npm install antd @ant-design/icons react-router-dom @tanstack/react-query`
  - [ ] 4.3 Configure `vite.config.ts` with dev proxy: `/api` → `http://localhost:8000`
  - [ ] 4.4 Create `frontend/src/App.tsx` — Ant Design ConfigProvider with Optum theme (`token: { colorPrimary: '#FF612B' }`), React Router `BrowserRouter`, React Query `QueryClientProvider`
  - [ ] 4.5 Update `frontend/src/main.tsx` — render `<App />` into root
  - [ ] 4.6 Create `frontend/src/types/` directory with placeholder `api.ts` and `enums.ts`
  - [ ] 4.7 Create `frontend/src/services/apiClient.ts` — fetch wrapper with base URL, credentials: 'include' for cookie auth
  - [ ] 4.8 Create placeholder directories: `hooks/`, `context/`, `pages/`, `components/`

- [ ] **Task 5: Backend Dockerfile** (AC: 8)
  - [ ] 5.1 Create `backend/Dockerfile` — Python 3.12 slim, install deps from pyproject.toml, run uvicorn on port 8000

- [ ] **Task 6: Frontend Dockerfile** (AC: 8)
  - [ ] 6.1 Create `frontend/Dockerfile` — multi-stage: Node 22 build stage, Nginx serving static files

- [ ] **Task 7: Smoke test** (AC: 1-8)
  - [ ] 7.1 Verify `docker-compose up -d` starts PostgreSQL
  - [ ] 7.2 Verify `alembic upgrade head` creates tables
  - [ ] 7.3 Verify `uvicorn app.main:app --reload --port 8000` starts backend
  - [ ] 7.4 Verify `GET /health` returns `{"status": "ok"}`
  - [ ] 7.5 Verify `GET /health/db` returns `{"status": "ok"}`
  - [ ] 7.6 Verify `npm run dev` starts frontend on port 5173
  - [ ] 7.7 Verify frontend loads with Optum orange theme

## Dev Notes

### Technology Versions (verified May 2026)

| Technology | Version | Notes |
|---|---|---|
| FastAPI | 0.136.1 | Pin `>=0.136.1,<0.137` (0.x semver, minors can break) |
| SQLModel | 0.0.38 | Sync mode only (no async). Pin `>=0.0.38,<0.1` |
| Vite | 8.x | Uses Rolldown bundler. `npm create vite@latest` will use v8 |
| Ant Design | 6.x | v6 supports React 19 natively. Smooth upgrade from v5 |
| React | 19.x | Required by Ant Design v6 |
| React Query | @tanstack/react-query 5.x | `refetchInterval` for polling in later stories |
| Python | 3.12 | Required by FastAPI and SQLModel |
| Node | 22 LTS | For frontend build |
| PostgreSQL | 16 | Via Docker image `postgres:16` |
| pyral | latest | Rally WSAPI client — install for later stories |
| jira | latest | Jira REST client — install for later stories |
| structlog | latest | JSON structured logging |
| pydantic-settings | latest | Env var config loading for FastAPI |

### Architecture Compliance

**Directory structure** — Must match exactly:
```
jira2rally/
├── .env.example
├── .gitignore
├── docker-compose.yml
├── frontend/
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   ├── Dockerfile
│   ├── index.html
│   └── src/
│       ├── main.tsx
│       ├── App.tsx
│       ├── types/
│       │   ├── api.ts
│       │   └── enums.ts
│       ├── services/
│       │   └── apiClient.ts
│       ├── hooks/
│       ├── context/
│       ├── pages/
│       └── components/
├── backend/
│   ├── pyproject.toml
│   ├── Dockerfile
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   ├── security.py
│   │   │   └── logging.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── migration.py
│   │   │   ├── migration_item.py
│   │   │   └── id_mapping.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── health.py
│   │   └── services/
│   │       └── __init__.py
│   └── tests/
│       ├── __init__.py
│       └── conftest.py
└── k8s/          (empty dir, placeholder for Story 4.1)
```

**Naming conventions:**
- Backend: snake_case everywhere (files, functions, variables, JSON fields, DB columns)
- Frontend: PascalCase for components/types, camelCase for functions/variables/hooks
- DB tables: snake_case, plural (`migrations`, `migration_items`, `id_mappings`)
- FK columns: `{table_singular}_id` (e.g., `migration_id`)

**Backend layers (strict boundaries):**
- `api/` — HTTP handling only, no business logic
- `services/` — business logic
- `models/` — data models only
- `core/` — cross-cutting (DB, config, security, logging)

### Database Schema Details

**`migrations` table:**
```sql
id: Integer, PK, autoincrement
status: String, not null, default 'pending'  -- pending|in_progress|completed|failed
jira_project_key: String, not null
rally_project_name: String, not null
encrypted_jira_token: Text, nullable  -- Fernet encrypted, deleted on completion
encrypted_rally_token: Text, nullable
encrypted_jira_email: Text, nullable
total_items: Integer, nullable
current_entity_type: String, nullable
current_item_key: String, nullable
created_at: DateTime, not null, default utcnow
started_at: DateTime, nullable
completed_at: DateTime, nullable
```

**`migration_items` table:**
```sql
id: Integer, PK, autoincrement
migration_id: Integer, FK(migrations.id), not null, indexed
jira_key: String, not null, indexed
rally_oid: String, nullable
entity_type: String, not null  -- Iteration|Feature|UserStory|Defect|Task
status: String, not null, default 'pending'  -- pending|success|failed|skipped
error_message: Text, nullable
skip_reason: Text, nullable
created_at: DateTime, not null, default utcnow
updated_at: DateTime, nullable
```

**`id_mappings` table:**
```sql
id: Integer, PK, autoincrement
migration_id: Integer, FK(migrations.id), not null, indexed
jira_key: String, not null, indexed
rally_oid: String, not null
entity_type: String, not null
jira_project_key: String, not null
rally_project_name: String, not null
created_at: DateTime, not null, default utcnow
```

### Health Endpoint Specs

**`GET /health`** — App liveness check, no DB dependency:
```python
@router.get("/health")
def health():
    return {"status": "ok"}
```

**`GET /health/db`** — DB readiness check:
```python
@router.get("/health/db")
def health_db(session: Session = Depends(get_session)):
    session.exec(text("SELECT 1"))
    return {"status": "ok"}
```

Route prefix: Mount health router at root level (not under `/api`).

### structlog Configuration

```python
import structlog

structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ],
    logger_factory=structlog.PrintLoggerFactory(),
)
```

### Frontend Theme Config

```tsx
import { ConfigProvider } from 'antd';

const theme = {
  token: {
    colorPrimary: '#FF612B',
  },
};

// In App.tsx:
<ConfigProvider theme={theme}>
  {/* routes */}
</ConfigProvider>
```

### Vite Proxy Config

```typescript
// vite.config.ts
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      '/health': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
});
```

### API Client Foundation

```typescript
// services/apiClient.ts
const BASE_URL = '';  // empty string — Vite proxy handles routing

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    ...options,
    credentials: 'include',  // send HTTP-only cookies
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });
  if (!response.ok) {
    const error = await response.json();
    throw error;
  }
  return response.json();
}

export const apiClient = { request };
```

### .env.example

```
POSTGRES_USER=jira2rally
POSTGRES_PASSWORD=jira2rally_dev
POSTGRES_DB=jira2rally
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
DATABASE_URL=postgresql://jira2rally:jira2rally_dev@localhost:5432/jira2rally
FERNET_KEY=  # Generate with: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

### docker-compose.yml

```yaml
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_USER: ${POSTGRES_USER:-jira2rally}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-jira2rally_dev}
      POSTGRES_DB: ${POSTGRES_DB:-jira2rally}
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data

volumes:
  pgdata:
```

### Anti-Patterns to Avoid

- Do NOT use async SQLModel/SQLAlchemy — sync only for MVP
- Do NOT add Celery, Redis, or any message queue
- Do NOT add WebSocket endpoints
- Do NOT use `localStorage` or `sessionStorage` for tokens
- Do NOT use `any` type in TypeScript
- Do NOT use raw `fetch` outside `apiClient.ts`
- Do NOT log token values at any log level
- Do NOT add Redux or Zustand — React Context + React Query only

### Project Structure Notes

- This is Story 1.1 — first story in the project. No existing code to preserve.
- All files listed are NEW. No UPDATE files.
- The `k8s/` directory is a placeholder — contents created in Story 4.1.
- `backend/tests/conftest.py` should set up a test database session fixture for future stories.
- Frontend placeholder directories (`hooks/`, `context/`, `pages/`, `components/`) should contain `.gitkeep` files.

### References

- [Source: _bmad-output/planning-artifacts/architecture.md#Project Structure & Boundaries]
- [Source: _bmad-output/planning-artifacts/architecture.md#Core Architectural Decisions]
- [Source: _bmad-output/planning-artifacts/architecture.md#Implementation Patterns & Consistency Rules]
- [Source: _bmad-output/planning-artifacts/architecture.md#Polling Response Schema]
- [Source: _bmad-output/planning-artifacts/epics.md#Story 1.1]
- [Source: _bmad-output/planning-artifacts/ux-design-specification.md#Design System Foundation]

## Dev Agent Record

### Agent Model Used

### Debug Log References

### Completion Notes List

### File List
