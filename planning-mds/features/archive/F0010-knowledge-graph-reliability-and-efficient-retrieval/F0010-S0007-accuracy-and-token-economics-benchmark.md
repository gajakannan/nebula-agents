# F0010-S0007 — Accuracy and token economics benchmark

## Story Header

**Story ID:** F0010-S0007
**Feature:** F0010 — Knowledge Graph Reliability and Efficient Retrieval
**Title:** Accuracy and token economics benchmark
**Priority:** High
**Phase:** MVP
**Status:** Done

## User Story

**As a** product owner
**I want** compare graph-assisted discovery with scoped search against independently reviewed answers
**So that** we retain useful retrieval and can substantiate any claimed token savings.

## Context & Background

Search counts, maintenance calls, graph self-agreement, and session cache ratios do not establish net cost or requirement correctness. The missing baseline must be measured.

## Acceptance Criteria

- [x] **AC01:** A versioned fixed task set covers implementation discovery, shared-method impact, authorization references, name collision, existing-module extension, stale bindings, and an unmapped feature.
- [x] **AC02:** Each task has independently reviewed relevant files/ranges/dependencies and correctness checks; expected answers are not generated from KG mappings.
- [x] **AC03:** Both discovery methods use the same source snapshot, task, model/harness configuration and stopping rule; order is counterbalanced for model runs, with at least three paired repetitions.
- [x] **AC04:** Acceptance requires no loss of relevant-file/dependency recall or critical contract/authorization correctness on any fixed task. Compact-route output is smaller than legacy full output on the same fixtures.
- [x] **AC05:** Report input/cache/output categories, reads/ranges, search scope, latency, mapping authoring, maintenance and repairs. Amortization uses observed later reuse and a stated observation horizon.
- [x] **AC06:** Missing model usage, incomplete attribution, different workloads, or unrecoverable pre-build snapshots yield inconclusive economics. A regression blocks the new default; no result claims an unmeasured dollar or defect reduction.

**Edge cases:** The failure and incomplete-data cases above are required assertions, not optional examples. Unsupported input is rejected with a bounded diagnostic.

## Interaction Contract

No graphical UI. The supported entry points are local CLI/MCP queries and typed planning/feature operations.

QE runs local deterministic fixtures and optional explicitly configured model pilot; reviewer approves ground truth; PM records measured, regressed or inconclusive outcome without changing approvals automatically.

Only role-owned shards are editable semantic source. Source precedence and explicit lifecycle approvals remain unchanged. For mutations, verify on a fresh process/reload, compare artifact hashes, and retain an audit result; read-only commands must leave source artifacts unchanged.

## Data Requirements

**Required Fields:** Task/source versions, independent ground truth/provenance, paired method/configuration, correctness, observed cost categories, coverage limits and observation horizon.

**Optional Fields:** Only documented diagnostic detail; absent measured usage remains null.

**Validation Rules:** Repository-relative references resolve inside the selected product root. Versioned JSON matches the architecture contract. Unknown/partial states never imply complete coverage.

## Role-Based Visibility

Architect owns shared semantics/bindings; PM owns feature intent and explicit scope decisions; implementers change tooling; QE/Code Reviewer verify results. OS permissions authorize local writes. Read-only retrieval cannot grant approval or bypass filesystem authorization. Consumer-specific secrets and source bodies are excluded from exported diagnostics.

## Non-Functional Expectations

Deterministic fixture output; bounded diagnostics; explicit incomplete coverage; CLI/MCP compatibility. Existing lifecycle approvals and security boundaries are preserved. No LLM call participates in deterministic generation. The build plan specifies per-story tests.

## Dependencies

- F0010-S0003 — contract/integration prerequisite; fixture-driven work may start independently.
- F0010-S0004 — contract/integration prerequisite; fixture-driven work may start independently.
- F0010-S0005 — contract/integration prerequisite; fixture-driven work may start independently.
- F0010-S0006 — contract/integration prerequisite; fixture-driven work may start independently.

## Out of Scope

A universal savings percentage, uncontrolled feature-to-feature comparisons, mandatory paid model calls in CI, or treating every grep as failure.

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
