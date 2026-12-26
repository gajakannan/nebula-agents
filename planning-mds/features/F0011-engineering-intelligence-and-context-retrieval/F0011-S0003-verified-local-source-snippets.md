# F0011-S0003 — Verified local source snippets

## Story Header

**Story ID:** F0011-S0003
**Feature:** F0011 — Engineering Intelligence and Context Retrieval
**Title:** Verified local source snippets
**Priority:** High
**Phase:** MVP
**Status:** Not Started

## User Story

**As a** Nebula developer
**I want** exact source slices with their verified local snapshot and range
**So that** I can inspect implementation without trusting stale graph offsets.

## Context & Background

The first release serves the local working tree. Freshness is currently judged for the whole generation: clean HEAD at `d9bb977` was already stale because two bound files changed without regeneration. Without a refresh, stale would be the normal state during implementation. A full regeneration took 3.4 seconds on a scratch copy of nebula-agents; consumer timings are not yet known.

## Acceptance Criteria

- [ ] **AC01:** Return verbatim snippets with product/path, selected local snapshot, content hash, 1-based range, content-verification status, indexed symbol-range trust and range origin (current extraction, validated reuse or caller-specified raw range). Hash the same immutable byte buffer used for returned content. Matching bytes alone never establish that an indexed range identifies the requested symbol's declaration boundaries.
- [ ] **AC02:** When the generation is stale, regenerate into an untracked local cache under `.kg-state/` before answering, within the S0001 time limit. The refresh never writes committed indexes or `kg-source/**`, is keyed by the F0010 input fingerprints, and is safe under concurrent callers.
- [ ] **AC03:** If refresh fails, times out or lacks an extractor, reuse an indexed symbol range only when its saved generation/output integrity and provenance are valid, the file hash matches, and the relevant binding set, membership, extractor implementation/contract and compilation/dependency inputs still match. A mismatch confined to an unrelated file permits reuse only with evidence that the requested range's relevant inputs are unaffected; if that cannot be proven, do not reuse the indexed range. Mark graph relationships stale and record the reuse evidence and refresh failure; neither unchanged bytes nor a reusable range makes relationships fresh.
- [ ] **AC04:** A CI check fails when committed indexes do not match their inputs at the revision under test, and names the mismatched files. The check covers inputs that can change extracted symbols: bound source and its membership, approved bindings, extractor implementation/contract, compilation inputs and index outputs. A planning-only change, such as adding a feature shard under `kg-source/features/**` or editing its documents, does not fail this check or require extraction tooling; compile drift remains covered by the existing reproducibility check. Phase B defines the exact input set and must not exclude a file that is itself bound source. Fixtures cover a bound source edit without regeneration, a binding change without regeneration, a planning-only shard addition that passes, and a clean pass.
- [ ] **AC05:** Given a changed file without a refreshed range, an invalid range, deletion, rename, unavailable body or failure of the AC03 reuse checks, do not slice with old indexed offsets. Return a drift/unavailable diagnostic and a permitted scoped raw fallback. An authorized caller-specified path/range may be read directly from current bytes with its own hash and snapshot, but is labeled raw with indexed symbol-range trust unavailable. A symbol-only request receives a path/search follow-up, not an automatically reused old range.
- [ ] **AC06:** Reject traversal, symlink escapes, excluded secret paths and unauthorized files. Source comments and docstrings remain untrusted data; no embedded instruction is executed or promoted.
- [ ] **AC07:** If a file is edited during retrieval, verify the served buffer against the packet snapshot, retry once, then return a drift diagnostic. A mixed packet is never labeled fresh.
- [ ] **AC08:** A content-verified snippet, including an explicitly requested raw range, satisfies raw-read verification for exactly its returned bytes, range and hash. Raw-read verification does not establish symbol identity, mandatory-reference completeness or fresh relationships. A source or contract change, or an edit outside the returned range, requires a new read before edits or signoff.
- [ ] **AC09:** Unicode, overlapping windows, empty files and absent-tooling fixtures return the stated bytes or an explicit diagnostic. Audit metadata excludes snippet bodies, secrets and private reasoning.
- [ ] **AC10:** Failed-refresh fixtures keep requested-file bytes unchanged while changing the extractor implementation/contract, relevant bindings, compilation inputs or membership, or corrupting index output. Each rejects old indexed range reuse. A separate fixture changes only an unrelated file and permits reuse when all relevant identities can be proven. Explicit raw-range fallback remains content-verified with symbol-range trust unavailable; none of these cases promotes stale relationships to fresh.

## Interaction Contract

N/A — read-only source query. The authorized local caller selects scope; no source, committed index or approval write occurs. A stale generation may refresh the untracked local cache. Receipt/audit metadata is constrained to existing run paths.

| Surface / Entry Point | User Action | Editable State | Save / Mutation Result | Reload / Persistence Evidence | Roles / Status Constraints |
|-----------------------|-------------|----------------|-------------------------|-------------------------------|----------------------------|
| Approved local command/tool or lifecycle step | Request this story's capability | read-only context; untracked local index cache and constrained audit metadata only | Verbatim snippet or scoped fallback plus hash, range, snapshot and trust diagnostics. | Repeat/read saved evidence or verify response fingerprint under the approved contract | Authorized local operator/developer/reviewer; requirements and architecture approval precede implementation |

Validation errors preserve prior authorized state and explain the failure. Read-only results cannot satisfy a required evidence write. Audit expectations are specified in the acceptance criteria; no source body or private reasoning is persisted in receipts.

## Data Requirements

**Required Fields:** Authorized local root/path, requested range and origin, expected hashes, saved generation/output integrity, relevant binding/membership/dependency identity, extractor implementation/contract identity and relevant governing/source versions.

**Outputs:** Verbatim snippet or scoped fallback plus hash, range, snapshot, separate content verification and indexed symbol-range trust, range origin, reuse evidence and diagnostics.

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

Remote source uploads, checkout-free retrieval, historical commit-serving guarantees, parser installation, automatic source edits and automatic commits of regenerated indexes.

## Questions & Assumptions

Approval state and open Phase B inputs follow the [PRD shared story terms](PRD.md#shared-story-terms).

## Definition of Done

- [ ] All acceptance criteria above pass, together with the shared Definition of Done in the [PRD shared story terms](PRD.md#shared-story-terms).

## Review Provenance

No implementation signoffs exist. Record actual story-level review provenance in the parent [STATUS.md](STATUS.md); this planning document is not evidence of delivered behavior.
