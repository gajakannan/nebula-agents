# F0010-S0003 — Planning scope and retrieval contract

## Story Header

**Story ID:** F0010-S0003
**Feature:** F0010 — Knowledge Graph Reliability and Efficient Retrieval
**Title:** Planning scope and retrieval contract
**Priority:** High
**Phase:** MVP
**Status:** Done

## User Story

**As a** planning architect
**I want** connect the existing capabilities a feature will modify and retain compact retrieval evidence
**So that** the implementation handoff starts from known code and explicit uncertainty.

## Context & Background

Feature mappings often describe new capabilities while omitting existing shared code. Prose, specs, skills, and ontology guidance conflict about raw-layer loading and generated-file authoring.

## Acceptance Criteria

- [x] **AC01:** A planning fixture that extends existing shared code includes those canonical nodes in affects and names the source artifacts that justify the relationship.
- [x] **AC02:** Anticipated new files are listed in the assembly binding plan separately from verified existing bindings. A planned path does not bypass the current no-matching-file validation.
- [x] **AC03:** Plan/build/feature/review/defect guidance consistently uses query-first routing and shard-only authoring. Routine context loading excludes entire generated layers and broad generated diffs.
- [x] **AC04:** G0 evidence records the query target, graph/input fingerprint, compact-result artifact, relevant source references, coverage gaps and their disposition; a missing/unmapped result permits a justified narrow search.
- [x] **AC05:** A freshly initialized product can produce a plan with an explicit no-existing-code rationale. Retrieval evidence presence alone never establishes architecture approval.
- [x] **AC06:** Generated prompts reflect active action specs; historical policy fixtures keep their prior semantics. Authorization, approvals, and audit provenance remain under their existing owners.

**Edge cases:** The failure and incomplete-data cases above are required assertions, not optional examples. Unsupported input is rejected with a bounded diagnostic.

## Interaction Contract

No graphical UI. The supported entry points are local CLI/MCP queries and typed planning/feature operations.

PM authors feature intent and stories; Architect maps existing semantics and proposed paths; compiler generates views; user approval remains explicit.

Only role-owned shards are editable semantic source. Source precedence and explicit lifecycle approvals remain unchanged. For mutations, verify on a fresh process/reload, compare artifact hashes, and retain an audit result; read-only commands must leave source artifacts unchanged.

## Data Requirements

**Required Fields:** Feature/story IDs, existing-node references with source provenance, planned paths, query fingerprint, gaps and fallback reason; no raw session transcript required.

**Optional Fields:** Only documented diagnostic detail; absent measured usage remains null.

**Validation Rules:** Repository-relative references resolve inside the selected product root. Versioned JSON matches the architecture contract. Unknown/partial states never imply complete coverage.

## Role-Based Visibility

Architect owns shared semantics/bindings; PM owns feature intent and explicit scope decisions; implementers change tooling; QE/Code Reviewer verify results. OS permissions authorize local writes. Read-only retrieval cannot grant approval or bypass filesystem authorization. Consumer-specific secrets and source bodies are excluded from exported diagnostics.

## Non-Functional Expectations

Deterministic fixture output; bounded diagnostics; explicit incomplete coverage; CLI/MCP compatibility. Existing lifecycle approvals and security boundaries are preserved. No LLM call participates in deterministic generation. The build plan specifies per-story tests.

## Dependencies

- F0010-S0002 — contract/integration prerequisite; fixture-driven work may start independently.

## Out of Scope

A blanket grep ban, fabricated future bindings, runtime permissions changes, or automatic approval.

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
