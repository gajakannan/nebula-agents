# F0011-S0008 — Opt-in rollout and engineering handoff

## Story Header

**Story ID:** F0011-S0008
**Feature:** F0011 — Engineering Intelligence and Context Retrieval
**Title:** Opt-in rollout and engineering handoff
**Priority:** High
**Phase:** MVP
**Status:** Not Started

## User Story

**As a** Nebula maintainer
**I want** a reversible first release and explicit follow-on decision gates
**So that** useful retrieval can ship without committing every consumer to a platform redesign.

## Context & Background

This story makes the first release reversible and records the promotion decision. The engineering plan owns the conditional follow-on work.

## Acceptance Criteria

- [ ] **AC01:** Document local opt-in, prerequisites, verification, known limitations and rollback to existing retrieval without losing authored facts or tracked projections. Rehearse enable/disable and confirm the setting after reload.
- [ ] **AC02:** Publish framework changes before any approved consumer adoption/pin change; dogfood nebula-agents first. Consumer policy/data stay product-owned, with migration and rollback instructions for CRM/brain pilots.
- [ ] **AC03:** Record the independent quality/economics verdict by feature-first and known-source cohort and the operator decision to adopt, iterate or reject default promotion. Describe feature-only discovery versus combined scoped source retrieval and state which workflows benefit. Both cohorts must meet their frozen confirmatory thresholds for default promotion; a cohort regression, inconclusive economics or a pilot alone keeps the mode opt-in.
- [ ] **AC04:** Confirm that [engineering-plan.md](engineering-plan.md) still accounts for packages B-D and all five second-review findings, and add any accuracy gaps observed in this release. No future feature IDs are allocated.
- [ ] **AC05:** Unauthorized rollout/configuration changes are rejected. Persist audit evidence of opt-in, rollback and any promotion decision; independent signoffs, reconciliation and existing closeout gates remain required.

## Interaction Contract

Operator-controlled opt-in configuration/release is the entry point, under the existing lifecycle; feature planning itself performs no rollout. Verify the configured mode after reload and rollback to legacy behavior. Invalid/unauthorized changes fail without replacing approved configuration; audit records identify actor, version and outcome.

| Surface / Entry Point | User Action | Editable State | Save / Mutation Result | Reload / Persistence Evidence | Roles / Status Constraints |
|-----------------------|-------------|----------------|-------------------------|-------------------------------|----------------------------|
| Approved local command/tool or lifecycle step | Request this story's capability | run-scoped evidence only; no source/KG mutation | Opt-in release/adoption guide, rollback evidence, recorded decision and confirmed engineering plan. | Repeat/read saved evidence or verify response fingerprint under the approved contract | Authorized local operator/developer/reviewer; requirements and architecture approval precede implementation |

Validation errors preserve prior authorized state and explain the failure. Read-only results cannot satisfy a required evidence write. Audit expectations are specified in the acceptance criteria; no source body or private reasoning is persisted in receipts.

## Data Requirements

**Required Fields:** Candidate release, verified rollback instructions, independent reviews, economics verdict and explicit operator rollout decision.

**Outputs:** Opt-in release/adoption guide, rollback evidence, recorded decision and confirmed engineering plan.

**Optional Fields:** Explicitly labeled diagnostics and unavailable metrics; absence never implies completeness or zero cost.

**Validation Rules:** Product/snapshot/policy identity is validated; malformed, unauthorized and stale inputs use explicit diagnostics. No fabricated provenance or approval.

## Role-Based Visibility

Local authorization and evidence permissions follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Non-Functional Expectations

Determinism, bounded work, authorization and regression expectations follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Dependencies

**Depends On:**

- F0011-S0007 — supplies required inputs or verification.
- F0011-S0005 — only for capabilities the S0007 decision triggers.

**Related Stories:** See [PRD.md](PRD.md) and [acceptance-criteria-checklist.md](acceptance-criteria-checklist.md) for the feature traceability.

## Out of Scope

Implementing packages B-D, reserving future IDs, mandatory external services, automatic consumer pin changes and default promotion on inconclusive economics.

## Questions & Assumptions

Approval state and open Phase B inputs follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Definition of Done

- [ ] All acceptance criteria above pass, together with the shared Definition of Done in the [PRD shared story terms](PRD.md#shared-story-terms).

## Review Provenance

No implementation signoffs exist. Record actual story-level review provenance in the parent [STATUS.md](STATUS.md); this planning document is not evidence of delivered behavior.
