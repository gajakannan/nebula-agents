# F0010-S0005 — Attributable usage and cost metrics

## Story Header

**Story ID:** F0010-S0005
**Feature:** F0010 — Knowledge Graph Reliability and Efficient Retrieval
**Title:** Attributable usage and cost metrics
**Priority:** High
**Phase:** MVP
**Status:** Done

## User Story

**As a** framework operator
**I want** attribute graph retrieval, authoring, maintenance, and repair measurements to the actual run
**So that** I can compare accuracy and cost without interpreting missing or estimated values as savings.

## Context & Background

Retrieval emptiness tests a scope key absent from successful payloads. Context tags are often null, implicit run IDs are process-local, and session capture sums turns outside the run window.

## Acceptance Criteria

- [x] **AC01:** Explicit CLI identity overrides supplied run context, which overrides an ad-hoc identifier. Event metadata records action, feature when scoped, gate, mode, source, and query kind.
- [x] **AC02:** Successful feature slices are not empty. Intentional negative defines results, empty untested findings, missing mappings, partial output, and extraction failures have distinct outcomes.
- [x] **AC03:** Run usage includes only matching identified turns within the closed UTC run window, deduplicated by harness/message identity. Whole-session totals are separately labeled.
- [x] **AC04:** Sessions spanning multiple runs, parallel sessions, absent identity, and ambiguous attribution report coverage and exclusions; unsupported usage fields remain null.
- [x] **AC05:** Input, cached input, cache creation, output and reasoning are separate, without double-counting reasoning included in output. Payload chars/4 is labeled estimated; fixed cost weights are not billing dollars.
- [x] **AC06:** Only observed terminal outcomes qualify success metrics; absence of escalation is not proof of success. Per-run summaries survive telemetry rotation and redact private transcript and credential data.

**Edge cases:** The failure and incomplete-data cases above are required assertions, not optional examples. Unsupported input is rejected with a bounded diagnostic.

## Interaction Contract

No graphical UI. The supported entry points are local CLI/MCP queries and typed planning/feature operations.

Capture explicit normalized events into run-scoped evidence; aggregate read-only transcripts only when provided; atomically write a summary and keep prior raw evidence append-only.

Only role-owned shards are editable semantic source. Source precedence and explicit lifecycle approvals remain unchanged. For mutations, verify on a fresh process/reload, compare artifact hashes, and retain an audit result; read-only commands must leave source artifacts unchanged.

## Data Requirements

**Required Fields:** Schema version, run/session/message identity, UTC window, activity, model/harness, measured token categories, estimate method, outcome reference, attribution coverage and exclusions.

**Optional Fields:** Only documented diagnostic detail; absent measured usage remains null.

**Validation Rules:** Repository-relative references resolve inside the selected product root. Versioned JSON matches the architecture contract. Unknown/partial states never imply complete coverage.

## Role-Based Visibility

Architect owns shared semantics/bindings; PM owns feature intent and explicit scope decisions; implementers change tooling; QE/Code Reviewer verify results. OS permissions authorize local writes. Read-only retrieval cannot grant approval or bypass filesystem authorization. Consumer-specific secrets and source bodies are excluded from exported diagnostics.

## Non-Functional Expectations

Deterministic fixture output; bounded diagnostics; explicit incomplete coverage; CLI/MCP compatibility. Existing lifecycle approvals and security boundaries are preserved. No LLM call participates in deterministic generation. The build plan specifies per-story tests.

## Dependencies

- F0010-S0002 — contract/integration prerequisite; fixture-driven work may start independently.

## Out of Scope

Provider billing integration, guessed prices, automatic home-directory transcript uploads, or collecting source bodies.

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
