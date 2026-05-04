---
stepsCompleted: [1, 2, 3, 4, 5, 6, 7, 8]
lastStep: 8
status: 'complete'
completedAt: '2026-05-04'
inputDocuments: [_bmad-output/planning-artifacts/prd.md, _bmad-output/planning-artifacts/ux-design-specification.md, _bmad-output/planning-artifacts/research/technical-jira-to-rally-migration-research-2026-05-03.md]
workflowType: 'architecture'
project_name: 'jira2rally'
user_name: 'Neeraj'
date: '2026-05-04'
---

# Architecture Decision Document

_This document builds collaboratively through step-by-step discovery. Sections are appended as we work through each architectural decision together._

## Project Context Analysis

### Requirements Overview

**Functional Requirements:**
- 37 FRs across 7 domains: Authentication (FR1-5), Project Discovery (FR6-9), Migration Preview (FR10-12), Migration Execution (FR13-26), Real-Time Progress (FR27-30), Reporting (FR31-34), State Management (FR35-37)
- Migration execution is the densest area (14 FRs) — entity mapping, field mapping, hierarchy preservation, and idempotency
- Re-run/incremental migration (FR14, FR26) and retry (FR34) are first-class capabilities, not afterthoughts

**Non-Functional Requirements:**
- **Performance:** API responses <500ms, WebSocket delivery <1s, migration throughput 8-10 items/min (NFR1-6)
- **Security:** No plaintext token logging, encrypted at rest during session, 30-min timeout, TLS required, rate-limited auth (NFR7-12)
- **Reliability:** No data loss on failure, exponential backoff retry, WebSocket buffering, server-side execution survives browser disconnect, checkpoint survives app restart (NFR13-17)
- **Integration:** Graceful rate limit handling for both APIs, 10 concurrent Rally requests max, 30s timeout tolerance (NFR18-22)
- **Accessibility:** Keyboard nav, WCAG 4.5:1 contrast, ARIA live regions (NFR23-25)

**UX Architectural Implications:**
- Linear 4-step wizard flow (authenticate → select → preview → migrate) — simple routing, no complex navigation state
- Ant Design component library — no custom design system to build
- Desktop-only (1280px min) — no responsive complexity
- Multi-segment progress bars with per-entity-type breakdown — WebSocket message schema must support granular progress events
- "Hero bar" (stacked success/skip/fail) — migration report data model must track per-item outcomes

**Scale & Complexity:**
- Primary domain: Full-stack web application
- Complexity level: Medium
- Estimated architectural components: ~8-10 (auth, project browser, migration engine, progress broadcaster, report generator, ID mapping store, Jira client, Rally client)

### Technical Constraints & Dependencies

- **Rally WSAPI:** Single-object creates only, 12 max concurrent requests, no bulk API — this is the system's throughput ceiling
- **Jira API:** Paginated extraction, ADF rich text format (mitigated by `renderedFields`)
- **MVP simplicity:** FastAPI BackgroundTasks (no Celery/Redis), single replica, PostgreSQL for all state
- **Laptop-runnable:** Must work with minimal local infra (Python + Node + PostgreSQL via Docker)
- **AKS deployment target:** Containerized (Docker), Kubernetes manifests, health probes
- **Solo developer:** Architecture must be simple to build, test, and debug alone
- **No issue link equivalent in Rally** — accepted data loss, documented in Notes field

### Cross-Cutting Concerns Identified

- **Idempotency** — affects migration engine, ID mapping store, and re-run detection across all entity types
- **Error handling & retry** — exponential backoff pattern needed for both Jira and Rally API calls throughout
- **Real-time progress** — WebSocket broadcasting touches migration engine, frontend state, and reconnect logic
- **Token lifecycle** — validation on entry, encrypted storage during session, timeout handling, no persistence beyond session
- **Entity dependency ordering** — Iterations and Features must exist before Stories/Defects can reference them; affects migration orchestration

## Starter Template Evaluation

### Primary Technology Domain

Full-stack web application (React SPA + Python API) based on project requirements analysis.

### Technical Preferences

- **Frontend language:** TypeScript
- **Frontend framework:** React with Ant Design component library
- **Backend language:** Python 3.10+
- **Backend framework:** FastAPI
- **Database:** PostgreSQL
- **Package manager:** npm (frontend)
- **Repository structure:** Monorepo (frontend + backend in same repo)
- **Async processing:** FastAPI BackgroundTasks (no Celery/Redis for MVP)
- **Real-time:** Client-side polling (no WebSocket/SSE for MVP)

### Starter Options Considered

**Frontend:**

| Option | Assessment |
|---|---|
| Vite `react-ts` template | Minimal, clean — add Ant Design on top. Best fit. |
| Community Ant Design starters | Include unnecessary dependencies (Tailwind, Redux, Zustand). Overkill. |

**Backend:**

| Option | Assessment |
|---|---|
| Official `full-stack-fastapi-template` | Too opinionated — includes its own React frontend, TanStack Router, auth system. |
| `create-fastapi-project` | Includes Celery (dropped for MVP), heavy scaffolding. |
| Manual FastAPI project | Full control, matches ETL architecture needs. Best fit. |

### Selected Starters

**Frontend: Vite `react-ts`**

**Rationale:** Minimal, official Vite template. Clean foundation to add only Ant Design and React Router — no unnecessary opinions or dependencies to remove.

**Initialization Command:**

```bash
npm create vite@latest frontend -- --template react-ts
cd frontend && npm install antd react-router-dom
```

**Backend: Manual FastAPI project**

**Rationale:** No existing template matches the specific needs (BackgroundTasks for migration, pyral/jira integration, no Celery). A clean manual structure provides full control and avoids fighting template opinions.

**Initialization Command:**

```bash
mkdir backend && cd backend
pip install fastapi uvicorn sqlmodel alembic psycopg2-binary pyral jira cryptography structlog
```

### Architectural Decisions Provided by Starters

**Language & Runtime:**
- Frontend: TypeScript (strict mode via Vite template)
- Backend: Python 3.10+ with type hints

**Styling Solution:**
- Ant Design component library (ConfigProvider for theme tokens)
- Minimal custom CSS — only for migration-specific visualizations (hero bar)

**Build Tooling:**
- Frontend: Vite (ESBuild for dev, Rollup for production)
- Backend: uvicorn (ASGI server)

**Testing Framework:**
- Frontend: Vitest (Vite-native, Jest-compatible)
- Backend: pytest with httpx (FastAPI test client)

**Code Organization:**
- Monorepo with `frontend/` and `backend/` directories
- Frontend: pages, components, services pattern
- Backend: routers, models, services pattern

**Development Experience:**
- Vite HMR for frontend hot reloading
- uvicorn `--reload` for backend auto-restart
- Docker Compose for PostgreSQL + full stack local development

### Monorepo Structure

```
jira2rally/
├── frontend/              # Vite + React + TypeScript + Ant Design
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── pages/         # Step pages (auth, select, preview, migrate)
│   │   ├── services/      # API client, polling hooks
│   │   └── App.tsx
│   ├── package.json
│   └── vite.config.ts
├── backend/               # FastAPI + Python
│   ├── app/
│   │   ├── main.py        # FastAPI entry point
│   │   ├── api/           # REST route handlers
│   │   ├── models/        # SQLModel database models
│   │   ├── services/      # Migration engine, Jira client, Rally client
│   │   └── core/          # Config, security, dependencies
│   ├── alembic/           # DB migrations
│   ├── tests/
│   └── pyproject.toml
├── docker-compose.yml     # PostgreSQL + backend + frontend
└── README.md
```

**Note:** Project initialization using these commands should be the first implementation story.

## Core Architectural Decisions

### Decision Priority Analysis

**Critical Decisions (Block Implementation):**
- Data architecture: Sync SQLModel + Alembic + PostgreSQL
- Auth: In-memory sessions (UI) + encrypted tokens in DB (migrations)
- API: REST + polling (no WebSocket/SSE)
- Frontend: React Context + React Query + React Router

**Important Decisions (Shape Architecture):**
- HTTP-only cookies for session delivery
- Fernet encryption for token storage
- Docker Compose (PostgreSQL only) for local dev
- Structured JSON logging

**Deferred Decisions (Post-MVP):**
- Horizontal scaling (Celery + Redis)
- Helm charts
- SSE/WebSocket for smoother progress updates

### Data Architecture

- **ORM:** SQLModel 0.0.38 (sync mode)
- **Database:** PostgreSQL 16
- **Migrations:** Alembic
- **Key tables:**
  - `migrations` — migration runs, status, encrypted tokens (Fernet), timestamps
  - `migration_items` — per-item tracking (jira key, rally OID, status, error, entity type)
  - `id_mappings` — Jira key ↔ Rally ObjectID for idempotency and parent-child linking
- **Sessions:** In-memory Python dict (not persisted). Lost on restart; users re-enter tokens but migration state survives in DB.
- **Token lifecycle in DB:** Encrypted tokens stored with migration record, deleted on migration completion/cancellation.

### Authentication & Security

- **Model:** Token-as-permission (no RBAC, no user database)
- **Session delivery:** HTTP-only cookie with UUID session ID
- **Session storage:** In-memory dict, 30-min inactivity timeout
- **Token encryption:** `cryptography.Fernet` (symmetric) — both in-memory and DB
- **Rate limiting:** In-memory counter per IP, block after 5 failed attempts in 5 minutes
- **Token in DB:** Encrypted Jira/Rally tokens stored in `migrations` table for migration duration, deleted on completion

### API & Communication Patterns

- **Style:** REST API (FastAPI auto-generated OpenAPI docs)
- **Progress updates:** Client-side polling every 5 seconds (no WebSocket, no SSE)
- **Endpoints:**
  - `POST /api/auth/validate` — validate tokens
  - `GET /api/projects/jira` — list Jira projects
  - `GET /api/projects/rally` — list Rally projects
  - `POST /api/migrations` — start migration
  - `GET /api/migrations/{id}` — get status/progress (polled)
  - `GET /api/migrations/{id}/report` — full migration report
  - `POST /api/migrations/{id}/retry` — retry failed items
  - `DELETE /api/auth/session` — logout
  - `GET /health` — app health
  - `GET /health/db` — database health
- **Error format:**
  ```json
  {
    "detail": "Human-readable message",
    "code": "ERROR_CODE",
    "field": "optional_field_name"
  }
  ```

### Frontend Architecture

- **State management:** React Context + useState (wizard step state, session info)
- **Data fetching:** React Query with `refetchInterval: 5000` for migration polling
- **Routing:** React Router with flat routes: `/`, `/projects`, `/preview`, `/migration/:id`
- **Component library:** Ant Design v6 via ConfigProvider (Optum theme tokens)
- **Build:** Vite (ESBuild dev, Rollup production)

### Infrastructure & Deployment

- **Local development:** Docker Compose for PostgreSQL only; backend via `uvicorn --reload`; frontend via `npm run dev`
- **Production:** AKS with plain Kubernetes manifests (Deployment, Service, ConfigMap, Secret)
- **Containers:** Dockerfile for backend (Python), Dockerfile for frontend (Nginx serving static build)
- **CI/CD:** GitHub Actions
- **Logging:** Structured JSON logging (structlog)
- **Health probes:** `/health` (app), `/health/db` (PostgreSQL)
- **Scaling:** Single replica MVP; horizontal Celery workers post-MVP

### Decision Impact Analysis

**Implementation Sequence:**
1. Project scaffolding (monorepo, Dockerfiles, docker-compose)
2. Database models + Alembic migrations
3. Auth endpoints + session management
4. Jira/Rally API client services
5. Migration engine + background task
6. REST API endpoints
7. Frontend wizard flow + polling
8. AKS deployment manifests + GitHub Actions

**Cross-Component Dependencies:**
- Migration engine depends on: DB models, Jira client, Rally client, ID mapping store
- Frontend polling depends on: migration status endpoint returning granular per-entity-type progress
- Retry depends on: `migration_items` tracking individual item failures
- Idempotency depends on: `id_mappings` table populated during first run

## Implementation Patterns & Consistency Rules

### Naming Patterns

**Database (Python/SQLModel):**

| Element | Convention | Example |
|---|---|---|
| Table names | snake_case, plural | `migrations`, `migration_items`, `id_mappings` |
| Column names | snake_case | `jira_key`, `rally_oid`, `created_at` |
| Foreign keys | `{table_singular}_id` | `migration_id` |
| Indexes | `ix_{table}_{column}` | `ix_migration_items_jira_key` |

**API (REST):**

| Element | Convention | Example |
|---|---|---|
| Endpoints | snake_case, plural nouns | `/api/migrations`, `/api/projects` |
| Path params | `{id}` (FastAPI default) | `/api/migrations/{id}` |
| Query params | snake_case | `?entity_type=story` |
| JSON fields (request/response) | snake_case | `{ "jira_key": "AUTH-123", "rally_oid": "12345" }` |

**Frontend (TypeScript/React):**

| Element | Convention | Example |
|---|---|---|
| Components | PascalCase | `MigrationProgress.tsx` |
| Files (components) | PascalCase | `MigrationProgress.tsx` |
| Files (hooks/utils) | camelCase | `usePolling.ts`, `apiClient.ts` |
| Functions/variables | camelCase | `getMigrationStatus`, `migrationId` |
| Types/Interfaces | PascalCase, no `I` prefix | `Migration`, `MigrationItem` |
| Constants | UPPER_SNAKE_CASE | `POLL_INTERVAL_MS` |

### Structure Patterns

| Decision | Choice | Rationale |
|---|---|---|
| Frontend tests | Co-located: `MigrationProgress.test.tsx` next to `MigrationProgress.tsx` | Easy to find, easy to maintain |
| Backend tests | Separate `tests/` directory mirroring `app/` structure | Python convention, pytest discovery |
| Frontend organization | By feature/page, not by type | `pages/MigrationPage/` contains its components |
| Shared types | `frontend/src/types/` for API response types | Single source of truth for API contract |
| Environment config | `.env` files at repo root, loaded by both frontend and backend | `POSTGRES_URL`, `VITE_API_URL` |

### Process Patterns

**Error Handling:**
- Backend: Raise `HTTPException` with standard error format (`detail`, `code`, `field`). Never return raw exception traces to the client.
- Frontend: React Query's `onError` → show Ant Design `message.error()` for transient errors, inline form errors for validation.
- Migration engine: Log-and-continue per item. Never halt the entire migration for one failed item.

**Loading States:**
- Use React Query's built-in `isLoading`, `isError`, `data` — no custom loading booleans.
- Show Ant Design `Spin` for page-level loading, `Skeleton` for content placeholders.

**Retry Pattern (Migration Engine):**
- Exponential backoff: 1s, 2s, 4s (3 attempts max)
- After exhaustion: mark item as `failed` with error message, continue to next item
- Log every retry attempt at `WARNING` level

**Logging:**
- Backend: `structlog` with JSON output. Always include `migration_id` in migration-related logs.
- Log levels: `ERROR` (failures), `WARNING` (retries, skips), `INFO` (migration start/complete, item migrated), `DEBUG` (API request/response details)
- Never log token values, even at DEBUG level.

### Data Transform Boundary

- Backend API returns snake_case JSON. Frontend receives snake_case.
- Frontend uses camelCase internally. Transform at the API client layer.
- Never mix camelCase and snake_case within the same layer.

### Anti-Patterns to Avoid

- Don't use `any` type in TypeScript — always type API responses
- Don't use raw `fetch` — always go through the API client service
- Don't create global mutable state — use React Context or React Query cache
- Don't catch errors silently — always log or surface to user
- Don't store sensitive data in localStorage/sessionStorage — tokens live server-side only

### Enforcement Guidelines

**All AI Agents MUST:**
- Follow naming conventions defined above for their respective layer
- Use the standard error format for all API error responses
- Include `migration_id` in all migration-related log entries
- Use React Query for all server state — no manual `useEffect` + `fetch` patterns
- Type all API responses with interfaces from `frontend/src/types/`

## Project Structure & Boundaries

### Complete Project Directory Structure

```
jira2rally/
├── .github/
│   └── workflows/
│       ├── ci.yml                    # Lint, test, build on PR
│       └── deploy.yml                # Build images, deploy to AKS
├── .env.example                      # Template for local dev env vars
├── .gitignore
├── docker-compose.yml                # PostgreSQL for local dev
├── README.md
│
├── frontend/                         # React + TypeScript + Ant Design
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts                # Dev proxy to backend API
│   ├── Dockerfile                    # Multi-stage: build + Nginx
│   ├── index.html
│   └── src/
│       ├── main.tsx                  # App entry, React Query provider
│       ├── App.tsx                   # Router setup, ConfigProvider (Optum theme)
│       ├── types/
│       │   ├── api.ts                # API response/request types
│       │   └── enums.ts              # MigrationStatus, EntityType, ItemStatus
│       ├── services/
│       │   └── apiClient.ts          # Fetch wrapper, base URL, cookie auth, error transform
│       ├── hooks/
│       │   ├── useAuth.ts            # Token validation, session state
│       │   ├── useProjects.ts        # React Query: fetch Jira/Rally projects
│       │   ├── useMigration.ts       # React Query: start migration, polling (refetchInterval)
│       │   └── useMigrationReport.ts # React Query: fetch report details
│       ├── context/
│       │   └── AppContext.tsx         # Wizard step state, selected projects
│       ├── pages/
│       │   ├── AuthPage/
│       │   │   ├── AuthPage.tsx       # Token entry form (FR1-3)
│       │   │   └── AuthPage.test.tsx
│       │   ├── ProjectsPage/
│       │   │   ├── ProjectsPage.tsx   # Jira + Rally project selection (FR6-9)
│       │   │   └── ProjectsPage.test.tsx
│       │   ├── PreviewPage/
│       │   │   ├── PreviewPage.tsx    # Migration preview, item counts (FR10-12)
│       │   │   └── PreviewPage.test.tsx
│       │   └── MigrationPage/
│       │       ├── MigrationPage.tsx  # Progress + report (FR27-34)
│       │       ├── MigrationProgress.tsx  # Multi-segment progress bars
│       │       ├── MigrationReport.tsx    # Hero bar + summary table
│       │       ├── FailedItemsTable.tsx   # Failed/skipped item details
│       │       └── MigrationPage.test.tsx
│       └── components/
│           ├── Layout.tsx             # Page shell, navigation
│           ├── HeroBar.tsx            # Stacked success/skip/fail accounting bar
│           └── EntityProgress.tsx     # Per-entity-type progress segment
│
├── backend/                          # FastAPI + Python
│   ├── pyproject.toml                # Dependencies, project metadata
│   ├── Dockerfile                    # Python production image
│   ├── alembic.ini                   # Alembic config
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/                 # DB migration scripts
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                   # FastAPI app, middleware, router includes
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py             # Settings from env vars (pydantic-settings)
│   │   │   ├── database.py           # SQLModel engine, session factory
│   │   │   ├── security.py           # Fernet encrypt/decrypt, session management
│   │   │   └── logging.py            # structlog JSON configuration
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── migration.py          # Migration SQLModel (status, encrypted tokens, timestamps)
│   │   │   ├── migration_item.py     # MigrationItem (jira_key, rally_oid, status, error, entity_type)
│   │   │   └── id_mapping.py         # IDMapping (jira_key ↔ rally_oid, entity_type)
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py               # POST /api/auth/validate, DELETE /api/auth/session (FR1-5)
│   │   │   ├── projects.py           # GET /api/projects/jira, /rally (FR6-9)
│   │   │   ├── migrations.py         # POST/GET /api/migrations, retry (FR13-14, FR27-34)
│   │   │   └── health.py             # GET /health, /health/db
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── jira_client.py        # Jira API wrapper: auth, pagination, renderedFields
│   │       ├── rally_client.py       # Rally WSAPI wrapper: pyral, create/query artifacts
│   │       ├── migration_engine.py   # Orchestrator: extract → transform → load, dependency ordering
│   │       ├── entity_mapper.py      # Jira→Rally entity/field mapping (FR15-25)
│   │       ├── rich_text.py          # ADF/HTML conversion (renderedFields fallback)
│   │       └── report_generator.py   # Migration summary, per-item accounting (FR31-33)
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py               # Fixtures: test DB, test client, mock APIs
│       ├── test_auth.py
│       ├── test_projects.py
│       ├── test_migrations.py
│       ├── test_migration_engine.py
│       ├── test_entity_mapper.py
│       └── test_jira_rally_clients.py
│
└── k8s/                              # Kubernetes manifests
    ├── namespace.yml
    ├── backend-deployment.yml
    ├── backend-service.yml
    ├── frontend-deployment.yml
    ├── frontend-service.yml
    ├── configmap.yml                  # Non-sensitive config
    └── secret.yml                     # DB credentials, Fernet key
```

### Architectural Boundaries

**API Boundary:**
- Frontend → Backend: All communication via REST API (`/api/*`). Frontend never accesses DB directly.
- Vite dev server proxies `/api/*` to `uvicorn` in development.
- In production: Nginx serves frontend static files, reverse proxies `/api/*` to backend service.

**Service Boundaries (Backend):**
- `api/` layer: HTTP request/response handling only. No business logic.
- `services/` layer: All business logic. Migration engine orchestrates Jira client, Rally client, entity mapper.
- `models/` layer: Data models only. No API or service logic.
- `core/` layer: Cross-cutting infrastructure (DB, security, config, logging).

**Data Boundaries:**
- Only `services/` and `api/` layers access the database via SQLModel sessions.
- Jira/Rally API calls happen only in `jira_client.py` and `rally_client.py` — nowhere else.
- Token encryption/decryption happens only in `core/security.py`.

### Requirements to Structure Mapping

| FR Group | Backend | Frontend |
|---|---|---|
| FR1-5 (Auth) | `api/auth.py`, `core/security.py` | `pages/AuthPage/`, `hooks/useAuth.ts` |
| FR6-9 (Projects) | `api/projects.py`, `services/jira_client.py`, `services/rally_client.py` | `pages/ProjectsPage/`, `hooks/useProjects.ts` |
| FR10-12 (Preview) | `api/migrations.py`, `services/jira_client.py` | `pages/PreviewPage/` |
| FR13-26 (Execution) | `services/migration_engine.py`, `services/entity_mapper.py`, `services/rich_text.py` | — |
| FR27-34 (Progress/Report) | `api/migrations.py`, `services/report_generator.py` | `pages/MigrationPage/`, `hooks/useMigration.ts`, `components/HeroBar.tsx` |
| FR35-37 (State) | `services/migration_engine.py`, `models/migration_item.py`, `models/id_mapping.py` | — |

### Data Flow

```
User Browser
    │
    ├─ POST /api/auth/validate ──→ auth.py ──→ security.py ──→ jira_client / rally_client (validate)
    ├─ GET /api/projects/jira ───→ projects.py ──→ jira_client (list projects)
    ├─ POST /api/migrations ─────→ migrations.py ──→ BackgroundTasks ──→ migration_engine.py
    │                                                                      ├─→ jira_client (extract)
    │                                                                      ├─→ entity_mapper (transform)
    │                                                                      ├─→ rally_client (load)
    │                                                                      └─→ PostgreSQL (checkpoint)
    └─ GET /api/migrations/{id} ─→ migrations.py ──→ PostgreSQL (read progress)
```

### Development Workflow

**Local development:**
```bash
# Start PostgreSQL
docker-compose up -d

# Backend (terminal 1)
cd backend && uvicorn app.main:app --reload --port 8000

# Frontend (terminal 2)
cd frontend && npm run dev    # Vite proxies /api/* → localhost:8000
```

**Production build:**
```bash
# Backend image
docker build -t jira2rally-backend ./backend

# Frontend image (multi-stage: npm build → Nginx)
docker build -t jira2rally-frontend ./frontend

# Deploy to AKS
kubectl apply -f k8s/
```

## Architecture Validation Results

### Coherence Validation ✅

**Decision Compatibility:**
- FastAPI 0.136.1 + SQLModel 0.0.38 (sync) + Alembic + PostgreSQL 16 — all compatible, same ecosystem
- React 19 + Ant Design v6 + React Query + React Router — all compatible
- Vite + TypeScript — native support, no conflicts
- Fernet encryption + in-memory sessions + DB-stored migration tokens — consistent security model
- Polling replaces WebSocket throughout — no residual WebSocket dependencies

**Pattern Consistency:** All naming conventions (snake_case backend, camelCase frontend, PascalCase components) consistent with respective ecosystems. No conflicts.

**Structure Alignment:** Project structure directly supports all architectural decisions. Boundaries (API → Services → Models) enforced by directory layout.

### Requirements Coverage ✅

| FR Group | Coverage | Notes |
|---|---|---|
| FR1-5 (Auth) | Covered | `api/auth.py` + `core/security.py` |
| FR6-9 (Projects) | Covered | `api/projects.py` + Jira/Rally clients |
| FR10-12 (Preview) | Covered | Preview via `api/migrations.py` + `jira_client.py` |
| FR13-26 (Execution) | Covered | `migration_engine.py` + `entity_mapper.py` + all models |
| FR27-28 (Progress) | Covered | Polling `GET /api/migrations/{id}` every 5s |
| FR29 (Browser close) | Covered | BackgroundTasks server-side, state in PostgreSQL |
| FR30 (Connection status) | N/A | WebSocket-specific, replaced by polling |
| FR31-34 (Reporting) | Covered | `report_generator.py` + `api/migrations.py` |
| FR35-37 (State) | Covered | `migration_items` + `id_mappings` tables |

| NFR Group | Coverage | Notes |
|---|---|---|
| NFR1-3, NFR5-6 (Performance) | Covered | Architecture supports all targets |
| NFR4 (WebSocket <1s) | N/A | Replaced by 5s polling — acceptable for MVP |
| NFR7-12 (Security) | Covered | Fernet, in-memory sessions, rate limiting, HTTP-only cookies |
| NFR13-17 (Reliability) | Covered | Checkpointing, retry, server-side execution |
| NFR18-22 (Integration) | Covered | Rate limit handling in Jira/Rally clients |
| NFR23-25 (Accessibility) | Covered | Ant Design built-in + ARIA live regions |

**PRD Deviations (intentional):**
- WebSocket replaced by polling (FR30, NFR4, NFR15 now N/A) — MVP simplicity
- Celery + Redis replaced by FastAPI BackgroundTasks — MVP simplicity, laptop-runnable

### Implementation Readiness ✅

**Decision Completeness:** All critical decisions documented with specific versions. Tech stack, API shape, data model, auth model, frontend patterns — all specified.

**Structure Completeness:** Full directory tree with every file mapped to specific FRs. No placeholder directories.

**Pattern Completeness:** Naming, error handling, retry, logging, data transform boundaries — all defined.

### Migration Entity Ordering

The migration engine processes entities in this exact sequence (dependencies flow downward):

```
1. Iterations     (from Jira Sprints — no dependencies)
2. Features       (from Jira Epics — no dependencies)
3. User Stories   (from Jira Stories — depend on Features + Iterations)
4. Defects        (from Jira Bugs — depend on Iterations)
5. Tasks          (from Jira Tasks/Sub-tasks — depend on User Stories)
```

Each phase completes fully before the next begins. Within a phase, items are processed sequentially.

### Polling Response Schema

`GET /api/migrations/{id}` returns:

```json
{
  "id": 1,
  "status": "in_progress",
  "jira_project_key": "AUTH",
  "rally_project_name": "AUTH-Platform",
  "created_at": "2026-05-04T10:30:00Z",
  "started_at": "2026-05-04T10:30:05Z",
  "completed_at": null,
  "current_entity_type": "UserStory",
  "current_item_key": "AUTH-342",
  "progress": {
    "overall": { "completed": 456, "total": 847 },
    "by_entity_type": {
      "Iteration":  { "completed": 3, "total": 3, "failed": 0, "skipped": 0 },
      "Feature":    { "completed": 12, "total": 12, "failed": 0, "skipped": 0 },
      "UserStory":  { "completed": 145, "total": 234, "failed": 2, "skipped": 1 },
      "Defect":     { "completed": 0, "total": 89, "failed": 0, "skipped": 0 },
      "Task":       { "completed": 0, "total": 512, "failed": 0, "skipped": 0 }
    }
  }
}
```

### Architecture Completeness Checklist

**Requirements Analysis**
- [x] Project context thoroughly analyzed
- [x] Scale and complexity assessed
- [x] Technical constraints identified
- [x] Cross-cutting concerns mapped

**Architectural Decisions**
- [x] Critical decisions documented with versions
- [x] Technology stack fully specified
- [x] Integration patterns defined
- [x] Performance considerations addressed

**Implementation Patterns**
- [x] Naming conventions established
- [x] Structure patterns defined
- [x] Communication patterns specified
- [x] Process patterns documented

**Project Structure**
- [x] Complete directory structure defined
- [x] Component boundaries established
- [x] Integration points mapped
- [x] Requirements to structure mapping complete

### Architecture Readiness Assessment

**Overall Status:** READY FOR IMPLEMENTATION

**Confidence Level:** High

**Key Strengths:**
- Simple, laptop-runnable architecture with minimal infrastructure
- Clear separation of concerns (API → Services → Models)
- Every FR mapped to specific files
- Polling simplicity eliminates WebSocket complexity
- Durable migration state survives process restarts and token rotation

**Areas for Future Enhancement:**
- WebSocket/SSE for smoother real-time progress (post-MVP)
- Celery + Redis for horizontal worker scaling (post-MVP)
- Helm charts for AKS deployment management
- API versioning if tool becomes multi-team

### Implementation Handoff

**AI Agent Guidelines:**
- Follow all architectural decisions exactly as documented
- Use implementation patterns consistently across all components
- Respect project structure and boundaries
- Refer to this document for all architectural questions

**First Implementation Priority:**
1. Initialize monorepo with `npm create vite@latest frontend -- --template react-ts`
2. Create `backend/` with FastAPI project structure
3. Set up `docker-compose.yml` with PostgreSQL
4. Create SQLModel models + Alembic migrations
5. Build auth endpoints as first vertical slice
