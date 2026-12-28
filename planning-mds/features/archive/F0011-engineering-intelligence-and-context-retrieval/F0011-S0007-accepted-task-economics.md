# F0011-S0007 — Accepted-task economics

## Story Header

**Story ID:** F0011-S0007
**Feature:** F0011 — Engineering Intelligence and Context Retrieval
**Title:** Accepted-task economics
**Priority:** High
**Phase:** MVP
**Status:** Done

## User Story

**As a** Nebula operator
**I want** quality and total cost measured per independently accepted task
**So that** I can distinguish useful efficiency from smaller responses or abandoned work.

## Context & Background

This story pilots the thin slice before further retrieval work is built. It extends the F0010 scaffold, whose `benchmark.py` currently returns `regression` when any candidate trial is incorrect and never reports net tokens, so it cannot express cost per accepted task.

## Acceptance Criteria

- [ ] **AC01:** When model trials are authorized, run the frozen S0001 pilot comparing F0010 with the S0004/S0006 thin slice on identical tasks, snapshots and quality gates, with independent acceptance scoring. Record all attempted, accepted, failed and blocked outcomes. *Not run: model trials declined.*
- [x] **AC02:** Extend `benchmark.py` to accept incorrect trials as failed attempts, include their cost, and report acceptance rate and tokens per accepted task for each arm. Quality is judged against the frozen threshold; existing offline fixture behavior stays compatible.
- [x] **AC03:** Take trial cost only from the dedicated sessions defined in S0001. For each arm, divide all attempted-task tokens by the accepted-task count; a zero denominator is undefined, not zero.
- [ ] **AC04:** Report paired comparisons, sample size, variance, cached/uncached input, output/reasoning without double counting, calls/raw reads, reference/source quality, task latency and index/maintenance resources. Report these and acceptance/blocked rates separately for the frozen feature-first and known-source cohorts, as well as the aggregate. A missing or under-sampled cohort is inconclusive, not evidence for that workflow. *Not run: model trials declined.*
- [x] **AC05:** Report setup/authoring/maintenance separately and never subtract repair twice. Missing attribution remains null/inconclusive; estimated windows and byte proxies are labeled.
- [x] **AC06:** Blocked references count as blocked outcomes. Failures, skipped trials and unavailable tooling cannot be dropped from aggregate costs or success rates.
- [ ] **AC07:** Report follow-up rates and reasons using S0001's classifications, by cohort. Separate expected source selection and required document reads from omitted-content, call-path and test needs; do not treat every post-exploration read as evidence for continuation or traversal. Compare capability-specific rates with their frozen thresholds and record an operator decision to trigger or not trigger each S0005 capability. Unobservable or ambiguous follow-ups remain unknown and do not establish a trigger. *Not run: model trials declined.*
- [x] **AC08:** Pilot results may be promising, regressed or inconclusive. A measured verdict needs the confirmatory sample size fixed under S0001; if S0005 ships, that run uses the release candidate. Publish no subscription or dollar forecast.
- [x] **AC09:** Persist versioned manifests, results and audit references under authorized run evidence paths. Unauthorized paid/cloud runs are rejected; offline correctness remains reportable without model trials.
- [ ] **AC10:** Feature-first trials start without source hints and include all discovery costs through task acceptance; a feature-only route list is an intermediate result. State which workflows benefit and compare each cohort with its frozen thresholds. Known-source savings alone cannot support a feature-first or general workflow savings claim. Default promotion requires confirmatory evidence meeting both cohorts' declared thresholds; a cohort regression or inconclusive result keeps the mode opt-in and records the limitation. *Not run: model trials declined.*

- [x] **AC11:** Before the pilot, record the operator's decision to authorize model trials, with a budget, or to decline them. If declined, this story may close as `inconclusive` once AC02 and the offline correctness checks pass and the decision is recorded; trial-dependent criteria are marked not run, never passed. No S0005 capability is triggered, S0005 closes as not built, and S0008 may ship the opt-in release but cannot promote a default.

## Interaction Contract

Authorized operator starts the approved evaluation; only run-scoped reports/manifests are written. Reopen results to verify task IDs, hashes, acceptance counts and attribution. Invalid/incomplete inputs preserve prior evidence and produce an explicit inconclusive/error result.

| Surface / Entry Point | User Action | Editable State | Save / Mutation Result | Reload / Persistence Evidence | Roles / Status Constraints |
|-----------------------|-------------|----------------|-------------------------|-------------------------------|----------------------------|
| Approved local command/tool or lifecycle step | Request this story's capability | run-scoped evidence only; no source/KG mutation | Versioned comparison report with accepted-task economics, quality/resource distributions, limitations and audit evidence. | Repeat/read saved evidence or verify response fingerprint under the approved contract | Authorized local operator/developer/reviewer; requirements and architecture approval precede implementation |

Validation errors preserve prior authorized state and explain the failure. Read-only results cannot satisfy a required evidence write. Audit expectations are specified in the acceptance criteria; no source body or private reasoning is persisted in receipts.

## Data Requirements

**Required Fields:** Frozen protocol and task cohorts, actual trial usage, independently scored acceptance, attempt/retry/fallback records, classified/unknown follow-ups and incremental maintenance costs.

**Outputs:** Versioned comparison report with accepted-task economics, quality/resource distributions, limitations and audit evidence.

**Optional Fields:** Explicitly labeled diagnostics and unavailable metrics; absence never implies completeness or zero cost.

**Validation Rules:** Product/snapshot/policy identity is validated; malformed, unauthorized and stale inputs use explicit diagnostics. No fabricated provenance or approval.

## Role-Based Visibility

Local authorization and evidence permissions follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Non-Functional Expectations

Determinism, bounded work, authorization and regression expectations follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Dependencies

**Depends On:**

- F0011-S0001 — supplies required inputs or verification.
- F0011-S0006 — supplies required inputs or verification.

**Related Stories:** See [PRD.md](PRD.md) and [acceptance-criteria-checklist.md](acceptance-criteria-checklist.md) for the feature traceability.

## Out of Scope

Unapproved paid trials, vendor-result extrapolation, ignoring failed tasks, monetary estimates without requested verified billing data and automatic default changes.

## Questions & Assumptions

Approval state and open Phase B inputs follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Definition of Done

- [ ] All acceptance criteria above pass, together with the shared Definition of Done in the [PRD shared story terms](PRD.md#shared-story-terms). *Open only for the criteria marked not run.*

## Review Provenance

The operator signed all five roles on 2026-12-27; see the parent [STATUS.md](STATUS.md) and `signoff-ledger.md` in run `2026-12-25-6a332607`.
