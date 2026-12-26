# F0011-S0005 — Bounded responses and continuation

## Story Header

**Story ID:** F0011-S0005
**Feature:** F0011 — Engineering Intelligence and Context Retrieval
**Title:** Bounded responses and continuation
**Priority:** High
**Phase:** MVP
**Status:** Deferred (not built): model trials declined by the operator on 2026-12-25

## User Story

**As a** Nebula agent operator
**I want** a safe way to request more context when the pilot shows I need it
**So that** retrieval stays usable within the host limit without hiding omissions.

## Context & Background

This story is conditional. The S0007 pilot decides whether agents need continuation, call paths or test candidates; the hard response cap already ships in S0004. If the pilot does not trigger it, or model trials are declined under S0007 AC11, this story closes with the recorded decision and nothing is built.

## Acceptance Criteria

- [ ] **AC01:** Start only after the S0007 pilot meets a frozen S0001 expansion threshold and the operator records the decision. Build only the triggered capabilities; record each untriggered capability as not built.
- [ ] **AC02:** If continuation is triggered, bind it to product, graph/source snapshot, requested/effective task scope, source selector, authored-reference input identity, query, ordering, budget policy, applicability policy version and authorization state. Reference freshness is rechecked under S0002. Altered, expired or mismatched cursors are rejected without mixing generations.
- [ ] **AC03:** Continuation never implies that the caller has seen all mandatory references; every page repeats the mandatory-reference verdict.
- [ ] **AC04:** If relationships are triggered, represent existing edges as legacy/unverified with unknown callsite and dispatch. Label every returned path a static candidate; synthetic implementations/overrides are never shown as observed runtime calls.
- [ ] **AC05:** Traversal has frozen depth, fanout and candidate limits. Report traversal completeness, unresolved dynamic boundaries and unavailable test relationships separately from output completeness.
- [ ] **AC06:** Test candidates state the relationship that produced them. A missing candidate is never reported as proof that no test exists.
- [ ] **AC07:** Triggered capabilities obey the S0004 limits. Empty results, Unicode, cycles, maximum fanout and minimum budgets have fixtures, and identical inputs produce identical selection and order.
- [ ] **AC08:** Unauthorized export destinations and unbounded or invalid inputs are rejected. Audit metadata records effective limits, returned scope and omissions, with no source payload or permission-granting token.

## Interaction Contract

N/A — read-only paged retrieval. Continuation neither edits a graph nor authorizes an operation. Explicit exports, if supported, use the existing validated evidence/export boundary and retain audit metadata.

| Surface / Entry Point | User Action | Editable State | Save / Mutation Result | Reload / Persistence Evidence | Roles / Status Constraints |
|-----------------------|-------------|----------------|-------------------------|-------------------------------|----------------------------|
| Approved local command/tool or lifecycle step | Request this story's capability | read-only context; constrained audit metadata only | Triggered capabilities only: snapshot-bound continuation, static candidate paths/tests, or a recorded not-built decision. | Repeat/read saved evidence or verify response fingerprint under the approved contract | Authorized local operator/developer/reviewer; requirements and architecture approval precede implementation |

Validation errors preserve prior authorized state and explain the failure. Read-only results cannot satisfy a required evidence write. Audit expectations are specified in the acceptance criteria; no source body or private reasoning is persisted in receipts.

## Data Requirements

**Required Fields:** S0007 expansion decision, S0004 packet, approved fixed limits, query/snapshot/policy identity and continuation state.

**Outputs:** Triggered capabilities only: snapshot-bound continuation, static candidate paths/tests, or a recorded not-built decision.

**Optional Fields:** Explicitly labeled diagnostics and unavailable metrics; absence never implies completeness or zero cost.

**Validation Rules:** Product/snapshot/policy identity is validated; malformed, unauthorized and stale inputs use explicit diagnostics. No fabricated provenance or approval.

## Role-Based Visibility

Local authorization and evidence permissions follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Non-Functional Expectations

Determinism, bounded work, authorization and regression expectations follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Dependencies

**Depends On:**

- F0011-S0007 — supplies required inputs or verification.

**Related Stories:** See [PRD.md](PRD.md) and [acceptance-criteria-checklist.md](acceptance-criteria-checklist.md) for the feature traceability.

## Out of Scope

Adaptive host/model budgeting, compression of mandatory constraints, unlimited exports and changes to legacy routing defaults.

## Questions & Assumptions

Approval state and open Phase B inputs follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Definition of Done

- [ ] All acceptance criteria above pass, together with the shared Definition of Done in the [PRD shared story terms](PRD.md#shared-story-terms).

## Review Provenance

No implementation signoffs exist. Record actual story-level review provenance in the parent [STATUS.md](STATUS.md); this planning document is not evidence of delivered behavior.
