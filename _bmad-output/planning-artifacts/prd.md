---
stepsCompleted: [step-01-init, step-02-discovery, step-02b-vision, step-02c-executive-summary, step-03-success, step-04-journeys, step-05-domain, step-06-innovation, step-07-project-type, step-08-scoping, step-09-functional, step-10-nonfunctional, step-11-polish, step-12-complete]
releaseMode: phased
classification:
  projectType: web_app
  domain: general
  complexity: medium
  projectContext: greenfield
  techStack: React frontend + Python backend
inputDocuments: [_bmad-output/planning-artifacts/research/technical-jira-to-rally-migration-research-2026-05-03.md]
workflowType: 'prd'
documentCounts:
  briefs: 0
  research: 1
  brainstorming: 0
  projectDocs: 0
---

# Product Requirements Document - jira2rally

**Author:** Neeraj
**Date:** 2026-05-03

## Executive Summary

Jira2Rally is a self-service web application that enables teams to migrate project data from Atlassian Jira to Broadcom Rally through a browser-based interface. Users authenticate with their own Jira API tokens and Rally API keys, which naturally scopes visibility to only the projects they're authorized to access. The application eliminates the current manual, error-prone process of recreating work items across systems — replacing hours of copy-paste with a guided, observable migration flow.

Deployed on Azure Kubernetes Service (AKS), the tool supports repeated migrations across multiple teams and projects. Users select a source Jira project and destination Rally project, configure entity mappings, and initiate migration with real-time progress visibility. Migrations are re-runnable, allowing teams to incrementally sync new items as they appear in Jira.

### What Makes This Special

- **Token-as-permission model** — No separate RBAC or SSO integration needed. Each user's Jira/Rally tokens naturally enforce access boundaries, making the tool self-service from day one.
- **Real-time migration visibility** — Live progress feedback (not a black-box batch job) so users know exactly what's happening and can act on errors immediately.
- **Re-runnable and incremental** — Migrations are idempotent and can be re-executed safely, handling new items added after an initial migration.
- **Zero free alternatives exist** — The market only serves Rally-to-Jira; this tool fills a genuine unmet need for teams moving in the opposite direction.

## Project Classification

- **Project Type:** Web Application (React frontend + Python backend)
- **Domain:** Enterprise Tooling (Agile project management migration)
- **Complexity:** Medium — dual-API integration, real-time WebSocket updates, AKS deployment
- **Project Context:** Greenfield
- **Deployment:** Azure Kubernetes Service (AKS)

## Success Criteria

### User Success

- Users have **full confidence nothing was missed** — migration report shows 100% item accounting (migrated, skipped with reason, or failed with explanation)
- Users can verify migration completeness through a summary dashboard showing source vs destination counts by entity type
- Migration of a typical project (~1000 items) completes without requiring manual intervention
- Users can identify and resolve any failed items without re-running the entire migration

### Business Success

- Adopted by immediate org teams within first month of deployment
- Eliminates manual Jira-to-Rally migration effort entirely — zero copy-paste workflows remaining
- Reduces migration time from days (manual) to hours (automated) for a 1000-item project
- Positive feedback from team members on ease of use (no training needed beyond initial walkthrough)

### Technical Success

- 100% entity accounting — every Jira item is either successfully migrated, intentionally skipped, or logged as failed with actionable error
- Idempotent re-runs — re-executing a migration does not create duplicates
- Handles projects up to 1000+ items reliably
- Deployed and accessible on AKS with reasonable availability (standard business hours)
- Real-time progress updates with no stale/frozen UI states

### Measurable Outcomes

| Metric | Target |
|---|---|
| Migration completeness | 100% item accounting (success + skip + fail = total) |
| Data accuracy | 98%+ fields correctly mapped |
| Duplicate prevention | 0 duplicates on re-run |
| Typical migration time (1000 items) | < 2 hours |
| User errors requiring support | < 1 per migration |

## Product Scope

### MVP - Minimum Viable Product

- User token-based authentication (Jira API token + Rally API key)
- Browse and select source Jira project (scoped by user's token)
- Browse and select destination Rally project (scoped by user's token)
- Migrate core entities: Epics→Features, Stories→UserStories, Bugs→Defects, Tasks→Tasks, Sprints→Iterations
- Real-time progress indicator during migration
- Migration summary report (success/skip/fail counts per entity type)
- Idempotent re-run capability (detect already-migrated items)
- Deployed on AKS

### Growth Features (Post-MVP)

- Attachment and comment migration
- Custom field mapping configuration UI
- Migration history and audit log
- Incremental sync (only new/changed items since last run)
- Bulk project migration (queue multiple projects)
- Migration templates (save and reuse mapping configurations)

### Vision (Future)

- Bidirectional sync (Rally→Jira)
- Scheduled automated migrations
- Organization-wide migration dashboard for leadership visibility
- Support for additional source/target systems (Azure DevOps, GitHub Issues)

## User Journeys

### Journey 1: Priya's First Migration (Happy Path)

**Who:** Priya, a Scrum Master at Optum, has been told her team is moving from Jira to Rally next sprint. She has 3 weeks of backlog, 2 active sprints, and 847 items across stories, bugs, and tasks.

**Opening Scene:** Priya dreads the migration. Last time her colleague did this manually, it took 4 days and they still missed 30+ items. She opens jira2rally in her browser.

**Rising Action:**
1. She enters her Jira API token and Rally API key on the credentials screen
2. The app loads her Jira projects — she sees only the ones her token grants access to
3. She selects her team's project "AUTH-Platform"
4. She picks the destination Rally project from the list her Rally token can access
5. The app shows a preview: "847 items found — 12 Epics, 234 Stories, 89 Bugs, 512 Tasks, 3 Sprints"
6. She clicks "Start Migration"

**Climax:** Real-time progress streams in — she watches items appear in Rally one by one. "Migrating Story 145/234... Migrating Bug 67/89..." After ~90 minutes, the summary appears: 847/847 accounted for. 841 migrated, 6 skipped (orphaned sub-tasks with no parent).

**Resolution:** Priya checks Rally — everything's there. Sprints, stories nested under the right epics, story points preserved. She shares the link with her team. What would have been 4 days of pain took a lunch break.

### Journey 2: Priya Re-runs After New Items (Re-run Path)

**Opening Scene:** Two weeks later, 15 new stories were added in Jira before the team fully transitioned. Priya opens jira2rally again.

**Rising Action:**
1. She enters the same credentials and selects the same source/destination projects
2. The app detects this project was previously migrated — shows: "Previous migration: 841 items. New items found: 15"
3. She clicks "Migrate New Items"

**Climax:** Only the 15 new items are processed. No duplicates created. Progress shows "15/15 complete" in under 2 minutes.

**Resolution:** Priya confirms the new stories landed in Rally under the correct epic and iteration. Zero manual work.

### Journey 3: Priya Handles Failures (Error Recovery)

**Opening Scene:** Priya migrates a different project — "Payment-Service" — with 1,100 items. The migration completes but the report shows: "1,089 migrated, 8 skipped, 3 failed."

**Rising Action:**
1. She clicks into the migration report details
2. **Skipped items:** 8 sub-tasks whose parent stories were in a different Jira project (not in scope) — clear explanation shown
3. **Failed items:** 3 stories failed because they reference a Rally custom field that doesn't exist yet — error message: "Custom field 'Compliance-Tag' not found in Rally project"
4. She creates the missing custom field in Rally

**Climax:** She hits "Retry Failed Items" — the 3 stories are re-attempted and succeed.

**Resolution:** Final report: 1,092 migrated, 8 intentionally skipped. 100% accounted for. Priya exports the report for her records.

### Journey Requirements Summary

| Journey | Capabilities Revealed |
|---|---|
| First Migration (Happy Path) | Token input, project browsing, migration preview, real-time progress, summary report |
| Re-run (Incremental) | Previous migration detection, diff calculation, incremental migration, duplicate prevention |
| Error Recovery | Detailed failure reporting, skip reasons, retry mechanism, exportable report |

**Core capabilities needed across all journeys:**
- Credential management (token input + validation)
- Project listing (scoped by token permissions)
- Migration preview (item counts by type)
- Real-time progress streaming
- Migration report with full accounting
- Re-run detection and incremental support
- Retry failed items
- Exportable migration report

## Web Application Specific Requirements

### Project-Type Overview

Jira2Rally is a React SPA frontend communicating with a Python REST API backend. The application is internal-facing (no public internet exposure), deployed on AKS, and accessed by team members within the organization's network.

### Technical Architecture Considerations

**Frontend:**
- React SPA (single-page application)
- WebSocket connection for real-time migration progress streaming
- WebSocket disconnect handling: auto-reconnect with exponential backoff, visible "Reconnecting..." indicator, no lost events (server buffers missed messages)
- Tokens stored in encrypted session storage; cleared on logout or session timeout (30 min inactivity)
- Safe-to-close: migrations continue server-side regardless of browser state; user can return to see progress/results

**Backend:**
- Python REST API (FastAPI recommended over Flask for native async/WebSocket support)
- Async task processing via Celery with Redis broker
- WebSocket endpoint for progress broadcasting with message buffering for disconnected clients
- Stateless API design — all migration state in PostgreSQL
- Backpressure handling: internal queue limits Rally API calls to 10 concurrent (below 12 max) with FIFO ordering; preview/list requests get reserved capacity

**Data Layer:**
- PostgreSQL for migration state tracking (ID mappings, progress, history) — not SQLite (incompatible with multi-replica scaling)
- Migration checkpointing: progress saved after each successful item; resumable from last checkpoint on failure
- Audit log: who migrated what, when, source/destination, item counts, errors

**Session & Token Lifecycle:**
- User authenticates by providing Jira token + Rally API key
- Backend validates tokens against respective APIs on entry
- Server-side session with 30-minute inactivity timeout
- If token expires mid-migration: migration continues using stored token; user re-authenticates only for new actions
- On session loss: user re-enters tokens but migration state persists — they can view in-progress/completed migrations

### Error Handling & Resilience

| Scenario | Behavior |
|---|---|
| Rally API timeout mid-migration | Retry with exponential backoff (3 attempts); mark item as failed after exhaustion |
| Jira API unavailable | Pause extraction; resume automatically when available; timeout after 5 min → fail migration |
| WebSocket disconnect | Client auto-reconnects; server buffers events; client catches up on reconnect |
| Partial migration failure | Already-migrated items are committed; failed items logged; migration resumable |
| Browser tab closed mid-migration | Migration continues server-side; user sees results on return |
| Token expiry during migration | Migration uses original validated token; re-auth only needed for new operations |

### Browser Support

| Browser | Version |
|---|---|
| Chrome | Latest 2 versions |
| Edge | Latest 2 versions |
| Firefox | Latest 2 versions |

### Responsive Design

- Desktop-first design (primary use case is desktop browser)
- Minimum viewport: 1280px
- No mobile/tablet optimization required

### Performance Targets

| Metric | Target | Conditions |
|---|---|---|
| Initial page load | < 3 seconds | Cold start, no cache |
| Project list fetch | < 5 seconds | Up to 100 projects |
| Migration preview | < 10 seconds | Up to 1000 items |
| WebSocket message delivery | < 1 second | Server to client, connected state |
| API response (non-migration) | < 500ms | List, status, report endpoints |

### Accessibility

- Semantic HTML, keyboard navigation, ARIA labels on interactive elements
- Sufficient color contrast (4.5:1 minimum)
- Screen-reader compatible progress updates (ARIA live regions)

### Deployment & Operations

- Containerized (Docker) on AKS with Kubernetes manifests
- Health check endpoints: `/health` (app), `/health/db` (PostgreSQL), `/health/ready` (dependencies)
- Kubernetes liveness + readiness probes
- Single replica for MVP; horizontal scaling of Celery workers for future growth
- Structured logging (JSON) for observability

## Project Scoping & Phased Development

### MVP Strategy & Philosophy

**MVP Approach:** Problem-solving MVP — deliver the core migration capability that eliminates manual work. Everything else is enhancement.
**Resource:** Solo developer (Neeraj)
**Timeline implication:** Solo build means ruthless prioritization. Every feature must earn its place in MVP.

### MVP Feature Set (Phase 1)

**Core User Journeys Supported:**
- Journey 1: First Migration (Happy Path) — full support
- Journey 2: Re-run (Incremental) — full support
- Journey 3: Error Recovery — basic support (retry failed items, skip reasons)

**Must-Have Capabilities:**
- Token-based authentication (Jira API token + Rally API key) with server-side session
- Project listing (scoped by user's tokens)
- Migration preview (item counts by entity type)
- Core entity migration: Epics→Features, Stories→UserStories, Bugs→Defects, Tasks→Tasks, Sprints→Iterations
- Real-time progress via WebSocket (with reconnect handling)
- Migration summary report (success/skip/fail per entity type)
- Idempotent re-run (detect already-migrated items, migrate only new)
- Retry failed items
- Migration checkpointing and resumability
- Error handling with exponential backoff
- PostgreSQL state tracking
- Deployed on AKS (single replica)

### Post-MVP Features

**Phase 2 (Growth):**
- Attachment migration
- Comment migration (ConversationPosts)
- Custom field mapping configuration UI
- Migration history and audit log UI
- Incremental sync (changed items since last run)
- Exportable migration report (CSV/PDF)

**Phase 3 (Vision):**
- Bulk project migration (queue multiple)
- Migration templates (save/reuse mapping configs)
- Bidirectional sync (Rally→Jira)
- Scheduled automated migrations
- Org-wide migration dashboard

### Risk Mitigation Strategy

**Technical Risks:**

| Risk | Impact | Mitigation |
|---|---|---|
| Rally single-object API bottleneck | 1000 items ≈ 1-2 hours | Set expectations in UI; run async; checkpoint progress |
| Token expiry mid-long-migration | Stalled migration | Store validated token server-side for migration duration |
| Field mapping inaccuracy | Data quality issues | Start with fixed mapping (research-validated); custom mapping is Phase 2 |
| pyral library limitations | Blocked on edge cases | Test early with real Rally workspace; fallback to raw HTTP if needed |

**Resource Risks:**

| Risk | Mitigation |
|---|---|
| Solo developer bandwidth | Strict MVP — no scope creep; fixed entity mapping only in v1 |
| Unfamiliar with React | Use simple component library (e.g., Ant Design or MUI) to accelerate UI |
| AKS deployment complexity | Use standard Helm charts; keep infra simple for MVP |

## Functional Requirements

### Authentication & Session Management

- FR1: User can enter and validate a Jira API token
- FR2: User can enter and validate a Rally API key
- FR3: System validates tokens against respective APIs and reports success/failure
- FR4: User session persists across page navigation within timeout period (30 min inactivity)
- FR5: User can log out and clear all stored credentials

### Project Discovery

- FR6: User can view a list of Jira projects accessible via their token
- FR7: User can view a list of Rally projects accessible via their API key
- FR8: User can select one source Jira project for migration
- FR9: User can select one destination Rally project for migration

### Migration Preview

- FR10: System can scan a selected Jira project and display item counts by entity type (Epics, Stories, Bugs, Tasks, Sprints)
- FR11: System can detect if a previous migration exists for the selected source/destination pair
- FR12: System can calculate and display the count of new (unmigrated) items when a previous migration exists

### Migration Execution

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

### Real-Time Progress

- FR27: User can view real-time migration progress (items completed / total, by entity type)
- FR28: System displays current item being migrated
- FR29: User can close the browser and return later to view migration status/results
- FR30: System indicates WebSocket connection status (connected/reconnecting)

### Migration Reporting

- FR31: User can view a migration summary report showing success/skip/fail counts per entity type
- FR32: User can view details of skipped items with skip reasons
- FR33: User can view details of failed items with error messages
- FR34: User can retry failed items without re-running the entire migration

### Migration State & Resumability

- FR35: System checkpoints progress after each successfully migrated item
- FR36: System can resume a failed/interrupted migration from the last checkpoint
- FR37: System maintains an ID mapping between Jira issue keys and Rally Object IDs

## Non-Functional Requirements

### Performance

- NFR1: API responses (non-migration endpoints) return within 500ms under normal load
- NFR2: Project list retrieval completes within 5 seconds for up to 100 projects
- NFR3: Migration preview (item scan) completes within 10 seconds for up to 1000 items
- NFR4: WebSocket progress messages delivered to connected clients within 1 second of server-side event
- NFR5: Initial page load completes within 3 seconds (cold start, no cache)
- NFR6: Migration throughput processes a minimum of 8-10 items per minute (constrained by Rally single-object API)

### Security

- NFR7: API tokens are never logged in plaintext in application logs
- NFR8: Tokens stored server-side are encrypted at rest during session lifetime
- NFR9: Sessions expire after 30 minutes of inactivity
- NFR10: All client-server communication uses TLS encryption (HTTPS/WSS)
- NFR11: No credentials are persisted beyond session lifetime (no database storage of tokens)
- NFR12: Failed authentication attempts are rate-limited to prevent brute-force against external APIs

### Reliability

- NFR13: A migration that fails mid-execution does not lose already-migrated items (committed as they go)
- NFR14: System recovers from transient Rally/Jira API failures via retry with exponential backoff (up to 3 attempts)
- NFR15: WebSocket disconnection does not cause loss of progress events (server buffers for reconnecting clients)
- NFR16: System remains operational for migration execution even if the user's browser disconnects
- NFR17: Migration checkpoints survive application restart (state persisted in database)

### Integration

- NFR18: System handles Jira API rate limits gracefully (back off and retry, no data loss)
- NFR19: System stays within Rally's concurrent request limit (max 10 concurrent, below 12 hard limit)
- NFR20: System tolerates Jira API response times up to 30 seconds per request before timeout
- NFR21: System handles Rally API response times up to 30 seconds per request before timeout
- NFR22: System gracefully handles external API version changes with clear error messaging

### Accessibility

- NFR23: All interactive elements are keyboard-navigable
- NFR24: Color contrast meets WCAG 4.5:1 minimum ratio
- NFR25: Progress updates use ARIA live regions for screen reader compatibility
