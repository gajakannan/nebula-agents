# F0011 — Engineering Intelligence and Context Retrieval

**Status:** Planned
**Priority:** High
**Phase:** MVP
**Planning:** Phase A requirements approved 2026-12-25; Phase B architecture approved 2026-12-25. Implementation not started.

## Overview

Add an opt-in, local source-backed context operation over F0010: applicable governing references, exact symbols and verified snippets under a fixed budget, piloted with measurable accepted-task economics. Continuation and call paths are built only if the pilot shows need. Preserve the conceptual KG, source authority, current narrow tools and lifecycle gates. The wider SpannerCG-inspired plan is retained as conditional follow-on work.

Requests may combine feature/story task scope with an exact symbol or path/range. Feature-only discovery returns references and file routes; its full discovery cost is evaluated separately from known-source retrieval. Shared-source ambiguity blocks a complete governing-reference verdict. Authored-reference freshness is checked independently of extraction, and unchanged source bytes alone do not authorize reuse of an old symbol range. The [engineering plan's feature review corrections](engineering-plan.md#feature-review-corrections--2026-12-25) trace these requirements to story acceptance criteria.

## Documents

| Document | Purpose |
|----------|---------|
| [PRD.md](PRD.md) | First-release requirements and boundaries |
| [engineering-plan.md](engineering-plan.md) | Original package mapping, review corrections and future B–D gates |
| [feature-assembly-plan.md](feature-assembly-plan.md) | Implementation design, limits, tests and review matrix |
| [contracts/](contracts/kg-explore-v1.schema.json) | `kg_explore` v1 schema and examples |
| [ADR-011](../../architecture/decisions/ADR-011-governed-source-backed-exploration.md) | Accepted architecture decision |
| [acceptance-criteria-checklist.md](acceptance-criteria-checklist.md) | Requirement/story and verification traceability |
| [STATUS.md](STATUS.md) | Story progress, approval state and proposed review roles |
| [GETTING-STARTED.md](GETTING-STARTED.md) | Planning context, product-root guard and validation commands |
| [Original handoff](nebula-spannercg-engineering-intelligence-handoff.md) | Operator-supplied architecture proposal |

## Stories

| ID | Title | Status |
|----|-------|--------|
| [F0011-S0001](F0011-S0001-baseline-and-evaluation-protocol.md) | Baseline and evaluation protocol | In Progress |
| [F0011-S0002](F0011-S0002-governing-reference-discovery.md) | Governing-reference discovery | In Progress |
| [F0011-S0003](F0011-S0003-verified-local-source-snippets.md) | Verified local source snippets | In Progress |
| [F0011-S0004](F0011-S0004-context-retrieval-with-legacy-evidence.md) | Context retrieval with legacy evidence | In Progress |
| [F0011-S0005](F0011-S0005-bounded-responses-and-continuation.md) | Bounded responses and continuation | Deferred (not built) |
| [F0011-S0006](F0011-S0006-cli-mcp-and-role-integration.md) | CLI MCP and role integration | In Progress |
| [F0011-S0007](F0011-S0007-accepted-task-economics.md) | Accepted-task economics | In Progress |
| [F0011-S0008](F0011-S0008-opt-in-rollout-and-engineering-handoff.md) | Opt-in rollout and engineering handoff | In Progress |

**Total Stories:** 8
**Completed:** 0 / 8

## Architecture Review

The assembly plan, ADR-011 and the exploration schema were approved on 2026-12-25. There is no implementation, model trial or consumer rollout. Planning approval does not authorize model trials or rollout, or mark any story complete.
