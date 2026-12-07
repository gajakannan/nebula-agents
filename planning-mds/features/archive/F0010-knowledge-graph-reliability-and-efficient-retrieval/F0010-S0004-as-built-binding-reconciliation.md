# F0010-S0004 — As-built binding reconciliation

## Story Header

**Story ID:** F0010-S0004
**Feature:** F0010 — Knowledge Graph Reliability and Efficient Retrieval
**Title:** As-built binding reconciliation
**Priority:** High
**Phase:** MVP
**Status:** Done

## User Story

**As a** reviewing architect
**I want** verify every changed source surface against actual bindings or an explicit disposition
**So that** a passing reconciliation means the next feature can discover the delivered implementation.

## Context & Background

Some reconciliation reports claim binding coverage for files that do not match the graph. An excluded completed feature can also disappear from feature lookup.

## Acceptance Criteria

- [x] **AC01:** For an explicit base/head range, the reconciliation inventory handles added/modified/renamed/deleted paths and records each changed source path as bound, intentionally exempt with rationale, or unresolved.
- [x] **AC02:** New unresolved production surfaces block the touched-scope reconciliation; legacy unrelated gaps remain visible and do not force a repository-wide backfill.
- [x] **AC03:** A bound disposition identifies matching canonical nodes and patterns from the compiled graph. Deletions invalidate prior routes; renames verify the destination and stale former route.
- [x] **AC04:** A completed touched feature cannot rely solely on coverage exclusion; it must have discoverable as-built mapping or an explicit approved migration waiver with owner and follow-up.
- [x] **AC05:** The plan-time snapshot is the actual contributor graph used before implementation. If only the parent of a squash merge is available, planning recall is unknown rather than zero.
- [x] **AC06:** Tests reject a report claiming coverage for an unbound file. Audit output stays compact and links to a durable path inventory.

**Edge cases:** The failure and incomplete-data cases above are required assertions, not optional examples. Unsupported input is rejected with a bounded diagnostic.

## Interaction Contract

No graphical UI. The supported entry points are local CLI/MCP queries and typed planning/feature operations.

Architect runs read-only inventory, edits affected shards, compiles, reruns inventory, and records G7 result. PM verifies that result before G8; it does not repair semantic ownership.

Only role-owned shards are editable semantic source. Source precedence and explicit lifecycle approvals remain unchanged. For mutations, verify on a fresh process/reload, compare artifact hashes, and retain an audit result; read-only commands must leave source artifacts unchanged.

## Data Requirements

**Required Fields:** Range/revisions, plan snapshot fingerprint, path status including previous path, matched nodes/patterns, disposition, rationale, approver/owner, evidence reference.

**Optional Fields:** Only documented diagnostic detail; absent measured usage remains null.

**Validation Rules:** Repository-relative references resolve inside the selected product root. Versioned JSON matches the architecture contract. Unknown/partial states never imply complete coverage.

## Role-Based Visibility

Architect owns shared semantics/bindings; PM owns feature intent and explicit scope decisions; implementers change tooling; QE/Code Reviewer verify results. OS permissions authorize local writes. Read-only retrieval cannot grant approval or bypass filesystem authorization. Consumer-specific secrets and source bodies are excluded from exported diagnostics.

## Non-Functional Expectations

Deterministic fixture output; bounded diagnostics; explicit incomplete coverage; CLI/MCP compatibility. Existing lifecycle approvals and security boundaries are preserved. No LLM call participates in deterministic generation. The build plan specifies per-story tests.

## Dependencies

- F0010-S0003 — contract/integration prerequisite; fixture-driven work may start independently.

## Out of Scope

Universal source-file bindings, automatic exemption approval, rewriting old run evidence, or source-to-requirements correctness inferred from file coverage.

## Questions & Assumptions

No unresolved requirement prevents drafting. Requirements and architecture were approved by the user on 2026-12-05. Numeric routing bounds and rollout policy are approved design targets; implementation evidence remains outstanding. Product adoption requires a separate consumer-owned change.

## Definition of Done

- [x] All six acceptance criteria and failure cases have passing evidence.
- [x] Focused tests, CLI/MCP compatibility where relevant, and fresh-process persistence checks pass.
- [x] Permission boundaries and sanitized audit evidence are verified.
- [x] User-facing commands/docs describe gaps and recovery.
- [x] STATUS, generated story index, mappings and required review provenance are aligned.

## Review Provenance

Record Quality Engineer, Code Reviewer, Architect and Security Reviewer signoffs in parent STATUS.md; DevOps is additionally required for the release/CI story. No implementation signoff exists at planning time.

Implementation acceptance: user approved G4 with `approve` on 2026-12-06. Quality Engineer, Code Reviewer, Security, DevOps and Architect evidence is recorded in STATUS.md and run 2026-12-05-7b3eaa95. Model economics remain inconclusive; no controlled consumer/model trial or separate-CLI savings is inferred.
