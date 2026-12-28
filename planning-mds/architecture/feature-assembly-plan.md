# Feature Assembly Plan Index

## Purpose

This file is the cross-feature sequencing view. Implementation-level detail remains in each feature-local plan so it archives with the feature.

## Active Plans

| Feature | Status | Execution Plan | Dependency Position |
|---------|--------|----------------|---------------------|
| F0001 — Tmux-Native Agent Cockpit | G0 validated; implementation next | [`../features/F0001-tmux-native-agent-cockpit/feature-assembly-plan.md`](../features/F0001-tmux-native-agent-cockpit/feature-assembly-plan.md) | First runtime delivery; establishes the native-session identity and read contracts consumed by F0003 and later F0002. |
| F0011 — Engineering Intelligence and Context Retrieval | Delivered and archived 2026-12-27 | [`../features/archive/F0011-engineering-intelligence-and-context-retrieval/feature-assembly-plan.md`](../features/archive/F0011-engineering-intelligence-and-context-retrieval/feature-assembly-plan.md) | Extends delivered F0006 and F0010; F0007's open closeout is an accepted risk. |

## F0010 completed execution

[Knowledge Graph Reliability and Efficient Retrieval](../features/archive/F0010-knowledge-graph-reliability-and-efficient-retrieval/feature-assembly-plan.md) is the delivered F0006/F0007 reliability and retrieval extension (requirements/design approved 2026-12-05; implementation approved and archived 2026-12-06). All eight stories have passing required role evidence, 796 passing tests and 80.74% changed production coverage. Net token economics remain inconclusive. Reliability precedes compact routing, planning/reconciliation and usage work; maintenance reuse follows telemetry; independent benchmarks precede default-promotion and consumer rollout. Existing F0007 closeout remains pending and is not silently completed by this plan.

## Sequencing Constraints

1. F0001 ships the native tmux fallback and local run identity first.
2. F0003 may index and summarize F0001 records but cannot redefine their identity, audit, or redaction meaning.
3. F0002 cannot remove the native path until closeout evidence demonstrates equivalent interactive approvals, terminal visibility, validation gates, and recovery.
4. Shared contract drift found during implementation returns to Architect ownership before the affected implementation checkpoint advances.

