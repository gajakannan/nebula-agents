# F0010-S0008 — Portable contract rollout

## Story Header

**Story ID:** F0010-S0008
**Feature:** F0010 — Knowledge Graph Reliability and Efficient Retrieval
**Title:** Portable contract rollout
**Priority:** High
**Phase:** MVP
**Status:** Done

## User Story

**As a** consumer repository maintainer
**I want** adopt a versioned tested graph contract with a recovery path
**So that** framework improvements work in both young and mature repositories without hidden local setup.

## Context & Background

Products carry copied tooling and product-specific patches. Transport setup and required language dependencies vary by launch directory and harness.

## Acceptance Criteria

- [x] **AC01:** Publish a manifest of changed generic tooling, schemas, action specs, generated prompts and tests; document version compatibility and consumer pin order.
- [x] **AC02:** Cold-checkout fixtures cover Python-only and mixed-language products, missing dependencies, cache migration, CLI/MCP parity, and explicit product-root resolution from product, framework and workspace launch contexts.
- [x] **AC03:** Diagnose an unavailable MCP transport and provide an equivalent bounded CLI path; no global/workspace MCP configuration is edited without a separate explicit request.
- [x] **AC04:** Product-owned node IDs, policy rules and module names stay in consumer repos. Imported product patches are reviewed against generic fixtures rather than copied blindly.
- [x] **AC05:** Rollback restores the previous tooling/schema version and regeneration from authoritative shards; failed migrations preserve old artifacts and indicate stale coverage.
- [x] **AC06:** A release handoff includes a sanitized adoption/rollback audit record, the benchmark verdict and opt-in compact view. Promoting it to workflow default requires passing accuracy checks and an explicit PM decision on measured or inconclusive economics.

**Edge cases:** The failure and incomplete-data cases above are required assertions, not optional examples. Unsupported input is rejected with a bounded diagnostic.

## Interaction Contract

No graphical UI. The supported entry points are local CLI/MCP queries and typed planning/feature operations.

Maintainer reviews manifest, pins framework revision, installs declared extractors, regenerates under new contract, runs smoke checks, and verifies queries; failure restores prior compatible artifacts and records audit evidence.

Only role-owned shards are editable semantic source. Source precedence and explicit lifecycle approvals remain unchanged. For mutations, verify on a fresh process/reload, compare artifact hashes, and retain an audit result; read-only commands must leave source artifacts unchanged.

## Data Requirements

**Required Fields:** Tool/schema versions, dependency requirements, source/output digests, smoke results, benchmark verdict, adoption/rollback recipe and owner.

**Optional Fields:** Only documented diagnostic detail; absent measured usage remains null.

**Validation Rules:** Repository-relative references resolve inside the selected product root. Versioned JSON matches the architecture contract. Unknown/partial states never imply complete coverage.

## Role-Based Visibility

Architect owns shared semantics/bindings; PM owns feature intent and explicit scope decisions; implementers change tooling; QE/Code Reviewer verify results. OS permissions authorize local writes. Read-only retrieval cannot grant approval or bypass filesystem authorization. Consumer-specific secrets and source bodies are excluded from exported diagnostics.

## Non-Functional Expectations

Deterministic fixture output; bounded diagnostics; explicit incomplete coverage; CLI/MCP compatibility. Existing lifecycle approvals and security boundaries are preserved. No LLM call participates in deterministic generation. The build plan specifies per-story tests.

## Dependencies

- F0010-S0007 — contract/integration prerequisite; fixture-driven work may start independently.

## Out of Scope

Editing consumer application code, silently advancing pins, installing global MCP settings, or claiming products have adopted the change from framework-only tests.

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
