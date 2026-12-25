# F0011-S0006 — CLI MCP and role integration

## Story Header

**Story ID:** F0011-S0006
**Feature:** F0011 — Engineering Intelligence and Context Retrieval
**Title:** CLI MCP and role integration
**Priority:** High
**Phase:** MVP
**Status:** Not Started

## User Story

**As a** Nebula operator
**I want** the same opt-in context retrieval through CLI and MCP
**So that** my coding and review workflows preserve their contracts across harnesses.

## Context & Background

The proposed explore.py/kg_explore surfaces share an implementation. Existing kg_context, kg_hint, kg_blast and narrow CLI behavior remain compatible; new retrieval does not confer edit or gate authority.

## Acceptance Criteria

- [ ] **AC01:** Expose the S0004 contract through a local CLI and the existing MCP server using one implementation; equivalent requests have identical normalized results and diagnostics.
- [ ] **AC02:** Validate independent task scope and source selectors, limits and product identity. CLI/MCP parity fixtures cover feature/story plus symbol/path, feature-only discovery, source-only scope inference, shared-source ambiguity and scope/source mismatch under S0002/S0004. A mismatched ambient product root is rejected or deliberately overridden through the existing explicit selection contract, never silently redirected.
- [ ] **AC03:** Existing lookup/hint/blast and legacy routing response shapes/defaults remain compatible, proven by regression fixtures. New fields/tools are additive and versioned.
- [ ] **AC04:** Integrate opt-in planning/implementation/review instructions at their authoritative policy/template sources. Regenerated prompts pass drift checks; no parallel copy of lifecycle rules is introduced.
- [ ] **AC05:** Receipts preserve run/feature identity, requested/effective scope and its resolution basis, returned paths/ranges, graph/source/policy fingerprints, authored-reference input identity/freshness, extraction/range provenance, completeness, omissions and exceptions. Relevant source, authored-reference membership/edges, governing document, extractor implementation/contract, binding or policy changes invalidate affected reuse; first-request reference freshness follows S0002 as well.
- [ ] **AC06:** Correlate observable follow-up retrieval/raw-read events with their originating exploration receipt in the trial's session evidence, including calls made after the initial response. Record the S0001 follow-up classification and task cohort so S0007 distinguishes normal feature-first source selection and required document reads from unmet continuation/path/test needs. Raw reads outside supported observation remain explicitly unknown; an initial receipt cannot claim to contain future events or complete visibility into arbitrary shell reads. No source bodies are copied into this event metadata.
- [ ] **AC07:** Reviewers make independent scope and verification decisions. Snippet verification follows S0003; stale or insufficient context requires raw checks.
- [ ] **AC08:** Unauthorized paths and malformed requests return the same safe errors across transports. Audit receipts do not preauthorize edits, approvals, network access or source upload.

## Interaction Contract

Retrieval is read-only. Entry points are the approved CLI/MCP tool; the operator opts in under existing local configuration policy. Any configuration persistence/rollback must be specified in Phase B and tested after reload; no application save/edit surface is introduced.

| Surface / Entry Point | User Action | Editable State | Save / Mutation Result | Reload / Persistence Evidence | Roles / Status Constraints |
|-----------------------|-------------|----------------|-------------------------|-------------------------------|----------------------------|
| Approved local command/tool or lifecycle step | Request this story's capability | read-only context; constrained audit metadata only | Parity-tested context response, opt-in workflow integration and constrained receipt. | Repeat/read saved evidence or verify response fingerprint under the approved contract | Authorized local operator/developer/reviewer; requirements and architecture approval precede implementation |

Validation errors preserve prior authorized state and explain the failure. Read-only results cannot satisfy a required evidence write. Audit expectations are specified in the acceptance criteria; no source body or private reasoning is persisted in receipts.

## Data Requirements

**Required Fields:** Approved exploration schema, selected product, CLI/MCP request, active role/policy and run identity.

**Outputs:** Parity-tested context response, opt-in workflow integration and constrained receipt.

**Optional Fields:** Explicitly labeled diagnostics and unavailable metrics; absence never implies completeness or zero cost.

**Validation Rules:** Product/snapshot/policy identity is validated; malformed, unauthorized and stale inputs use explicit diagnostics. No fabricated provenance or approval.

## Role-Based Visibility

Local authorization and evidence permissions follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Non-Functional Expectations

Determinism, bounded work, authorization and regression expectations follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Dependencies

**Depends On:**

- F0011-S0004 — supplies required inputs or verification.

**Related Stories:** See [PRD.md](PRD.md) and [acceptance-criteria-checklist.md](acceptance-criteria-checklist.md) for the feature traceability.

## Out of Scope

Replacing orchestration, managed providers, new graphical UI, automatic feature approval and default promotion before evaluation.

## Questions & Assumptions

Approval state and open Phase B inputs follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Definition of Done

- [ ] All acceptance criteria above pass, together with the shared Definition of Done in the [PRD shared story terms](PRD.md#shared-story-terms).

## Review Provenance

No implementation signoffs exist. Record actual story-level review provenance in the parent [STATUS.md](STATUS.md); this planning document is not evidence of delivered behavior.
