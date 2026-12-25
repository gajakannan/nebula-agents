# F0011-S0004 — Context retrieval with legacy evidence

## Story Header

**Story ID:** F0011-S0004
**Feature:** F0011 — Engineering Intelligence and Context Retrieval
**Title:** Context retrieval with legacy evidence
**Priority:** High
**Phase:** MVP
**Status:** Not Started

## User Story

**As a** Nebula developer or reviewer
**I want** governing references, exact definitions and verified source in one request
**So that** I can follow the implementation with less repeated discovery and visible uncertainty.

## Context & Background

This is the thin first slice. It tests whether returning references and explicitly selected source in one call saves work, before continuation, call paths or impact are built. A feature-only request discovers references and routed paths; it does not promise automatic source selection. S0001/S0007 measure that full discovery workflow separately from known-source retrieval. Existing symbol data has no callsite provenance and stays labeled as legacy evidence.

## Acceptance Criteria

- [ ] **AC01:** One local request combining a feature/story scope with an exact symbol or path selector returns S0002 scoped references and S0003 verified source, subject to completeness and budget limits. Existing narrow tools remain available and unchanged.
- [ ] **AC02:** Requests have an optional feature/story task scope and an optional source selector: one exact symbol or one path with an optional line range. At least one is required; scope and source may be combined. A scope-only request returns references and F0010 routed file paths in their existing order, without automatically selected snippets. A source-only request follows S0002's ownership-resolution rules. An ambiguous symbol returns its alternatives without selecting one by name alone. Conflicting source selectors, ambiguous scope, unbound source and scope/source mismatches return explicit diagnostics; none can claim a complete mandatory-reference verdict.
- [ ] **AC03:** Default hard limits are 16,384 UTF-8 bytes and 100 items for the whole serialized response, including diagnostics. Each reference, scope alternative, routed path, symbol and snippet counts as one item, wherever it is nested. The response is always valid JSON.
- [ ] **AC04:** References are returned as metadata and paths, never document bodies. Reserve space in this order: status and snapshot, mandatory references, omissions and receipt, requested symbols and snippets, related decisions, then routed paths.
- [ ] **AC05:** If mandatory reference metadata alone exceeds a limit, return a blocked result with the total count and the limit required. If even the minimum envelope does not fit, return the bounded error.
- [ ] **AC06:** A symbol larger than the remaining budget returns its leading whole lines, the exact returned range and the omitted range. The caller can request the omitted range by path and lines. A single line that cannot fit returns a diagnostic, never a partial line.
- [ ] **AC07:** Overlapping snippets are coalesced without duplicate bytes. Ordering is deterministic with stated tie-breaking, and every omission reports a count and reason.
- [ ] **AC08:** Report mandatory-reference, extraction and output completeness separately, with reference freshness independent of extraction freshness and content verification independent of indexed symbol-range trust. Report traversal as `not_performed`. This slice returns no call paths, impact or test candidates and makes no claim about their absence.
- [ ] **AC09:** Any legacy symbol evidence is labeled unverified, with callsite and dispatch unknown. Do not infer compiler verification from language or invent evidence IDs, locations or confidence.
- [ ] **AC10:** Unsupported, stale, unmapped and unauthorized inputs return scoped diagnostics. The audit receipt records requested/effective task scope, its resolution basis, source selector, separate reference/extraction identities, range origin/trust, returned scope and omissions without source bodies.
- [ ] **AC11:** Fixtures exercise feature-only discovery, feature-plus-symbol and story-plus-path retrieval, and source-only unique/ambiguous ownership. The combined requests return the selected scope's references and requested source in one bounded packet. Feature-only packets identify that source selection remains a follow-up, and cannot be counted as successful source retrieval merely because routes were returned.

## Interaction Contract

N/A — read-only context request by developer/reviewer. No new conceptual bindings, persistent facts or authorization changes are produced; audit receipts follow existing policy.

| Surface / Entry Point | User Action | Editable State | Save / Mutation Result | Reload / Persistence Evidence | Roles / Status Constraints |
|-----------------------|-------------|----------------|-------------------------|-------------------------------|----------------------------|
| Approved local command/tool or lifecycle step | Request this story's capability | read-only context; constrained audit metadata only | Bounded packet of references, exact symbols, verified snippets, omissions and receipt. | Repeat/read saved evidence or verify response fingerprint under the approved contract | Authorized local operator/developer/reviewer; requirements and architecture approval precede implementation |

Validation errors preserve prior authorized state and explain the failure. Read-only results cannot satisfy a required evidence write. Audit expectations are specified in the acceptance criteria; no source body or private reasoning is persisted in receipts.

## Data Requirements

**Required Fields:** Current graph, legacy symbol IDs, requested/effective feature/story scope and resolution basis, source selector if present, independently fresh mandatory-reference result and source provider content/range verification results.

**Outputs:** Bounded packet of references, exact symbols, verified snippets, omissions and receipt.

**Optional Fields:** Explicitly labeled diagnostics and unavailable metrics; absence never implies completeness or zero cost.

**Validation Rules:** Product/snapshot/policy identity is validated; malformed, unauthorized and stale inputs use explicit diagnostics. No fabricated provenance or approval.

## Role-Based Visibility

Local authorization and evidence permissions follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Non-Functional Expectations

Determinism, bounded work, authorization and regression expectations follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Dependencies

**Depends On:**

- F0011-S0002 — supplies required inputs or verification.
- F0011-S0003 — supplies required inputs or verification.

**Related Stories:** See [PRD.md](PRD.md) and [acceptance-criteria-checklist.md](acceptance-criteria-checklist.md) for the feature traceability.

## Out of Scope

Continuation, call paths, impact and test candidates (conditional S0005), concept/lexical ranking, new compiler provenance, stable-ID migration, whole-repository extraction, RWR, embeddings and model reranking.

## Questions & Assumptions

Approval state and open Phase B inputs follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Definition of Done

- [ ] All acceptance criteria above pass, together with the shared Definition of Done in the [PRD shared story terms](PRD.md#shared-story-terms).

## Review Provenance

No implementation signoffs exist. Record actual story-level review provenance in the parent [STATUS.md](STATUS.md); this planning document is not evidence of delivered behavior.
