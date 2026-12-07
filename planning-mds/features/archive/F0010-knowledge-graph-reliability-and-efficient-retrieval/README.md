# F0010 — Knowledge Graph Reliability and Efficient Retrieval

**Status:** Archived — Phase A requirements and Phase B architecture approved by the user on 2026-12-05, recorded in planning run `2026-12-02-d6579dae`. Implementation and QA passed; independent Code and Security reviews passed. G4 user approval was recorded 2026-12-06. See ../../../operations/evidence/runs/2026-12-05-7b3eaa95/README.md for the implementation report.

Make the existing compiled graph trustworthy and useful during planning and coding, then measure the complete accuracy/cost tradeoff. Keep scoped grep as a supported fallback and deterministic projection generation outside ordinary model context.

**Archived:** 2026-12-06

## Documents

- [PRD](PRD.md) — Product Manager requirements and scope.
- [Assembly plan](feature-assembly-plan.md) — Architect design, exact implementation paths, contracts and build order.
- [Status and signoffs](STATUS.md).
- [Getting started](GETTING-STARTED.md).
- [Acceptance checklist](acceptance-criteria-checklist.md).
- [Research baseline](research-baseline.md) — reviewed findings and limits of earlier measurements.
- [Accepted ADR](../../../architecture/decisions/ADR-010-kg-reliability-and-bounded-retrieval.md).

## Stories

- [F0010-S0001 — Reliable symbol extraction and cache](F0010-S0001-reliable-symbol-extraction-and-cache.md)
- [F0010-S0002 — Compact routing and symbol ranges](F0010-S0002-compact-routing-and-symbol-ranges.md)
- [F0010-S0003 — Planning scope and retrieval contract](F0010-S0003-planning-scope-and-retrieval-contract.md)
- [F0010-S0004 — As-built binding reconciliation](F0010-S0004-as-built-binding-reconciliation.md)
- [F0010-S0005 — Attributable usage and cost metrics](F0010-S0005-attributable-usage-and-cost-metrics.md)
- [F0010-S0006 — Snapshot-aware maintenance](F0010-S0006-snapshot-aware-maintenance.md)
- [F0010-S0007 — Accuracy and token economics benchmark](F0010-S0007-accuracy-and-token-economics-benchmark.md)
- [F0010-S0008 — Portable contract rollout](F0010-S0008-portable-contract-rollout.md)

## Architectural scope

This is local framework tooling and CLI/MCP behavior, with no HTTP API, application entity change, or new UI. The existing source-shard → compiler → query model remains. A new extraction-completeness receipt, compact routing response, and run-scoped evidence are derived artifacts, not new business entities. See the assembly plan for data relationships and the CLI mutation boundary.
