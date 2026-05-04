---
stepsCompleted: [1, 2, 3, 4]
status: 'complete'
completedAt: '2026-05-04'
inputDocuments: [_bmad-output/planning-artifacts/prd.md, _bmad-output/planning-artifacts/architecture.md, _bmad-output/planning-artifacts/ux-design-specification.md]
---

# jira2rally - Epic Breakdown

## Overview

This document provides the complete epic and story breakdown for jira2rally, decomposing the requirements from the PRD, UX Design, and Architecture into implementable stories.

## Requirements Inventory

### Functional Requirements

- FR1: User can enter and validate a Jira API token
- FR2: User can enter and validate a Rally API key
- FR3: System validates tokens against respective APIs and reports success/failure
- FR4: User session persists across page navigation within timeout period (30 min inactivity)
- FR5: User can log out and clear all stored credentials
- FR6: User can view a list of Jira projects accessible via their token
- FR7: User can view a list of Rally projects accessible via their API key
- FR8: User can select one source Jira project for migration
- FR9: User can select one destination Rally project for migration
- FR10: System can scan a selected Jira project and display item counts by entity type (Epics, Stories, Bugs, Tasks, Sprints)
- FR11: System can detect if a previous migration exists for the selected source/destination pair
- FR12: System can calculate and display the count of new (unmigrated) items when a previous migration exists
- FR13: User can initiate a full migration of all items in the selected Jira project
- FR14: User can initiate an incremental migration of only new items (re-run)
- FR15: System migrates Jira Epics to Rally PortfolioItem/Feature
- FR16: System migrates Jira Stories to Rally HierarchicalRequirement (UserStory)
- FR17: System migrates Jira Bugs to Rally Defect
- FR18: System migrates Jira Tasks and Sub-tasks to Rally Task
- FR19: System migrates Jira Sprints to Rally Iteration (with start/end dates)
- FR20: System preserves parent-child relationships (Stories under Epics, Tasks under Stories)
- FR21: System maps Jira story points to Rally PlanEstimate
- FR22: System maps Jira workflow statuses to Rally ScheduleState
- FR23: System maps Jira Priority to Rally Priority
- FR24: System maps Jira Assignee to Rally Owner (by user lookup)
- FR25: System maps Jira Labels to Rally Tags
- FR26: System prevents duplicate creation on re-run (idempotent)
- FR27: User can view real-time migration progress (items completed / total, by entity type)
- FR28: System displays current item being migrated
- FR29: User can close the browser and return later to view migration status/results
- FR30: System indicates connection status (connected/polling)
- FR31: User can view a migration summary report showing success/skip/fail counts per entity type
- FR32: User can view details of skipped items with skip reasons
- FR33: User can view details of failed items with error messages
- FR34: User can retry failed items without re-running the entire migration
- FR35: System checkpoints progress after each successfully migrated item
- FR36: System can resume a failed/interrupted migration from the last checkpoint
- FR37: System maintains an ID mapping between Jira issue keys and Rally Object IDs

### NonFunctional Requirements

- NFR1: API responses (non-migration endpoints) return within 500ms under normal load
- NFR2: Project list retrieval completes within 5 seconds for up to 100 projects
- NFR3: Migration preview (item scan) completes within 10 seconds for up to 1000 items
- NFR4: Polling progress updates delivered within 5 seconds of server-side event
- NFR5: Initial page load completes within 3 seconds (cold start, no cache)
- NFR6: Migration throughput processes a minimum of 8-10 items per minute (constrained by Rally single-object API)
- NFR7: API tokens are never logged in plaintext in application logs
- NFR8: Tokens stored server-side are encrypted at rest during session lifetime
- NFR9: Sessions expire after 30 minutes of inactivity
- NFR10: All client-server communication uses TLS encryption (HTTPS/WSS)
- NFR11: No credentials are persisted beyond migration lifetime (deleted on completion)
- NFR12: Failed authentication attempts are rate-limited to prevent brute-force against external APIs
- NFR13: A migration that fails mid-execution does not lose already-migrated items (committed as they go)
- NFR14: System recovers from transient Rally/Jira API failures via retry with exponential backoff (up to 3 attempts)
- NFR15: Polling disconnection does not cause loss of progress data (state in PostgreSQL)
- NFR16: System remains operational for migration execution even if the user's browser disconnects
- NFR17: Migration checkpoints survive application restart (state persisted in database)
- NFR18: System handles Jira API rate limits gracefully (back off and retry, no data loss)
- NFR19: System stays within Rally's concurrent request limit (max 10 concurrent, below 12 hard limit)
- NFR20: System tolerates Jira API response times up to 30 seconds per request before timeout
- NFR21: System handles Rally API response times up to 30 seconds per request before timeout
- NFR22: System gracefully handles external API version changes with clear error messaging
- NFR23: All interactive elements are keyboard-navigable
- NFR24: Color contrast meets WCAG 4.5:1 minimum ratio
- NFR25: Progress updates use ARIA live regions for screen reader compatibility

### Additional Requirements

- AR1: Project scaffolding — Vite react-ts frontend + manual FastAPI backend in monorepo
- AR2: Docker Compose for local PostgreSQL
- AR3: SQLModel sync models + Alembic migrations for 3 tables (migrations, migration_items, id_mappings)
- AR4: Fernet token encryption (cryptography library)
- AR5: In-memory session management with HTTP-only cookies
- AR6: FastAPI BackgroundTasks for async migration (no Celery/Redis)
- AR7: Client-side polling every 5s (no WebSocket)
- AR8: Structured JSON logging via structlog
- AR9: Migration entity ordering: Iterations → Features → UserStories → Defects → Tasks
- AR10: Polling response schema with per-entity-type progress breakdown
- AR11: GitHub Actions CI/CD pipeline
- AR12: Kubernetes manifests for AKS deployment
- AR13: Health check endpoints (/health, /health/db)
- AR14: React Query with refetchInterval for polling
- AR15: React Context for wizard step state

### UX Design Requirements

- UX-DR1: Implement Optum brand color system via Ant Design ConfigProvider — primary #FF612B, semantic colors (green/amber/red)
- UX-DR2: 4-step linear wizard using Ant Design Steps component (authenticate → select → preview → migrate)
- UX-DR3: Token entry form with inline validation — parallel validation of Jira + Rally tokens with green checkmarks on success
- UX-DR4: Project selection cards/lists scoped by token permissions — Ant Design Card or List components with search/filter
- UX-DR5: Migration preview using Ant Design Descriptions component — item counts by entity type, previous migration detection with diff display
- UX-DR6: Multi-segment progress bars — one overall bar + per-entity-type breakdowns using Ant Design Progress component
- UX-DR7: Live "current item" indicator showing entity type + Jira key being migrated
- UX-DR8: HeroBar component — custom stacked horizontal bar (green success + amber skipped + red failed = 100%) as the defining completion visual
- UX-DR9: Migration report table using Ant Design Table — expandable rows for skipped items (with reasons) and failed items (with errors)
- UX-DR10: "Retry Failed Items" button on report screen — re-attempts only failed items with same progress/accounting pattern
- UX-DR11: Accessibility — ARIA live regions on progress updates, 4.5:1 contrast ratios, keyboard navigation on all interactive elements
- UX-DR12: Re-run detection UI — automatic previous migration detection, display "Previous: X items, New: Y items" before user commits

### FR Coverage Map

| FR | Epic | Description |
|---|---|---|
| FR1-3 | Epic 1 | Token entry and validation |
| FR4-5 | Epic 1 | Session persistence and logout |
| FR6-9 | Epic 1 | Project listing and selection |
| FR10-12 | Epic 2 | Migration preview and re-run detection |
| FR13-14 | Epic 2 | Start full/incremental migration |
| FR15-25 | Epic 2 | Entity mapping (all 5 types + fields) |
| FR26 | Epic 2 | Idempotent duplicate prevention |
| FR27-30 | Epic 3 | Progress tracking and polling |
| FR31-33 | Epic 3 | Migration report (summary + details) |
| FR34 | Epic 3 | Retry failed items |
| FR35-37 | Epic 2 | Checkpointing, resumability, ID mapping |

## Epic List

### Epic 1: Project Foundation & Authentication
Users can authenticate with their Jira API token and Rally API key, browse their accessible projects, and select a source/destination pair for migration.
**FRs covered:** FR1, FR2, FR3, FR4, FR5, FR6, FR7, FR8, FR9
**Additional:** AR1, AR2, AR3, AR4, AR5, AR8, AR13, UX-DR1, UX-DR2, UX-DR3, UX-DR4

### Epic 2: Migration Engine & Execution
Users can preview item counts for a selected Jira project, initiate a full migration, and have all entities (Iterations, Features, User Stories, Defects, Tasks) correctly migrated to Rally with field mapping, hierarchy preservation, and checkpointing.
**FRs covered:** FR10, FR11, FR12, FR13, FR14, FR15, FR16, FR17, FR18, FR19, FR20, FR21, FR22, FR23, FR24, FR25, FR26, FR35, FR36, FR37
**Additional:** AR6, AR9, UX-DR5, UX-DR12

### Epic 3: Migration Monitoring & Reporting
Users can track migration progress with per-entity-type breakdowns, view the completion summary (hero bar), inspect skipped/failed items with reasons, and retry failed items — all via polling.
**FRs covered:** FR27, FR28, FR29, FR30, FR31, FR32, FR33, FR34
**Additional:** AR7, AR10, AR14, AR15, UX-DR6, UX-DR7, UX-DR8, UX-DR9, UX-DR10, UX-DR11

### Epic 4: Production Deployment
The tool is deployed on AKS and accessible to the org team, with CI/CD automation for future releases.
**FRs covered:** None (infrastructure)
**Additional:** AR11, AR12

---

## Epic 1: Project Foundation & Authentication

Users can authenticate with their Jira API token and Rally API key, browse their accessible projects, and select a source/destination pair for migration.

### Story 1.1: Project Scaffolding & Development Environment

As a **developer**,
I want a fully configured monorepo with backend, frontend, database, and dev tooling,
So that I can begin building features on a solid foundation.

**Acceptance Criteria:**

**Given** a fresh clone of the repository
**When** I run `docker-compose up -d` and start the backend and frontend dev servers
**Then** PostgreSQL is running on port 5432, backend is serving on port 8000, and frontend on port 5173
**And** `GET /health` returns `{"status": "ok"}`
**And** `GET /health/db` returns `{"status": "ok"}` confirming PostgreSQL connectivity
**And** Alembic is initialized with migration scripts for `migrations`, `migration_items`, and `id_mappings` tables
**And** structlog is configured with JSON output format
**And** the frontend loads with Ant Design ConfigProvider using Optum brand colors (#FF612B primary)

*Covers: AR1, AR2, AR3, AR8, AR13, UX-DR1*

### Story 1.2: Token Validation & Session Management

As a **user**,
I want to enter my Jira API token and Rally API key and have them validated against the real APIs,
So that I know my credentials work before proceeding.

**Acceptance Criteria:**

**Given** a user submits a Jira API token and email
**When** the system calls `POST /api/auth/validate` with the credentials
**Then** the backend validates the token against Jira's API and returns success/failure per token
**And** the backend validates the Rally API key against Rally's WSAPI and returns success/failure
**And** on success, an HTTP-only cookie with a UUID session ID is set
**And** tokens are encrypted with Fernet and stored in the in-memory session dict
**And** the session expires after 30 minutes of inactivity

**Given** a user has an active session
**When** they call `DELETE /api/auth/session`
**Then** the session is destroyed and all stored tokens are cleared from memory

**Given** an IP address has failed authentication 5 times in 5 minutes
**When** they attempt another validation
**Then** the request is rejected with a rate limit error

*Covers: FR1, FR2, FR3, FR4, FR5, AR4, AR5*

### Story 1.3: Authentication Page

As a **user**,
I want a clean token entry form with inline validation feedback,
So that I can authenticate quickly and confidently.

**Acceptance Criteria:**

**Given** a user navigates to the app
**When** the Auth page loads
**Then** a 4-step wizard indicator is shown (Step 1: Authenticate is active)
**And** the form displays fields for Jira email, Jira API token, and Rally API key

**Given** a user pastes their credentials and submits
**When** validation completes successfully
**Then** green checkmarks appear next to each validated credential
**And** the user is automatically navigated to the Projects page (step 2)

**Given** a user submits invalid credentials
**When** validation fails for one or both tokens
**Then** inline error messages show which token failed and why
**And** the user can correct and resubmit without clearing valid fields

*Covers: FR1-3, UX-DR2, UX-DR3*

### Story 1.4: Project Discovery & Selection

As a **user**,
I want to browse my Jira and Rally projects and select a source/destination pair,
So that I can tell the system what to migrate and where.

**Acceptance Criteria:**

**Given** a user is authenticated with valid tokens
**When** they navigate to the Projects page
**Then** `GET /api/projects/jira` returns projects scoped by the user's Jira token
**And** `GET /api/projects/rally` returns projects scoped by the user's Rally API key
**And** both lists are displayed with search/filter capability

**Given** project lists are displayed
**When** the user selects one Jira project and one Rally project
**Then** both selections are stored in the app context
**And** the "Continue" button becomes enabled, navigating to the Preview page (step 3)

**Given** the user's token only grants access to 3 Jira projects
**When** the project list loads
**Then** only those 3 projects are shown (no projects the user can't access)

*Covers: FR6, FR7, FR8, FR9, UX-DR4*

---

## Epic 2: Migration Engine & Execution

Users can preview item counts for a selected Jira project, initiate a full migration, and have all entities correctly migrated to Rally with field mapping, hierarchy preservation, and checkpointing.

### Story 2.1: Migration Preview & Re-run Detection

As a **user**,
I want to see exactly how many items will be migrated before I commit,
So that I can verify the tool sees everything and make an informed decision.

**Acceptance Criteria:**

**Given** a user has selected a Jira project and Rally project
**When** they navigate to the Preview page
**Then** the system scans the Jira project and displays item counts by entity type (Epics, Stories, Bugs, Tasks, Sprints)
**And** the counts are shown using Ant Design Descriptions component

**Given** a previous migration exists for the same source/destination pair
**When** the Preview page loads
**Then** the system detects the previous migration via the `id_mappings` table
**And** displays "Previous migration: X items. New items found: Y"
**And** the user can choose to migrate only new items

**Given** no previous migration exists
**When** the Preview page loads
**Then** the full item count is displayed with a "Start Migration" button

*Covers: FR10, FR11, FR12, UX-DR5, UX-DR12*

### Story 2.2: Migration Engine Scaffold & Iteration Migration

As a **user**,
I want to start a migration and have my Jira Sprints migrated as Rally Iterations,
So that my team's sprint structure is preserved in Rally.

**Acceptance Criteria:**

**Given** a user clicks "Start Migration" on the Preview page
**When** `POST /api/migrations` is called
**Then** a new `migrations` record is created in PostgreSQL with status `in_progress`
**And** the user's encrypted Jira/Rally tokens are stored in the migration record
**And** a FastAPI BackgroundTask is launched to run the migration engine

**Given** the migration engine starts
**When** it processes the first phase (Iterations)
**Then** each Jira Sprint is extracted with start/end dates
**And** a corresponding Rally Iteration is created via pyral
**And** an `id_mappings` record is created for each Sprint→Iteration pair
**And** a `migration_items` record is created for each item with status `success`, `skipped`, or `failed`
**And** progress is checkpointed after each successfully migrated item

**Given** a Sprint migration fails
**When** the Rally API returns an error
**Then** the system retries with exponential backoff (1s, 2s, 4s — 3 attempts max)
**And** after exhaustion, the item is marked `failed` with the error message
**And** the engine continues to the next item

*Covers: FR13, FR19, FR35, FR36, FR37, AR6, AR9*

### Story 2.3: Feature & User Story Migration with Field Mapping

As a **user**,
I want my Jira Epics and Stories migrated to Rally Features and User Stories with all fields correctly mapped,
So that my backlog is accurately represented in Rally.

**Acceptance Criteria:**

**Given** Iterations have been migrated (phase 1 complete)
**When** the engine processes phase 2 (Features)
**Then** each Jira Epic is migrated to Rally PortfolioItem/Feature
**And** the Epic name, description (HTML via renderedFields), and other fields are mapped
**And** `id_mappings` and `migration_items` records are created

**Given** Features have been migrated (phase 2 complete)
**When** the engine processes phase 3 (User Stories)
**Then** each Jira Story is migrated to Rally HierarchicalRequirement
**And** the `PortfolioItem` field links to the parent Feature (via `id_mappings`)
**And** the `Iteration` field links to the correct Rally Iteration (via `id_mappings`)
**And** field mapping is applied:
- Jira Story Points → Rally PlanEstimate (FR21)
- Jira Status → Rally ScheduleState (FR22)
- Jira Priority → Rally Priority (FR23)
- Jira Assignee → Rally Owner by user lookup (FR24)
- Jira Labels → Rally Tags (FR25)

**Given** a Story's parent Epic was not in scope (different project)
**When** the engine encounters an orphaned Story
**Then** the Story is migrated without a parent Feature link
**And** a `migration_items` record is created with status `success` and a note about missing parent

*Covers: FR15, FR16, FR20, FR21, FR22, FR23, FR24, FR25*

### Story 2.4: Defect & Task Migration

As a **user**,
I want my Jira Bugs and Tasks migrated to Rally Defects and Tasks with correct parent relationships,
So that my complete work item hierarchy is preserved.

**Acceptance Criteria:**

**Given** User Stories have been migrated (phase 3 complete)
**When** the engine processes phase 4 (Defects)
**Then** each Jira Bug is migrated to Rally Defect
**And** field mapping is applied (priority, status, assignee, description)
**And** the Defect is linked to the correct Iteration

**Given** Defects have been migrated (phase 4 complete)
**When** the engine processes phase 5 (Tasks)
**Then** each Jira Task and Sub-task is migrated to Rally Task
**And** the Task is linked to its parent User Story (via `id_mappings`)

**Given** a Task's parent Story failed to migrate
**When** the engine encounters the orphaned Task
**Then** the Task is marked as `skipped` with reason "Parent story not migrated"

**Given** all 5 phases complete
**When** the migration finishes
**Then** the migration status is updated to `completed`
**And** the encrypted tokens are deleted from the migration record

*Covers: FR17, FR18, FR20, AR9*

### Story 2.5: Idempotency & Incremental Migration

As a **user**,
I want to re-run a migration without creating duplicates and migrate only new items,
So that I can safely sync additional items added to Jira after my initial migration.

**Acceptance Criteria:**

**Given** a migration has been completed previously for a source/destination pair
**When** the user starts a new migration for the same pair
**Then** the system queries `id_mappings` to identify already-migrated items
**And** only new (unmigrated) items are processed
**And** existing Rally items are not modified or duplicated

**Given** a re-run migration is in progress
**When** an item's Jira key already exists in `id_mappings`
**Then** the item is skipped with status `skipped` and reason "Already migrated"

**Given** a migration was interrupted (process restart)
**When** the user re-starts the migration
**Then** the system resumes from the last checkpoint
**And** items already marked `success` in `migration_items` are not re-processed

*Covers: FR14, FR26, FR36*

---

## Epic 3: Migration Monitoring & Reporting

Users can track migration progress with per-entity-type breakdowns, view the completion summary (hero bar), inspect skipped/failed items with reasons, and retry failed items — all via polling.

### Story 3.1: Migration Status API & Polling

As a **user**,
I want the migration status endpoint to return granular progress data,
So that the frontend can display real-time progress by polling.

**Acceptance Criteria:**

**Given** a migration is in progress
**When** the frontend calls `GET /api/migrations/{id}`
**Then** the response includes the polling response schema:
- `status` (in_progress, completed, failed)
- `current_entity_type` and `current_item_key`
- `progress.overall` with `completed` and `total` counts
- `progress.by_entity_type` with per-type `completed`, `total`, `failed`, `skipped` counts

**Given** a migration has completed
**When** the status endpoint is called
**Then** `status` is `completed` and `completed_at` is populated
**And** all entity type counts reflect final totals

**Given** the user closes the browser and returns later
**When** they navigate to `/migration/{id}`
**Then** the current migration state is fetched from PostgreSQL and displayed correctly
**And** if still in progress, polling resumes automatically

*Covers: FR27, FR29, FR30, AR7, AR10*

### Story 3.2: Migration Progress UI

As a **user**,
I want to see visual progress of my migration with per-entity-type breakdowns,
So that I know exactly what's happening without needing to watch constantly.

**Acceptance Criteria:**

**Given** a migration is in progress
**When** the MigrationPage renders
**Then** React Query polls `GET /api/migrations/{id}` every 5 seconds via `refetchInterval`
**And** an overall progress bar shows total items completed out of total
**And** per-entity-type segments show individual progress (e.g., "Stories 145/234")
**And** entity type segments activate in sequence as each phase begins

**Given** an item is currently being migrated
**When** the polling response includes `current_entity_type` and `current_item_key`
**Then** a live indicator shows "Migrating UserStory AUTH-342..." below the progress bar

**Given** the migration is progressing slowly on one item
**When** the progress bar hasn't moved for several poll cycles
**Then** the current item indicator still updates to show the system is active (not frozen)

**Given** progress updates are rendered
**When** a screen reader is active
**Then** ARIA live regions announce progress changes

*Covers: FR27, FR28, AR14, AR15, UX-DR6, UX-DR7, UX-DR11*

### Story 3.3: Migration Report & Hero Bar

As a **user**,
I want to see a completion summary that proves nothing was missed,
So that I have full confidence in the migration results.

**Acceptance Criteria:**

**Given** a migration has completed
**When** the MigrationPage transitions to the report view
**Then** the HeroBar displays a stacked horizontal bar: green (success) + amber (skipped) + red (failed) = 100% of total items
**And** the bar visually proves complete accounting

**Given** the report is displayed
**When** the user views the summary
**Then** `GET /api/migrations/{id}/report` returns per-entity-type counts (success, skipped, failed)
**And** a summary table shows counts per entity type using Ant Design Table

**Given** items were skipped
**When** the user expands the skipped items section
**Then** each skipped item shows its Jira key, entity type, and skip reason

**Given** items failed
**When** the user expands the failed items section
**Then** each failed item shows its Jira key, entity type, and actionable error message

**Given** accessibility requirements
**When** the report renders
**Then** all colors meet 4.5:1 contrast ratio and semantic colors are paired with text labels (never color-alone)

*Covers: FR31, FR32, FR33, UX-DR8, UX-DR9, UX-DR11*

### Story 3.4: Retry Failed Items

As a **user**,
I want to retry only the failed items without re-running the entire migration,
So that I can fix issues and complete the migration without starting over.

**Acceptance Criteria:**

**Given** a migration report shows failed items
**When** the user clicks "Retry Failed Items"
**Then** `POST /api/migrations/{id}/retry` is called
**And** a new BackgroundTask re-attempts only items with status `failed` in `migration_items`
**And** the migration status returns to `in_progress`

**Given** a retry is in progress
**When** the frontend polls the status
**Then** the same progress/accounting pattern is displayed (progress bars, current item indicator)
**And** only the failed items appear in the total count

**Given** a retried item now succeeds
**When** the item is created in Rally
**Then** its `migration_items` status updates from `failed` to `success`
**And** an `id_mappings` record is created

**Given** a retried item fails again
**When** all retry attempts are exhausted
**Then** the item remains `failed` with updated error message
**And** the user can retry again after fixing the underlying issue

*Covers: FR34, UX-DR10*

---

## Epic 4: Production Deployment

The tool is deployed on AKS and accessible to the org team, with CI/CD automation for future releases.

### Story 4.1: Docker & Kubernetes Deployment

As a **team member**,
I want jira2rally deployed on AKS and accessible via the org network,
So that anyone on the team can use it without running it locally.

**Acceptance Criteria:**

**Given** the codebase is ready for deployment
**When** Docker images are built
**Then** the backend Dockerfile produces a Python production image with uvicorn
**And** the frontend Dockerfile uses multi-stage build (npm build → Nginx serving static files)
**And** both images build successfully and pass health checks

**Given** Kubernetes manifests exist in `k8s/`
**When** `kubectl apply -f k8s/` is run against the AKS cluster
**Then** backend Deployment, Service, ConfigMap, and Secret are created
**And** frontend Deployment and Service are created
**And** Namespace is created for isolation
**And** liveness probe hits `/health` and readiness probe hits `/health/db`
**And** the frontend is accessible via the cluster's ingress/service URL

*Covers: AR12*

### Story 4.2: CI/CD Pipeline with GitHub Actions

As a **developer**,
I want automated CI/CD so that every PR is tested and deployments are repeatable,
So that I can ship changes confidently without manual build steps.

**Acceptance Criteria:**

**Given** a PR is opened against the main branch
**When** GitHub Actions CI workflow triggers
**Then** backend linting and pytest run
**And** frontend linting and Vitest run
**And** both Docker images build successfully
**And** the workflow reports pass/fail status on the PR

**Given** a merge to main occurs
**When** GitHub Actions deploy workflow triggers
**Then** Docker images are built and tagged
**And** images are pushed to the container registry
**And** Kubernetes manifests are applied to AKS

*Covers: AR11*
