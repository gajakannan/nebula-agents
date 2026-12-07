# F0010-S0001 — Reliable symbol extraction and cache

## Story Header

**Story ID:** F0010-S0001
**Feature:** F0010 — Knowledge Graph Reliability and Efficient Retrieval
**Title:** Reliable symbol extraction and cache
**Priority:** Critical
**Phase:** MVP
**Status:** Done

## User Story

**As a** framework maintainer
**I want** trust that required language extraction completed before accepting the graph
**So that** missing tooling or old cache entries cannot silently hide existing implementation.

## Context & Background

Missing subprocess extractors return empty results today. Content-only file caches can retain failed extraction and old binding ownership. A validated existing record does not prove extraction completeness.

## Acceptance Criteria

- [x] **AC01:** Given bound Python, C#, and TypeScript fixtures, when a required extractor is missing, times out, returns invalid JSON, or exits nonzero, regeneration exits nonzero and identifies language, affected files, and remediation.
- [x] **AC02:** A valid empty parse is distinguishable from failed extraction. Failure writes no successful cache entry; installing the extractor retries an unchanged file.
- [x] **AC03:** Changing a file binding, extractor contract/version, or compilation inputs invalidates the affected cache. Cold and warm extraction produce equivalent semantic records and coverage-gap findings.
- [x] **AC04:** Previously valid indexes survive a failed regeneration, remain explicitly stale, and cannot satisfy a fresh-required reconciliation. Multi-language publication is all-or-nothing.
- [x] **AC05:** The subprocess test covers a binding move for unchanged code, cross-file changes affecting callers, and a missing TypeScript toolchain followed by recovery.
- [x] **AC06:** Audit evidence records extraction completeness and failure without credentials, source bodies, or an unbounded cache dump.

**Edge cases:** The failure and incomplete-data cases above are required assertions, not optional examples. Unsupported input is rejected with a bounded diagnostic.

## Interaction Contract

No graphical UI. The supported entry points are local CLI/MCP queries and typed planning/feature operations.

Regenerate command -> per-language result -> staged index/cache -> atomic publication after every required language succeeds. Failure preserves prior artifacts; a fresh invocation rechecks availability.

Only role-owned shards are editable semantic source. Source precedence and explicit lifecycle approvals remain unchanged. For mutations, verify on a fresh process/reload, compare artifact hashes, and retain an audit result; read-only commands must leave source artifacts unchanged.

## Data Requirements

**Required Fields:** Extractor language, file digest, binding-set digest, tool version, compilation fingerprint, success/error state, parsed-file counts; optional concise diagnostics.

**Optional Fields:** Only documented diagnostic detail; absent measured usage remains null.

**Validation Rules:** Repository-relative references resolve inside the selected product root. Versioned JSON matches the architecture contract. Unknown/partial states never imply complete coverage.

## Role-Based Visibility

Architect owns shared semantics/bindings; PM owns feature intent and explicit scope decisions; implementers change tooling; QE/Code Reviewer verify results. OS permissions authorize local writes. Read-only retrieval cannot grant approval or bypass filesystem authorization. Consumer-specific secrets and source bodies are excluded from exported diagnostics.

## Non-Functional Expectations

Deterministic fixture output; bounded diagnostics; explicit incomplete coverage; CLI/MCP compatibility. Existing lifecycle approvals and security boundaries are preserved. No LLM call participates in deterministic generation. The build plan specifies per-story tests.

## Dependencies

- Existing F0006 compiled graph and F0007 typed action operations; no new feature dependency.

## Out of Scope

No new language, runtime ontology inference, or product-specific module naming.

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
