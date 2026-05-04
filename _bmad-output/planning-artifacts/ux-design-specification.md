---
stepsCompleted: [1, 2, 3, 4, 5, 6, 7, 8]
inputDocuments: [_bmad-output/planning-artifacts/prd.md, _bmad-output/planning-artifacts/research/technical-jira-to-rally-migration-research-2026-05-03.md]
---

# UX Design Specification jira2rally

**Author:** Neeraj
**Date:** 2026-05-03

---

## Executive Summary

### Project Vision

A self-service migration tool where users authenticate with their own Jira/Rally tokens, select source and destination projects, and watch items flow from Jira to Rally in real-time. Deployed on AKS for internal org access, the tool replaces days of manual copy-paste with a guided, observable, re-runnable migration flow. The token-as-permission model eliminates any need for admin provisioning — users see only what their tokens grant.

### Target Users

Scrum Masters and team leads at Optum who need to move their team's project data from Jira to Rally. They are tech-savvy enough to possess API tokens but are not engineers — they want a guided, no-code experience that requires zero training beyond the interface itself. They work on desktop browsers during standard business hours.

### Key Design Challenges

- **Long-running operations** — Migrations take 1-2 hours for 1000 items. The UI must keep users confident nothing is stuck, without demanding constant attention. Progress must feel alive even when individual items take seconds each.
- **Error transparency without overwhelm** — Users need to understand what failed and why, but a wall of error messages will paralyze them. Progressive disclosure is essential: summary first, details on demand.
- **Re-run confidence** — Users must trust that hitting "migrate" again won't create duplicates. The UI needs to clearly communicate what's already migrated vs. what's new, before any action is taken.

### Design Opportunities

- **"Nothing was missed" dashboard** — The killer moment is seeing 100% accounting (success + skip + fail = total). This is the hero screen that delivers user confidence.
- **Zero-training onboarding** — Token entry → project pick → preview → go. Four steps, no documentation needed. The linear flow IS the training.
- **Return-and-check pattern** — Since migrations run server-side, the "come back later and see results" experience can feel like checking a package delivery — satisfying, not anxious.

## Core User Experience

### Defining Experience

The core experience is a **four-step linear flow**: authenticate → select projects → preview → migrate. Every screen exists to move the user one step closer to a completed migration. The product's value is delivered in the migration summary — the moment users see 100% item accounting and know nothing was missed.

The secondary experience is the **return visit**: user comes back to check progress or re-run for new items. This must feel instant and familiar — same project pair, recognized state, clear diff of what's new.

### Platform Strategy

- Desktop-first web SPA (React), accessed via internal network on AKS
- Mouse/keyboard interaction only — minimum 1280px viewport
- No offline capability needed — requires live API access to Jira and Rally
- No mobile optimization — migration is a deliberate desktop task
- Browser-agnostic: Chrome, Edge, Firefox (latest 2 versions)

### Effortless Interactions

- **Token entry** — paste and go. Validation happens inline; no separate "connect" step.
- **Project selection** — filtered lists scoped by token permissions. No searching through projects the user can't access.
- **Duplicate prevention** — invisible to the user. Re-runs just work. No toggles, no "overwrite" confirmations.
- **Previous migration detection** — automatic. App recognizes the source/destination pair and surfaces what's already done vs. what's new.
- **Browser independence** — close the tab, come back tomorrow. Migration state is server-side. No "don't close this window" warnings.

### Critical Success Moments

1. **Preview confidence** — "847 items found: 12 Epics, 234 Stories, 89 Bugs, 512 Tasks, 3 Sprints." User trusts the tool sees everything before committing.
2. **Live progress** — Items ticking by in real-time with entity type and count. User trusts it's working without needing to watch constantly.
3. **The hero screen** — Migration summary showing success + skip + fail = total. 100% accounting. This is the product's defining moment.
4. **Re-run trust** — "Previous migration: 841 items. New items found: 15." User knows exactly what will happen before clicking.
5. **Error clarity** — Failed items show actionable reasons, not stack traces. "Custom field 'Compliance-Tag' not found in Rally project" — user can fix this themselves.

### Experience Principles

1. **Confidence over speed** — Every screen should increase user confidence that the migration will be complete and correct. Show counts, show previews, show accounting.
2. **Progressive disclosure** — Summary first, details on demand. The happy path is simple; complexity only appears when users need it (error details, skip reasons).
3. **Linear simplicity** — One path forward, no branching workflows. The flow IS the training. No documentation, no tutorials needed.
4. **Invisible reliability** — Idempotency, checkpointing, server-side execution — users benefit from these without knowing they exist. The UI never surfaces infrastructure.

## Desired Emotional Response

### Primary Emotional Goals

- **Confidence** — Users feel certain the migration is complete, correct, and safe to repeat. This is the dominant emotion across the entire experience.
- **Relief** — The tool exists and works. What used to take days of dread now takes a lunch break.
- **Agency** — When things go wrong, users feel empowered to act, not helpless.

### Emotional Journey Mapping

| Stage | From (manual process) | To (jira2rally) |
|---|---|---|
| Before starting | Dread, anxiety | Relief — "there's a tool for this" |
| Token entry | — | Control — "I decide what's accessible" |
| Preview | — | Trust — "it sees everything" |
| During migration | Tedium, fear of mistakes | Calm productivity — "it's handling it" |
| After completion | Lingering doubt | Certainty — "100% accounted for" |
| On error | Panic, helplessness | Agency — "I can fix this and retry" |
| Re-run | Anxiety about duplicates | Trust — "it knows what's already done" |

### Micro-Emotions

- **Confidence over confusion** — Every screen answers "what's happening?" without the user needing to ask
- **Trust over skepticism** — Show the math: success + skip + fail = total. Verifiable, not claimed.
- **Calm over anxiety** — Long operations feel steady, not frozen. Progress is alive.
- **Accomplishment over frustration** — The summary screen is a victory moment, not a chore completion.

### Design Implications

- Confidence → Show item counts at every stage. Preview before action. Full accounting after.
- Calm → Progress animation is steady, not frantic. No flashing alerts. No "urgent" red unless truly failed.
- Agency → Error messages are actionable sentences, not codes. "Custom field 'X' not found in Rally" tells the user what to fix.
- Trust → Re-run screen explicitly states what will happen ("15 new items will be migrated, 841 existing items will not be touched") before the user commits.

### Emotional Design Principles

1. **Show the math** — Confidence comes from verifiable accounting, not reassuring words. Numbers > adjectives.
2. **Calm over flashy** — This is a business tool for a stressful moment. The UI should feel like a competent colleague, not a hyped-up dashboard.
3. **Actionable errors** — Every failure state tells the user what happened AND what they can do next. Never leave them stranded.
4. **No surprises on re-run** — Before any action, show exactly what will change. Predictability builds trust.

## UX Pattern Analysis & Inspiration

### Inspiring Products Analysis

**CI/CD Pipeline UIs (GitHub Actions, Vercel):**
- Segmented progress by phase — not one monolithic bar, but distinct stages (extract → transform → load per entity type)
- Each segment shows its own count (45/234 Stories)
- Green/amber/red per segment — instant visual health check without reading numbers
- Safe to leave and return — progress persists and catches you up

**File sync tools (Dropbox, cloud migration dashboards):**
- Overall progress bar (% complete) plus current item detail below
- Time estimation that adjusts as it learns actual throughput
- "X items remaining" gives users a mental model of scale left

### Transferable UX Patterns

**Multi-segment progress:**
- One overall progress bar for the entire migration
- Below it, per-entity-type progress (Epics 12/12, Stories 145/234, Bugs 0/89...)
- Entity types activate in sequence — gives a sense of phases completing

**Live counter pattern:**
- "Migrating Story 145 of 234..." as a subtitle under the progress bar
- Ticking number proves the system is alive even when the bar barely moves on large sets

**Completion accounting bar:**
- On the summary screen, a stacked horizontal bar: green (success) + yellow (skipped) + red (failed) = 100% of total
- Visual proof that everything was accounted for — the "hero bar"

### Anti-Patterns to Avoid

- **Indeterminate spinners for known-quantity work** — We know the total item count. Never show a spinner when we can show a real bar.
- **Single percentage with no context** — "47%" means nothing without "234 of 500 items"
- **Progress bars that jump or freeze** — Must tick steadily. If Rally is slow on one item, show "waiting on item X..." rather than a frozen bar.
- **Red/error styling for non-critical info** — Reserve red for actual failures. Skipped items are informational (amber/grey), not alarming.

### Design Inspiration Strategy

**Adopt:**
- Multi-segment progress bars with per-entity-type breakdown
- Live "current item" indicator to prove liveness
- Stacked completion bar on summary (success/skip/fail)
- Green checkmarks on completed phases

**Adapt:**
- CI/CD phase model → simplify to entity-type segments (not arbitrary pipeline stages)
- Time estimation → show only after first entity type completes (enough data to estimate)

**Avoid:**
- Indeterminate spinners anywhere we know the total
- Overly animated/flashy progress (calm over flashy principle)
- Log-stream style output (users aren't engineers reading build logs)

## Design System Foundation

### Design System Choice

**Ant Design (antd)** — React component library for enterprise web applications.

### Rationale for Selection

- **Enterprise-ready components** — Progress, Table, Steps, Card, Form, and List components map directly to jira2rally's screens with minimal customization
- **Solo developer speed** — Comprehensive out-of-the-box components eliminate the need to build common patterns from scratch
- **Internal tool aesthetic** — Professional, clean defaults appropriate for a shared org tool. No brand customization needed.
- **Accessibility built-in** — ARIA support, keyboard navigation, and proper focus management included by default
- **Data-heavy UI strength** — Excellent table rendering, filtering, and pagination for migration reports and item lists

### Implementation Approach

- Use Ant Design components directly for standard interactions (forms, buttons, tables, modals)
- Leverage `Progress` component for multi-segment migration progress bars
- Use `Steps` component for the linear authentication → select → preview → migrate flow
- Use `Table` component for migration report detail views (skipped/failed items)
- Use `Descriptions` component for migration preview (item counts by type)
- Minimal custom CSS — only override for migration-specific visualizations (stacked accounting bar)

### Customization Strategy

- **Theme tokens only** — Adjust primary color and border-radius via Ant Design's ConfigProvider. No deep component overrides.
- **One custom component** — The "hero bar" (stacked success/skip/fail accounting bar) will be a custom component built on top of Ant's Progress.
- **No custom design language** — Accept Ant Design's defaults. This is an internal tool; visual distinctiveness adds no value and costs development time.

## Detailed Core Experience

### Defining Experience

"Select source and destination, hit migrate, watch everything move, verify nothing was missed." The entire product value is delivered through this single flow. Every screen either prepares for migration, shows migration happening, or proves migration succeeded.

### User Mental Model

Users approach this as a **file copy** operation: source → destination → verify. They expect:
- To see what will be moved before it moves
- To watch it happening in real-time
- To verify completeness after it's done
- To retry if something went wrong

They do NOT expect: configuration wizards, mapping editors, scheduling interfaces, or admin panels. Those are Phase 2+ concerns.

### Success Criteria

- Users never need to ask "is it working?" — the UI answers continuously
- Users never need to ask "did it finish?" — completion is unmistakable
- Users never need to ask "was anything missed?" — accounting is the hero element
- Users can explain the tool to a colleague in one sentence
- First-time use requires zero documentation

### Novel UX Patterns

None required. The product uses entirely established patterns:
- **Wizard/stepper** for linear flow (Ant Design Steps)
- **Progress bars** for long operations (Ant Design Progress)
- **Tables** for detailed reports (Ant Design Table)
- **Cards** for project selection (Ant Design Card)

The innovation is the product itself (no free tool exists), not the interaction patterns.

### Experience Mechanics

**1. Initiation:** User pastes Jira token + Rally API key → system validates both in parallel → green checkmarks confirm connectivity → project lists populate automatically.

**2. Selection:** User picks one Jira project from their accessible list → picks one Rally project → system scans source and shows preview counts by entity type. If previous migration detected, shows diff.

**3. Commitment:** User reviews preview ("847 items: 12 Epics, 234 Stories...") → clicks "Start Migration" → system begins async processing server-side.

**4. Observation:** Overall progress bar fills. Per-entity counters tick. Current item shown below bar. User can close browser safely — progress continues server-side.

**5. Completion:** Hero bar appears — stacked green/yellow/red bar totaling 100%. Summary table shows counts per entity type. User's emotional reward: certainty that everything was accounted for.

**6. Recovery:** If failures exist, user sees actionable error messages. "Retry Failed Items" button re-attempts only the failures. Same progress/accounting pattern repeats for the subset.

## Visual Design Foundation

### Color System

**Optum Brand Colors (primary palette):**

| Role | Color | Hex | Usage |
|---|---|---|---|
| Primary/Action | Optum Orange | `#FF612B` | Primary buttons, active states, key CTAs |
| Text Primary | Dark | `#222222` | Headings, primary body text |
| Text Secondary | Gray | `#636363` | Secondary text, labels |
| Background Primary | White | `#FFFFFF` | Page background, cards |
| Background Secondary | Light Gray | `#F5F5F5` | Section backgrounds, alternating rows |
| Border/Divider | Light Gray | `#E0E0E0` | Separators, card borders |

**Semantic Colors (migration-specific):**

| Role | Color | Usage |
|---|---|---|
| Success | Green | Migrated items, completed phases, checkmarks |
| Warning/Skipped | Amber | Skipped items, informational alerts |
| Error/Failed | Red | Failed items, validation errors |
| Info/Progress | Optum Orange `#FF612B` | Active progress bars, in-flight states |
| Neutral/Inactive | `#959595` | Disabled states, pending items |

**Design philosophy:** Light, airy brand — white and gray as primary backgrounds, color for accentuation only. The hero bar uses semantic colors (green/amber/red) for its stacked segments.

### Typography System

- **Primary font:** Ant Design default system font stack (follows OS) — clean, fast-loading, no custom font required for internal tool
- **Type scale:** Ant Design's built-in scale (14px base, 16/20/24/30px headings)
- **Tone:** Professional and functional — no decorative typography
- **Emphasis:** Bold for headings and key numbers (item counts, percentages). Regular weight for descriptions and labels.

### Spacing & Layout Foundation

- **Base unit:** 8px (Ant Design default spacing unit)
- **Layout:** Single-column centered content (max-width 1024px) — migration is a linear flow, not a dashboard with sidebars
- **Density:** Moderate — enough whitespace to feel calm, not so sparse that important info requires scrolling
- **Card-based sections:** Each step in the flow is a distinct card with clear boundaries
- **Progress area:** Full-width within the content column for maximum visibility of progress bars

### Accessibility Considerations

- All text meets 4.5:1 contrast ratio against backgrounds (WCAG AA)
- Orange `#FF612B` on white fails contrast for small text — use only for large elements (buttons, icons, progress fills), never for body text
- Semantic colors (success/warning/error) always paired with text labels or icons — never color-alone communication
- Focus indicators visible on all interactive elements (Ant Design handles this by default)
