# F0011-S0002 — Governing-reference discovery

## Story Header

**Story ID:** F0011-S0002
**Feature:** F0011 — Engineering Intelligence and Context Retrieval
**Title:** Governing-reference discovery
**Priority:** High
**Phase:** MVP
**Status:** Not Started

## User Story

**As a** Nebula developer
**I want** the applicable governing documents identified before code is ranked
**So that** a compact response cannot hide a requirement that governs my change.

## Context & Background

Bounded routing does not establish which references govern a target. As observed on 2026-12-25, `governed_by` exists only on features and stories in nebula-agents, insurance-crm and insurance-brain. Consumer concepts link to ADRs through `rationale`, which routing does not traverse; nebula-agents concepts have neither. Features marked `coverage_excluded` lose their authored `governed_by` during compilation, which affects features still in planning.

## Acceptance Criteria

- [ ] **AC01:** Return two separate tiers. **Mandatory references** come from `governed_by` on the effective feature/story task scope, the story's parent feature, and concepts affected by that scope or directly bound to the selected source when such edges exist. A feature scope does not inherit every sibling story's references. **Related decisions** come from applicable concept `rationale` entries and are informational.
- [ ] **AC02:** Given F0011, which is `coverage_excluded` and declares `governed_by: adr:010-kg-reliability-and-bounded-retrieval` in its shard, return ADR-010 as mandatory. Excluded features keep their authored references without being counted as covered or gaining implementation bindings.
- [ ] **AC03:** Given a consumer feature that affects a concept with `rationale: adr`, return that ADR under related decisions with the concept named as the reason. It is never promoted to mandatory, and dropping it under budget never changes the mandatory-reference verdict.
- [ ] **AC04:** Each reference carries its ID, path, content hash, tier and every reason it applies. Duplicates are coalesced; an ADR reached through both tiers is mandatory and keeps both reasons.
- [ ] **AC05:** Determine both tiers before trimming or code ranking from current authorized authored facts or a projection proven to match them. Verify authored-input identity on the first request and every reuse, independently of the extraction manifest. Include feature/story/concept and approved-binding shards used for scope/reference resolution, their membership (including newly applicable shards), ontology/applicability policy and governing document hashes; additions, removals and changed edges invalidate affected results. Stale projections are rebuilt only in the untracked local cache or bypassed by reading authored facts. If current reference evidence cannot be established within the frozen resource limits, return incomplete/blocked, even when source extraction is fresh. An already bounded routing result or its graph hash cannot establish authored-reference freshness or completeness.
- [ ] **AC06:** Cycles terminate with deterministic results. A superseded ADR is returned with its successor when the graph records one.
- [ ] **AC07:** A missing target or reference file, or incomplete graph evidence, returns an incomplete/blocked mandatory verdict and a scoped follow-up. A target with no recorded `governed_by` returns `none_recorded`, which is distinct from complete.
- [ ] **AC08:** Independently authored fixtures achieve 100% mandatory-reference recall or an explicit blocked result. Blocked and `none_recorded` counts are reported separately from successful service.
- [ ] **AC09:** Unauthorized document access is denied without exposing contents. Discovery does not write canonical facts; its audit receipt records tiers and verdicts without document bodies.
- [ ] **AC10:** Accept an explicit feature/story scope alongside a symbol or path selector. Without explicit scope, resolve the source to concepts through current approved bindings and reverse-map those concepts to feature/story scopes through authored `affects` relationships. Coalesce a feature and its stories into one candidate feature family; infer only a uniquely applicable scope and report the basis. Multiple feature families or multiple applicable stories with different mandatory sets require explicit caller selection and return `scope_ambiguous`, bounded authorized alternatives and an incomplete mandatory verdict. Missing ownership returns unmapped/incomplete, never complete. Do not infer ownership from names or silently union unrelated feature rules.
- [ ] **AC11:** Validate combined scope/source requests against current approved bindings and affected concepts. A source outside the selected scope returns a scope-mismatch diagnostic; unbound source returns unmapped. Neither permits a complete mandatory-reference verdict or invents a binding. Independent fixtures cover shared source used by two features with different ADRs, explicit selection of each feature, story inheritance, ambiguous ownership, unbound source and mismatched scope/source.
- [ ] **AC12:** A fixture adds a mandatory ADR edge to an authored shard without compiling and leaves source bytes/extraction unchanged. The next request returns the new ADR or an explicit blocked result, never the old set as complete. Repeat for reference removal, a newly added shard, a deleted shard, an authored binding change without compilation, changed governing document bytes and authored drift during retrieval. Pin one reference-input/document snapshot per packet; retry drift once within the resource limit, then block. Receipts retain the reference-input identity separately from extraction identity.

## Interaction Contract

N/A — read-only retrieval. Developer/reviewer requests context through the selected product; no KG edits or approval mutations occur. A stale reference projection may refresh into an untracked local cache without changing committed projections. Optional audit receipts follow the existing constrained evidence policy.

| Surface / Entry Point | User Action | Editable State | Save / Mutation Result | Reload / Persistence Evidence | Roles / Status Constraints |
|-----------------------|-------------|----------------|-------------------------|-------------------------------|----------------------------|
| Approved local command/tool or lifecycle step | Request this story's capability | read-only context; untracked local reference cache and constrained audit metadata only | Effective scope, mandatory references and related decisions with reasons, reference-input/policy identity, freshness, mandatory-reference verdict and diagnostics. | Repeat/read saved evidence or verify response fingerprint under the approved contract | Authorized local operator/developer/reviewer; requirements and architecture approval precede implementation |

Validation errors preserve prior authorized state and explain the failure. Read-only results cannot satisfy a required evidence write. Audit expectations are specified in the acceptance criteria; no source body or private reasoning is persisted in receipts.

## Data Requirements

**Required Fields:** Optional explicit feature/story scope, optional source selector, approved bindings and reverse scope mappings, current authored facts or verified projection input identity, governing documents, reference-tier policy and product identity.

**Outputs:** Requested/effective scope and resolution basis, mandatory references and related decisions with reasons, reference-input/policy identity, reference freshness, mandatory-reference verdict and diagnostics.

**Optional Fields:** Explicitly labeled diagnostics and unavailable metrics; absence never implies completeness or zero cost.

**Validation Rules:** Product/snapshot/policy identity is validated; malformed, unauthorized and stale inputs use explicit diagnostics. No fabricated provenance or approval.

## Role-Based Visibility

Local authorization and evidence permissions follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Non-Functional Expectations

Determinism, bounded work, authorization and regression expectations follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Dependencies

**Depends On:**

- F0011-S0001 — supplies required inputs or verification.

**Related Stories:** See [PRD.md](PRD.md) and [acceptance-criteria-checklist.md](acceptance-criteria-checklist.md) for the feature traceability.

## Out of Scope

Inventing business rules, converting every related ADR into a mandatory directive, silently broadening scope, automatic ontology edits.

## Questions & Assumptions

Approval state and open Phase B inputs follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Definition of Done

- [ ] All acceptance criteria above pass, together with the shared Definition of Done in the [PRD shared story terms](PRD.md#shared-story-terms).

## Review Provenance

No implementation signoffs exist. Record actual story-level review provenance in the parent [STATUS.md](STATUS.md); this planning document is not evidence of delivered behavior.
