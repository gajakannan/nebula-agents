# F0011-S0001 — Baseline and evaluation protocol

## Story Header

**Story ID:** F0011-S0001
**Feature:** F0011 — Engineering Intelligence and Context Retrieval
**Title:** Baseline and evaluation protocol
**Priority:** High
**Phase:** MVP
**Status:** Done

## User Story

**As a** Nebula operator
**I want** a reproducible baseline and independent evaluation protocol
**So that** retrieval changes are judged against actual completed work and current usage.

## Context & Background

Work package 0 precedes candidate optimization. F0010 attributed 0 of 326 turns to its run, so its model economics are inconclusive. This protocol makes attribution possible by giving every trial its own session.

## Acceptance Criteria

- [x] **AC01:** Inventory the framework revision, F0010 configuration, observed compact/legacy retrieval usage, model/harness settings and source snapshots. Label anything not observed as an assumption.
- [x] **AC02:** Author expected symbols, governing references, related decisions and task acceptance independently of the graph under test. Include exact symbol, F0011 -> ADR-010, consumer `rationale`, legacy dispatch, unbound source and drift cases; keep gold answers out of agent prompts and searchable task inputs.
- [x] **AC03:** Freeze task selection, stopping/retry budgets, quality thresholds, resource limits (including authored-reference verification/refresh and extraction refresh), cache regimes and the S0005 expansion thresholds before candidate trials. Record the protocol version; a later amendment never alters prior results.
- [ ] **AC04:** Current F0010 and candidate arms use identical approved specs, permissions, snapshots and quality gates, with counterbalanced order and isolated worktrees and model context. *Not run: model trials declined; defined in protocol v1.*
- [ ] **AC05:** Run each trial in one dedicated session that contains no other work, including any subagent sessions it starts. Trial cost is the measured total of those sessions; a trial with a shared, missing or incomplete session is rejected from measured economics and reported as such. *Not run: model trials declined; defined in protocol v1.*
- [x] **AC06:** Define tokens per accepted task over all attempts, including failures, retries, fallback and repair. A zero accepted-task denominator is undefined; unknown attribution is null/inconclusive, never zero.
- [x] **AC07:** Treat the first three or more paired repetitions as a pilot that reports observed variance. Before any confirmatory run, record the sample size derived from that variance and the smallest effect of interest. A pilot alone, a closed-window estimate or a chars/4 estimate cannot support a measured-savings claim.
- [x] **AC08:** Measure full index regeneration time on nebula-agents, insurance-crm and insurance-brain using scratch copies, and record the S0003 refresh time limit. Consumer repositories are not modified.
- [x] **AC09:** Unauthorized paid/cloud trials are rejected. Persist the approved protocol and baseline manifest with an audit reference; absent model authorization leaves model economics inconclusive without blocking offline fixtures.
- [x] **AC10:** Freeze two task cohorts before candidate trials: **feature-first**, starting with only a feature/story and task description, and **known-source**, starting with an exact symbol or path/range, optionally scoped to a feature/story. Keep symbol/path hints and expected source locations out of feature-first prompts and task inputs. Include realistic shared-source ambiguity and combined scope/source tasks; freeze cohort counts, quality/economics thresholds and the confirmatory sampling plan for each cohort. Report both cohorts separately so known-source improvements cannot conceal feature-first regressions or establish feature-first savings.
- [ ] **AC11:** Measure feature-first work from the initial scoped request through independent task acceptance, including reference-document reads, routing, searches, source selection, subsequent retrieval, raw reads, retries and repairs. A returned file list alone does not satisfy a task requiring source understanding. Classify follow-ups as expected feature-first source selection, required document reading, omitted source, scope resolution, stale/untrusted evidence, call-path/test need or unknown. Unknown classifications are reported explicitly and cannot establish an S0005 capability trigger. *Not run: model trials declined; defined in protocol v1.*

- [x] **AC12:** Pin the baseline and protocol before S0002 or S0003 implementation starts. This is the first story's exit gate, not a condition for starting F0011. Record the F0010 index state and measure the baseline arm on a freshly regenerated index, so a stale index does not handicap F0010.

## Interaction Contract

Authorized operator initiates an offline baseline/evaluation command; writes are limited to run-scoped evidence. Reload the saved protocol and verify its version/hash. Invalid inputs fail without replacing prior evidence.

| Surface / Entry Point | User Action | Editable State | Save / Mutation Result | Reload / Persistence Evidence | Roles / Status Constraints |
|-----------------------|-------------|----------------|-------------------------|-------------------------------|----------------------------|
| Approved local command/tool or lifecycle step | Request this story's capability | run-scoped evidence only; no source/KG mutation | Versioned baseline/protocol manifest, actual routing-usage observations, independent scoring fixtures and audit references. | Repeat/read saved evidence or verify response fingerprint under the approved contract | Authorized local operator/developer/reviewer; requirements and architecture approval precede implementation |

Validation errors preserve prior authorized state and explain the failure. Read-only results cannot satisfy a required evidence write. Audit expectations are specified in the acceptance criteria; no source body or private reasoning is persisted in receipts.

## Data Requirements

**Required Fields:** Task IDs/specs and starting-information cohort, source revisions, independently authored truth, run identity, tool/model/cache settings, cohort-specific stopping/sampling/quality/economics thresholds, follow-up classifications and authorization.

**Outputs:** Versioned baseline/protocol manifest, actual routing-usage observations, independent scoring fixtures and audit references.

**Optional Fields:** Explicitly labeled diagnostics and unavailable metrics; absence never implies completeness or zero cost.

**Validation Rules:** Product/snapshot/policy identity is validated; malformed, unauthorized and stale inputs use explicit diagnostics. No fabricated provenance or approval.

## Role-Based Visibility

Local authorization and evidence permissions follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Non-Functional Expectations

Determinism, bounded work, authorization and regression expectations follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Dependencies

**Depends On:**

- Existing F0006/F0010 and ADR-010 contracts; no new story prerequisite.

**Related Stories:** See [PRD.md](PRD.md) and [acceptance-criteria-checklist.md](acceptance-criteria-checklist.md) for the feature traceability.

## Out of Scope

Candidate ranking changes, implementation of SCIP/storage/federation, paid experiments without separate authorization.

## Questions & Assumptions

Approval state and open Phase B inputs follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Definition of Done

- [ ] All acceptance criteria above pass, together with the shared Definition of Done in the [PRD shared story terms](PRD.md#shared-story-terms). *Open only for the criteria marked not run.*

## Review Provenance

The operator signed all five roles on 2026-12-27; see the parent [STATUS.md](STATUS.md) and `signoff-ledger.md` in run `2026-12-25-6a332607`.
