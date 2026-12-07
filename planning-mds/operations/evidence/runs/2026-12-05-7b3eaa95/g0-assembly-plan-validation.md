# F0010 G0 Assembly Plan Validation

Reviewer: Codex / Architect
Date: 2026-12-05
Result: PASS

## Scope and approved requirements

The approved F0010 plan and eight stories define local KG tooling, query adapters, action guidance, reconciliation, telemetry, bounded generation reuse, independent benchmarks and rollout. Phase A+B approval is in planning run 2026-12-02-d6579dae. ADR-010 is Accepted. No consumer source change or runtime ontology change is included.

## Architecture and buildability

Exact paths and code contracts are in feature-assembly-plan.md. S0001 extraction precedes S0002 routing; S0003/S0005 provide planning and attribution before S0004/S0006; S0007 evaluates independent ground truth and S0008 packages rollout. Python is the primary tooling language with Node/ts-morph and Roslyn subprocess adapters. No UI or HTTP endpoints apply.

## Role split and validation

Backend/tooling owns the implementation; QE owns behavioral and regression evidence; DevOps owns isolated Python/Node/.NET validation; Code Reviewer and Security Reviewer review independently in parallel under their SKILL contracts. Architect owns binding semantics and G7; PM owns G4 approval and eventual closeout. Required roles match STATUS.md. Implementation will stop at G4 for user approval; planning approval is not a substitute.

## Knowledge-Graph Binding Plan

Extend capability:compiled-kg-projection and capability:kg-reliability-and-efficient-retrieval. Existing scripts/kg/*.py and action/telemetry seams are known routes. New extraction_contract.py, routing.py, reconcile.py, benchmark.py and kg_generation_receipts.py and focused tests become as-built bindings at G7; planned future files are not treated as existing. Pre-build graph snapshots are under artifacts/pre-build. Raw source remains authoritative.

## Risks and integration checkpoints

Required extractor failure must preserve prior artifacts; compact partial results must never imply absence; generation receipts cannot authorize approval or skip final freshness; active action changes must preserve this run's starting contract and immutable history. Fixed task ground truth is independent of KG mappings. Economics may be inconclusive if model usage cannot be attributed.
