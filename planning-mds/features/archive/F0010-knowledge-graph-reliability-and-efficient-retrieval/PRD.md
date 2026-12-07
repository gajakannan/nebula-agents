# F0010 — Knowledge Graph Reliability and Efficient Retrieval PRD

## Feature Header

**Feature ID:** F0010
**Feature Name:** Knowledge Graph Reliability and Efficient Retrieval
**Priority:** High
**Phase:** MVP
**Status:** Archived - accepted and delivered 2026-12-06 (Phase A/B approved 2026-12-05; G4 approved 2026-12-06)
**Author:** Product Manager role
**Date:** 2026-12-02

## Feature Statement

**As a** maintainer delivering features through Nebula Agents
**I want** trustworthy, compact graph routing during planning and coding with proportionate upkeep
**So that** agents find existing implementation and dependencies accurately, and any claimed token saving includes maintenance and repair costs.

## Business Objective

- **Goal:** Improve useful discovery while preserving authoritative-source verification and lifecycle safety.
- **Baseline:** The [research baseline](research-baseline.md) records missing TypeScript symbols, incomplete feature routes, contradictory instructions, and defective usage attribution. No causal net-token baseline exists.
- **Metrics:** Independently judged relevant-file/dependency recall; critical contract correctness; compact payload size; source ranges opened; model input/cache/output categories; generation/repair activity and latency.
- **Targets:** Zero silent required-extractor failures; explicit coverage dispositions for touched source; no accuracy loss on fixed comparison tasks; smaller compact responses than legacy full responses; fewer equivalent generation subprocesses on unchanged-stage fixtures. No fabricated savings percentage or dollar claim.
- **Economic decision:** S0007 must report savings, regression, or inconclusive results. Failure to obtain comparable usage blocks a savings claim; it does not erase independently verified reliability improvements. Default promotion requires an explicit PM decision after accuracy passes.

## Problem Statement

The KG is already used before coding and supports scoped source searches. Its value is limited by unreliable extraction, incomplete mappings to existing code, expanded payloads needed to obtain paths, and repeated maintenance orchestration. Rebuilding generated YAML is local computation; agent authoring, context exposure, diagnostics and repair are the model costs to control.

Desired behavior is query → inspect relevant authoritative source/ranges → narrow search if needed → implement → reconcile actual changes. The graph remains a retrieval aid, not proof of requirement correctness.

## Personas

| Persona | Job and success evidence |
|---|---|
| Planning architect | Extend existing behavior without missing shared modules or inventing unavailable bindings |
| Implementing agent | Obtain useful bounded paths/ranges and verify source details |
| Reviewing architect / QE | Verify as-built discoverability against actual files and independent expectations |
| Framework/consumer maintainer | Reproduce extraction, migrate caches and adopt/rollback a versioned contract |
| Product owner | Separate accuracy benefit, observed token cost and unproven savings |

## Scope & Boundaries

**In Scope:** Required-language extraction/cache reliability; compact routing and existing symbol ranges; bounded impact output; mapping existing surfaces at planning time; changed-path reconciliation; consistent generic instructions; run-attributed usage; conservative unchanged-stage generation reuse; independent benchmark; portable rollout.

**Out of Scope:** Replacing the YAML/shard architecture or adding a graph database; application/runtime ontology changes; mandatory zero-grep operation; global 100% file coverage; unbounded repo-wide backfills; removing committed indexes; global MCP setup; auto-approval; billing integration; unrequested consumer source or pin edits; training or model-based generation of structural truth.

## Acceptance Criteria Overview

- [x] Required extraction failures block fresh-index acceptance and cannot poison caches.
- [x] Initial routing returns useful files/ranges plus honest gaps with bounded CLI/MCP output.
- [x] Plans connect existing modified semantics and retain proposed future paths separately.
- [x] Reconciliation verifies actual matching paths and explicit dispositions; report assertions are testable.
- [x] Events and usage identify runs/outcomes, distinguish estimates, and isolate run windows.
- [x] Identical-stage generation reuse is invalidated by every declared dependency change and never substitutes for approval/final freshness.
- [x] Paired discovery tasks preserve accuracy; cost statements include maintenance, limitations and observed reuse.
- [x] Cold-checkout compatibility, migration, rollback and staged consumer adoption are documented and tested.

## UX / Screens

No UI — local framework tooling and machine-readable CLI/MCP responses only. Human summaries expose target, matched files/ranges, completeness, omissions, and next command. Detailed results are explicit local artifacts rather than automatic large context blocks.

**Key Workflows:** (1) plan an extension; (2) inspect source and impact; (3) regenerate/reconcile after implementation; (4) measure and adopt a versioned tooling release. Mutation entry points and fresh-process evidence are specified in each story and the assembly plan.

## Screen Layouts (ASCII)

No screen layouts apply. CLI workflow:

```text
target -> compact route -> verify raw ranges/contracts -> narrow search if gaps
       -> implement -> extraction/reconciliation -> post-archive freshness
       -> independent accuracy/cost report -> explicit adoption decision
```

## Data Requirements

Extraction completeness and cache identity, compact routes and stale/partial flags, per-path reconciliation dispositions, run-attributed telemetry, stage-local generation receipts, and independent benchmark ground truth. Schema versions and compatibility must be explicit. Measurements must not include source bodies or secrets by default.

## Role-Based Access

| Role | Responsibility and boundary |
|---|---|
| PM | Requirements, priority, measured economic verdict and explicit default-promotion decision |
| Architect | Canonical semantics, mappings/bindings, contracts, G7 dispositions and migration design |
| Backend/tooling developer | Python/Node/.NET extraction and query implementation; no unilateral canonical scope decisions |
| QE / Code Reviewer | Independent acceptance and regression evidence |
| Security Reviewer | Path containment, artifact publication and telemetry privacy |
| DevOps | Cold-checkout dependencies, CI fixtures and release packaging |

Local OS permissions remain the execution authority. No new application role or remote authorization policy is introduced.

## Success Criteria

Reliability and accuracy targets above pass. The route fixture uses existing symbol ranges, not full files by default. A no-op stage avoids duplicate eligible generation. The economic report discloses observation windows and amortized reuse; an unknown value remains unknown.

## Risks & Assumptions

- The approved compact defaults are 16 KiB / 100 items; incompleteness must be explicit rather than silently sacrificing recall.
- Reuse dependency omissions can create stale results; unknown/volatile dependencies force execution, and final validation never reuses a pass.
- Copied toolchains contain consumer patches; adoption is explicit and versioned rather than a blind overwrite.
- File discoverability is a proxy for retrieval reach, not architectural adequacy. Independent correctness checks remain required.
- Closed-loop metrics can appear favorable if expected answers come from the graph; benchmark ground truth is reviewed independently.

## Dependencies

- F0006 compiled projection and source ownership are retained and extended.
- F0007 active typed operations/specs provide integration seams; outstanding F0007 closeout is visible and not asserted complete here.
- F0003 stable evidence/runtime boundaries are reused conceptually; this feature does not change its runtime API or require F0002/F0004/F0009 completion.
- Consumer rollout follows framework publication; consumer code/policy repairs remain product-owned.

## Related Stories

- [F0010-S0001 — Reliable symbol extraction and cache](F0010-S0001-reliable-symbol-extraction-and-cache.md)
- [F0010-S0002 — Compact routing and symbol ranges](F0010-S0002-compact-routing-and-symbol-ranges.md)
- [F0010-S0003 — Planning scope and retrieval contract](F0010-S0003-planning-scope-and-retrieval-contract.md)
- [F0010-S0004 — As-built binding reconciliation](F0010-S0004-as-built-binding-reconciliation.md)
- [F0010-S0005 — Attributable usage and cost metrics](F0010-S0005-attributable-usage-and-cost-metrics.md)
- [F0010-S0006 — Snapshot-aware maintenance](F0010-S0006-snapshot-aware-maintenance.md)
- [F0010-S0007 — Accuracy and token economics benchmark](F0010-S0007-accuracy-and-token-economics-benchmark.md)
- [F0010-S0008 — Portable contract rollout](F0010-S0008-portable-contract-rollout.md)

## Rollout & Enablement

Use Now/Next/Later for sequencing: proposed **Next**, alongside existing framework hardening without changing the current runtime roadmap. Deliver S0001 first, S0002 next, S0003/S0005 with fixtures, S0004 after planning integration, S0006 after telemetry, then S0007/S0008. Compact view is opt-in during compatibility testing. Promotion requires independent accuracy evidence and PM review of measured/inconclusive economics. Planning was approved on 2026-12-05 and implementation was accepted at G4 on 2026-12-06. Default promotion of the routing view still requires an explicit PM decision.
