# F0010-S0002 — Compact routing and symbol ranges

## Story Header

**Story ID:** F0010-S0002
**Feature:** F0010 — Knowledge Graph Reliability and Efficient Retrieval
**Title:** Compact routing and symbol ranges
**Priority:** High
**Phase:** MVP
**Status:** Done

## User Story

**As a** implementation agent
**I want** retrieve relevant files, symbol ranges, authoritative references, and coverage limits in a bounded response
**So that** I can inspect the necessary source without loading the full graph or an oversized neighborhood.

## Context & Background

The workflow starts at tier 1, but feature tiers 1-3 discard code paths. Existing symbols already have end_line. Large impact queries can overwhelm the context.

## Acceptance Criteria

- [x] **AC01:** A mapped feature and story return existing implementation paths and available start/end symbol lines through an explicit compact routing view at the initial workflow tier.
- [x] **AC02:** CLI and MCP routing views have equivalent semantics, stable ordering, and the same source-precedence rules; old CLI/MCP calls retain their documented legacy shapes.
- [x] **AC03:** Default compact output fits a proposed 16,384-byte UTF-8 budget and 100-item ceiling. These architecture targets were approved on 2026-12-05. Larger fixtures emit counts, omitted categories, incomplete coverage, and a follow-up route.
- [x] **AC04:** No truncation may claim complete or convert omitted matches into a trustworthy negative result. A request below the minimum valid envelope is rejected with a bounded diagnostic.
- [x] **AC05:** Unmapped features, unavailable language indexes, stale ranges, duplicate symbol names, and unknown nodes are distinguishable. A stale range directs verification against the current source.
- [x] **AC06:** Impact/risk commands support bounded summaries and deliberate full output to a local artifact; the response includes an audit reference rather than the full artifact body.

**Edge cases:** The failure and incomplete-data cases above are required assertions, not optional examples. Unsupported input is rejected with a bounded diagnostic.

## Interaction Contract

No graphical UI. The supported entry points are local CLI/MCP queries and typed planning/feature operations.

Read-only CLI/MCP query; optional explicit full-output artifact is confined to the chosen local output path and never mutates source graph shards.

Only role-owned shards are editable semantic source. Source precedence and explicit lifecycle approvals remain unchanged. For mutations, verify on a fresh process/reload, compare artifact hashes, and retain an audit result; read-only commands must leave source artifacts unchanged.

## Data Requirements

**Required Fields:** Target, matched node IDs, code routes, source references, file hashes and symbol ranges when known, completeness status, omitted counts, continuation command, serialized byte count.

**Optional Fields:** Only documented diagnostic detail; absent measured usage remains null.

**Validation Rules:** Repository-relative references resolve inside the selected product root. Versioned JSON matches the architecture contract. Unknown/partial states never imply complete coverage.

## Role-Based Visibility

Architect owns shared semantics/bindings; PM owns feature intent and explicit scope decisions; implementers change tooling; QE/Code Reviewer verify results. OS permissions authorize local writes. Read-only retrieval cannot grant approval or bypass filesystem authorization. Consumer-specific secrets and source bodies are excluded from exported diagnostics.

## Non-Functional Expectations

Deterministic fixture output; bounded diagnostics; explicit incomplete coverage; CLI/MCP compatibility. Existing lifecycle approvals and security boundaries are preserved. No LLM call participates in deterministic generation. The build plan specifies per-story tests.

## Dependencies

- F0010-S0001 — contract/integration prerequisite; fixture-driven work may start independently.

## Out of Scope

Automatic source editing, whole-file bodies, mandatory semantic search, or changing legacy tier behavior without compatibility support.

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
