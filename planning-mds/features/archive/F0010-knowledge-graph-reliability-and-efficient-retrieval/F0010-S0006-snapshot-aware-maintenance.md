# F0010-S0006 — Snapshot-aware maintenance

## Story Header

**Story ID:** F0010-S0006
**Feature:** F0010 — Knowledge Graph Reliability and Efficient Retrieval
**Title:** Snapshot-aware maintenance
**Priority:** Medium
**Phase:** MVP
**Status:** Done

## User Story

**As a** framework maintainer
**I want** avoid repeating equivalent graph work on an unchanged snapshot without weakening final checks
**So that** reconciliation consumes fewer orchestration turns and outputs while approval remains fresh.

## Context & Background

Generation is deterministic local work; model cost arises from orchestration, reports, warnings and repairs. G7 and G8 operate on distinct states and cannot be collapsed indiscriminately.

## Acceptance Criteria

- [x] **AC01:** Within one active run and stage, identical successful local generation work can be reused only when complete declared input content/membership, options, tool versions and output fingerprints agree.
- [x] **AC02:** Changed source, shard, generated-output digest, file membership, configuration, toolchain, Git-dependent input, or stage forces execution. Unprovable dependencies disable reuse.
- [x] **AC03:** Failure, partial extraction, approval attestation, gate/role judgment, source freshness validation, or a prior run/stage cannot be reused as current approval.
- [x] **AC04:** G7 and post-archive G8 boundaries remain distinct. The final plain validation executes after the last relevant mutation; transcript-dependent and volatile checks remain fresh.
- [x] **AC05:** Reuse emits a concise audit record linked to the original successful operation and matching fingerprints. Results and evidence artifacts must still exist and validate.
- [x] **AC06:** A fixed unchanged-stage fixture shows fewer generation subprocesses and no larger model-facing output; every invalidation fixture executes the required work. Generated indexes remain committed under existing policy.

**Edge cases:** The failure and incomplete-data cases above are required assertions, not optional examples. Unsupported input is rejected with a bounded diagnostic.

## Interaction Contract

No graphical UI. The supported entry points are local CLI/MCP queries and typed planning/feature operations.

Gate runner computes local receipt, runs or reuses eligible deterministic generation, verifies output hashes, and appends an operation result; no shell strings or caller-supplied pass flag.

Only role-owned shards are editable semantic source. Source precedence and explicit lifecycle approvals remain unchanged. For mutations, verify on a fresh process/reload, compare artifact hashes, and retain an audit result; read-only commands must leave source artifacts unchanged.

## Data Requirements

**Required Fields:** Run, stage, operation, canonical argv, complete input/tool/output fingerprint, successful receipt reference and reuse reason; no persisted cross-run approval cache.

**Optional Fields:** Only documented diagnostic detail; absent measured usage remains null.

**Validation Rules:** Repository-relative references resolve inside the selected product root. Versioned JSON matches the architecture contract. Unknown/partial states never imply complete coverage.

## Role-Based Visibility

Architect owns shared semantics/bindings; PM owns feature intent and explicit scope decisions; implementers change tooling; QE/Code Reviewer verify results. OS permissions authorize local writes. Read-only retrieval cannot grant approval or bypass filesystem authorization. Consumer-specific secrets and source bodies are excluded from exported diagnostics.

## Non-Functional Expectations

Deterministic fixture output; bounded diagnostics; explicit incomplete coverage; CLI/MCP compatibility. Existing lifecycle approvals and security boundaries are preserved. No LLM call participates in deterministic generation. The build plan specifies per-story tests.

## Dependencies

- F0010-S0001 — contract/integration prerequisite; fixture-driven work may start independently.
- F0010-S0005 — contract/integration prerequisite; fixture-driven work may start independently.

## Out of Scope

Changing archive/approval order, dropping final validation, global incremental build infrastructure, or removing committed symbol indexes.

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
