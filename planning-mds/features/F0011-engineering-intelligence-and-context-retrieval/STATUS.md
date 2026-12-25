# F0011 — Engineering Intelligence and Context Retrieval — Status

**Overall Status:** Planned
**Last Updated:** 2026-12-25
**Phase:** MVP

## Planning and approval state

| Checkpoint | State | Evidence / next action |
|------------|-------|------------------------|
| Feature creation | Drafted | Operator requested a feature incorporating the reviewed engineering plan |
| Phase A requirements | Draft | PRD, eight stories, engineering-plan disposition and synchronized trackers |
| Phase A approval | Pending | No explicit requirements approval recorded |
| Phase B architecture | Not Started | Assembly plan, contracts and proposed ADR changes follow requirements approval |
| Implementation | Not Started | No source changes or benchmark execution authorized by this planning package |
| Rollout / default promotion | Not Started | Independent quality, economics and operator decision required |

Planning run: `2026-12-25-d97a13d5` (Phase A, base-run-only). This is not a completed-feature evidence package.

Requirements revision on 2026-12-25, requested after feature review: clarified combined task scope/source selection and ambiguous ownership, independent authored-reference freshness, feature-first versus known-source evaluation, and indexed range reuse after failed refresh. PRD, all affected stories and acceptance traceability reflect these changes. See [feature review corrections](engineering-plan.md#feature-review-corrections--2026-12-25). This revision updates requirements; implementation, acceptance signoffs and Phase B approval remain pending. Earlier planning-run validation evidence does not attest to this later revision.

Revision checks on 2026-12-25: `validate-stories.py --strict-warnings` passed all eight F0011 stories; `validate-trackers.py --skip-feature-evidence` passed with zero errors and warnings, both with nebula-agents explicitly selected. These are document/tracker checks, not runtime acceptance evidence.

## Story Checklist

| Story | Title | Status |
|-------|-------|--------|
| F0011-S0001 | Baseline and evaluation protocol | Not Started |
| F0011-S0002 | Governing-reference discovery | Not Started |
| F0011-S0003 | Verified local source snippets | Not Started |
| F0011-S0004 | Context retrieval with legacy evidence | Not Started |
| F0011-S0005 | Bounded responses and continuation | Not Started |
| F0011-S0006 | CLI MCP and role integration | Not Started |
| F0011-S0007 | Accepted-task economics | Not Started |
| F0011-S0008 | Opt-in rollout and engineering handoff | Not Started |

## Story × Role Progress

All applicable implementation and review roles are unstarted. Phase B confirms the proposed role scope; no independent review is claimed by the planning author.

| Story | Backend | Frontend | AI | QA | Code Review | Security | DevOps | Overall |
|-------|---------|----------|----|----|-------------|----------|--------|---------|
| F0011-S0001 | Not Started | — | — | Not Started | Not Started | Not Started | Not Started | Not Started |
| F0011-S0002 | Not Started | — | — | Not Started | Not Started | Not Started | — | Not Started |
| F0011-S0003 | Not Started | — | — | Not Started | Not Started | Not Started | — | Not Started |
| F0011-S0004 | Not Started | — | — | Not Started | Not Started | Not Started | — | Not Started |
| F0011-S0005 | Not Started | — | — | Not Started | Not Started | Not Started | — | Not Started |
| F0011-S0006 | Not Started | — | — | Not Started | Not Started | Not Started | Not Started | Not Started |
| F0011-S0007 | Not Started | — | — | Not Started | Not Started | Not Started | Not Started | Not Started |
| F0011-S0008 | Not Started | — | — | Not Started | Not Started | Not Started | Not Started | Not Started |

## Required Signoff Roles (Set in Planning)

Proposed by PM on 2026-12-25; Architect confirmation is pending in Phase B.

| Role | Required | Why Required | Set By | Date |
|------|----------|--------------|--------|------|
| Quality Engineer | Yes | Independent ground truth, source/reference correctness and economics | PM proposal | 2026-12-25 |
| Code Reviewer | Yes | Retrieval correctness, compatibility and regression | PM proposal | 2026-12-25 |
| Security Reviewer | Yes | New source-serving, path/permission and telemetry boundaries | PM proposal | 2026-12-25 |
| DevOps | Yes | Packaging, portability, tool/runtime and consumer rollout contract | PM proposal | 2026-12-25 |
| Architect | Yes | Applicability, snapshot/evidence contract and ADR-010 compatibility | PM proposal | 2026-12-25 |

## Story Signoff Provenance

| Story | Role | Reviewer | Verdict | Evidence | Date | Notes |
|-------|------|----------|---------|----------|------|-------|

No story signoffs exist. Append actual independent evidence during implementation; this empty table is not approval.

## Engineering plan boundaries

Work packages B–D remain future proposals in [engineering-plan.md](engineering-plan.md). Their prerequisites include declaration occurrences separate from logical identity, optional compiler evidence, measured storage need and an authorized federation use case. RWR and adaptive budgets are experiments, not blocking F0011 stories. No future feature IDs are reserved here.

## Known planning context

- The creation shell's ambient product root named insurance-brain; all F0011 operations explicitly target nebula-agents.
- The initial F0010 routing query reported stale extraction. Existing raw implementation/docs were reviewed; no claim of fresh symbol coverage is made. Re-establish freshness under the active workflow before implementation or model trials.
- Dependency evidence audit remains pending. Archived F0006/F0010 status and the F0007 contract identify dependencies but do not constitute a new audit.

## Tracker Sync Checklist

- [x] Feature shard compiled into REGISTRY/ROADMAP and feature mappings.
- [x] STORY-INDEX regenerated; all eight stories linked in BLUEPRINT and this file.
- [x] Story, tracker and graph validation results recorded in the planning run.
- [ ] Explicit operator approval and Phase B review recorded before build readiness.

## Closeout Summary

Not applicable yet: 0 / 8 stories completed; no implementation, runtime test counts, economics verdict or closeout date exists.
