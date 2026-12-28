# F0011 — Engineering Intelligence and Context Retrieval

## Feature Header

**Feature ID:** F0011
**Feature Name:** Engineering Intelligence and Context Retrieval
**Priority:** High
**Phase:** MVP
**Status:** Requirements approved 2026-12-25
**Created:** 2026-12-25
**Planning state:** Phase A requirements approved by the operator on 2026-12-25; Phase B architecture approved on 2026-12-25.

## Feature Statement

**As a** Nebula developer or reviewer
**I want** one bounded operation that returns governing references, exact symbols and verified implementation snippets
**So that** I can understand and change a feature with less repeated discovery while retaining source verification and lifecycle controls.

## Business Objective

- **Goal:** Reduce discovery and context reconstruction cost per independently accepted engineering task.
- **Metric:** Accepted-task rate, attributable tokens per accepted task, tool calls, source/path precision and recall, required-reference recall, latency and maintenance cost.
- **Baseline:** Current F0010 workflows and actual compact-routing usage. F0010's recorded model economics are inconclusive; response-size savings are not demonstrated end-to-end savings.
- **Target:** No loss of mandatory-reference coverage, freshness, acceptance correctness or approval controls. A 20–30% end-to-end token reduction versus current F0010 is an experimental target, not a release promise or allowance forecast. Candidate promotion requires attributable evidence under the predeclared evaluation protocol.

## Problem Statement

F0010 provides bounded routes and symbol ranges, but excludes source bodies. Agents assemble source and relationship context through subsequent calls. Current call edges lack persisted per-callsite provenance, and concept-bound extraction can miss unbound implementation surfaces. Three data gaps also block the goal: concepts carry no `governed_by` edges in any of the three graphs, features marked `coverage_excluded` lose their authored references during compilation, and any unregenerated bound edit makes the whole index stale. F0006 already separates authored shards from deterministic projections; this feature extends that architecture.

The operator supplied a SpannerCG-inspired engineering proposal and requested a feature after two reviews. This feature delivers the first context-retrieval increment and retains the wider plan in [engineering-plan.md](engineering-plan.md). The source proposal remains [the original handoff](nebula-spannercg-engineering-intelligence-handoff.md).

## Scope & Boundaries

**In Scope — first release:**

- Fix the reference and freshness data: keep authored references for excluded features, separate mandatory references from related decisions, and refresh stale indexes into an untracked local cache.
- Offer a thin opt-in `kg_explore` through CLI and the existing MCP server: references, exact-symbol lookup and verified snippets under a hard response limit. A feature/story scope can accompany a symbol or path selector in the same request.
- Baseline current usage, then pilot the thin slice against F0010 with one dedicated session per trial and full attempted-task costs. Evaluate feature-first discovery separately from requests that already name a symbol or source range.
- Document opt-in rollout and rollback.

**Conditional — only if the pilot shows need (S0005):**

- Snapshot-bound continuation, bounded call paths and test candidates, with legacy relationships labeled unverified.

**Out of Scope — first release:**

- Compiler/SCIP integration, symbol-ID migration, whole-repository extraction and additional language parsers.
- Removing tracked projections, replacing authored shards, introducing SQLite or a shared database, branch overlays or remote publication.
- Federation, checkout-free remote source serving or enterprise system access.
- Concept/lexical ranking, RWR, embeddings, model reranking or adaptive budgets. Each requires an incremental benefit experiment before adoption.
- New graphical screens, hosted services, paid trials, cloud provisioning or consumer repository edits during this planning action.

Work packages B–D are retained as conditional follow-on scope with explicit entry gates; they are not unfinished F0011 release stories. Creating this feature does not authorize implementation or approve those architecture changes.

## Acceptance Criteria Overview

- [ ] **AC01:** Baseline and candidate trials use independently authored expected answers, the same tasks/snapshots, declared settings, one dedicated session per trial and a frozen stopping rule. Feature-first and known-source tasks have separate frozen thresholds and reported results; known-source gains cannot establish feature-first savings. Three pairs are a pilot; confirmatory sample size comes from pilot variance.
- [ ] **AC02:** Mandatory references (`governed_by`) are resolved before ranking and pruning, including for `coverage_excluded` features. Requests distinguish task scope from source selection; shared-source ownership cannot silently select a feature. Authored-reference freshness is checked on the first request and every reuse, separately from extraction freshness. Concept `rationale` ADRs are returned as separate related decisions. Ambiguous scope, stale reference facts, missing references, `none_recorded` and budget exhaustion cannot produce a complete mandatory-reference verdict.
- [ ] **AC03:** Returned snippet bytes, hash, range and snapshot agree. Content identity and indexed symbol-range trust are reported separately. A stale generation refreshes into an untracked cache or returns explicit diagnostics; old offsets are never applied to new source. Failed-refresh range reuse requires intact index provenance and matching relevant extraction inputs, not just unchanged file bytes. CI rejects committed indexes that do not match their extraction inputs; planning-only changes do not require regeneration.
- [ ] **AC04:** Legacy evidence remains visibly unverified with unavailable callsite/dispatch data; any paths later added are static candidates, never observed runtime execution.
- [ ] **AC05:** CLI/MCP normalized results agree; existing lookup/hint/blast views and lifecycle approval behavior remain compatible.
- [ ] **AC06:** Exploration defaults are 16,384 UTF-8 bytes and 100 items for the entire response. References are metadata and paths, not bodies. Oversized symbols are split on line boundaries with the omitted range reported; completeness and omissions survive trimming.
- [ ] **AC07:** Source, authored reference edges and membership, governing documents, bindings, extraction implementation/contract and policy changes invalidate affected reuse. Receipts distinguish reference and extraction identities and the reason for any fallback. A receipt never authorizes an edit or substitutes for independent review.
- [ ] **AC08:** Economics reports include success counts and all attempted-task costs. Missing attribution yields null/inconclusive. Default promotion requires passed quality checks, a confirmatory result and a separately recorded operator decision.
- [ ] **AC09:** The engineering plan accounts for every original work package and all five second-review findings.
- [ ] **AC10:** Continuation, call paths and test candidates are built only when a frozen pilot threshold and an operator decision trigger them; otherwise the not-built decision is recorded. If the operator declines model trials, economics close as inconclusive, S0005 is not built and the mode stays opt-in.

## UX / Screens

No UI — local CLI and MCP tooling only. The entry point is a scoped exploration request; terminal evidence is a bounded response with source verification, omissions and a retrieval receipt. Errors return a diagnostic and permitted follow-up rather than silently broadening product scope.

## Screen Layouts (ASCII)

No graphical screen or cockpit flow is introduced. Desktop/mobile layouts are inapplicable.

## Data Requirements

- Requests identify an optional feature/story task scope and an optional source selector (exact symbol or path/range); at least one is required. Scope and source can be combined. Product, local snapshot and limits are validated.
- Responses identify requested/effective task scope and its resolution basis, mandatory references, related decisions and their reasons, symbols, source ranges/hashes, separate content and range trust, reference freshness, extraction freshness, completeness dimensions and omissions. Routed file paths are available in the thin slice; call paths, test candidates and continuation appear only if S0005 is triggered.
- Receipts identify run, feature, product, graph/source/policy identity, authored-reference input identity, extraction/range provenance and actual returned paths/ranges. Source bodies and private reasoning are excluded from telemetry.
- Current symbol IDs remain valid in the first release. Legacy relationship provenance is explicitly unknown; missing evidence must not inherit a ground-truth default.
- Canonical concepts and approved bindings remain authored in `kg-source/**`; extraction and retrieval do not create business semantics.

## Role-Based Access

| Role | Access | Constraints |
|------|--------|-------------|
| Developer / reviewer | Read authorized local context | Requests cannot expand filesystem authority or change the KG |
| Product Manager | Feature intent, acceptance criteria and trackers | No architecture acceptance or implementation signoff implied |
| Architect | Proposed contract and governing-reference rules | Phase B follows requirements review; ADR-010 remains binding |
| QE / Code / Security / DevOps reviewers | Required independent evidence | Signoff requirements confirmed in Phase B; no fabricated review results |
| Operator | Requirements, architecture and rollout decisions | Feature creation does not constitute either planning approval |

## Success Criteria

The independently scored mandatory-reference suite has 100% recall or an explicit blocked result; blocked cases count as unavailable service, not successful retrieval. Returned source has zero falsely fresh cases in the specified fixtures. Quality comparisons report both correctness and completion/blocked rates. Candidate economics and operational limits are judged against thresholds frozen before candidate trials in S0001, separately for feature-first and known-source tasks. Feature-first trials begin without symbol/path hints and include all subsequent discovery and reads. Default promotion requires both cohorts to meet their declared thresholds; reports state which workflows benefit. Ranking, RWR and adaptive variants require separate ablations and are unnecessary for this feature's baseline implementation.

## Risks & Assumptions

The existing graph is a retrieval aid and may be stale or incomplete. More information in one response can increase replay costs. A verified snippet satisfies raw verification only for its exact range and hash; reads beyond that range still add cost. Local index refresh adds latency that has not been measured on consumer repositories. ADR links recorded only as `rationale` stay informational, so a binding rule recorded that way will not be flagged as mandatory until `governed_by` is authored. The first release assumes existing supported languages and F0010 extraction, not unavailable compiler evidence. Trials requiring paid models or external services need separate authorization.

## Dependencies

- F0006: authored shards, deterministic compilation and projection regeneration.
- F0010 and accepted ADR-010: completeness, freshness, budgets, receipts and reconciliation.
- F0007: current planning, prompt/policy and lifecycle contracts; activation must check for concurrent changes. The operator accepted its rollout HOLD and five outstanding role signoffs as a non-blocking risk on 2026-12-25.
- Consumer validation targets: nebula-agents first; insurance-crm and insurance-brain only after framework publication and approved opt-in adoption.
- Dependency evidence audit completed 2026-12-25; see the [assembly plan](feature-assembly-plan.md#dependency-audit).

## Related Stories

Listed in delivery order; story IDs are unchanged.

1. [F0011-S0001 — Baseline and evaluation protocol](F0011-S0001-baseline-and-evaluation-protocol.md) — protocol and baseline
2. [F0011-S0002 — Governing-reference discovery](F0011-S0002-governing-reference-discovery.md) — reference data fixes
3. [F0011-S0003 — Verified local source snippets](F0011-S0003-verified-local-source-snippets.md) — freshness and snippets
4. [F0011-S0004 — Context retrieval with legacy evidence](F0011-S0004-context-retrieval-with-legacy-evidence.md) — thin `kg_explore`
5. [F0011-S0006 — CLI MCP and role integration](F0011-S0006-cli-mcp-and-role-integration.md) — opt-in surfaces
6. [F0011-S0007 — Accepted-task economics](F0011-S0007-accepted-task-economics.md) — pilot and expansion decision
7. [F0011-S0005 — Bounded responses and continuation](F0011-S0005-bounded-responses-and-continuation.md) — conditional on the pilot
8. [F0011-S0008 — Opt-in rollout and engineering handoff](F0011-S0008-opt-in-rollout-and-engineering-handoff.md) — release and promotion decision

## Phase B Design Inputs

Settled in the approved [assembly plan](feature-assembly-plan.md) and [ADR-011](../../../architecture/decisions/ADR-011-governed-source-backed-exploration.md).

Phase B settles how to meet the criteria above; these items are not acceptance criteria:

- How excluded features keep their references: read authored shards, or retain the edges in the projection, with authored-input identity and drift checks in either case.
- Versioned exploration request, response and error schema, including combined task scope/source selectors, scope ambiguity and mismatch diagnostics, and separate reference/content/range trust fields.
- Local cache layout, locking and cleanup for reference projection and extraction refresh, where the CI freshness check runs, and the exact extraction-input set it covers (S0003 AC04). Define how relevant per-file extraction dependencies are proven before stale-generation range reuse; inability to prove them requires a raw fallback.
- Confirmation of the proposed 16,384-byte and 100-item defaults and ADR-010 compatibility.
- The reviewer matrix proposed in STATUS.md.

**Operator decision confirmed at requirements approval (2026-12-25):** `governed_by` is mandatory and `rationale` is informational. If a concept-level ADR must be mandatory, author an explicit `governed_by` edge on that concept; this may need an ontology change.

## Shared Story Terms

These terms apply to every F0011 story.

- **Access:** Authorized local operators, developers and reviewers can access only product paths and evidence within their existing permissions. No external user view or permission grant is introduced. Source and contract data remain product-owned; telemetry excludes source bodies and secrets.
- **Non-functional:** Identical inputs produce identical mechanical results. Local work and output are bounded, incomplete/error states are explicit, and no network inference is required. S0001 freezes resource thresholds before candidate trials. Existing security, reliability and regression gates still apply.
- **Assumptions:** Requirements were approved on 2026-12-25; Phase B was approved on 2026-12-25. The release relies on current F0010 data; missing compiler/callsite evidence stays unknown. Trials or rollout outside the authorized local scope need a separate operator decision.

**Shared Definition of Done:**

- All acceptance criteria and negative-path fixtures pass.
- Required independent QE/code/security/architecture and applicable DevOps evidence is recorded in STATUS.md under the approved review matrix.
- Permission, freshness, audit/persistence and compatibility obligations are verified.
- Applicable existing regressions pass; documentation and traceability agree with delivered behavior.
- Story filename/ID, STATUS, BLUEPRINT and generated trackers remain synchronized.
- An unchecked requirement never implies implementation or planning approval.

## Rollout & Enablement

Now/Next/Later sequencing keeps this feature Planned/Next while existing work proceeds. Fix the reference and freshness data, deliver the thin opt-in slice, pilot it against F0010, then expand only on evidence, and retain legacy readers and committed projections. Publish the framework before proposing consumer pin changes. Do not promote a default on inconclusive economics or vendor benchmarks. The [engineering plan](engineering-plan.md) defines the follow-on decisions and review corrections; Phase B will author the assembly plan and any proposed ADR delta after requirements approval.
