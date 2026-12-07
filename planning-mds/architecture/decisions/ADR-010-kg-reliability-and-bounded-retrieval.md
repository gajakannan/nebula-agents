# ADR 010 — Reliable extraction and bounded knowledge graph retrieval

**Date:** 2026-12-02
**Feature:** F0010 Knowledge Graph Reliability and Efficient Retrieval
**Owner:** Architect
**Accepted:** 2026-12-05 — user authorization recorded in planning run `2026-12-02-d6579dae`

## Status

- [ ] Proposed
- [x] Accepted
- [ ] Superseded
- [ ] Rejected

## Context

The existing shard/compiler/query design provides useful routing and reproducibility. Missing extractor results can become successful empty caches, the normal feature workflow starts with summaries that omit file paths, and bookkeeping metrics do not isolate graph cost or correctness. Graph generation is local computation; large model-visible payloads and repeated agent work determine much of its token overhead.

## Decision Drivers

Trustworthy negatives, useful planning/code routes, bounded context, legacy compatibility, independently measured accuracy, conservative maintenance reuse and portable adoption.

## Decision

Retain role-owned source shards and committed generated indexes. Introduce explicit extraction completeness and versioned binding-aware cache identity; failed generation cannot publish fresh success. Add an opt-in bounded routing view exposing existing paths/ranges, authoritative references and explicit missing/partial/stale coverage. Preserve legacy query shapes. Strengthen active planning/G7 evidence with verified existing references and changed-path dispositions. Attribute usage to identified run-window turns and qualify outcomes honestly. Permit only proven deterministic same-stage generation reuse, with final freshness and human approvals executed anew.

```text
authoritative shards + source -> complete deterministic generation -> indexes
indexes -> bounded routes + gaps -> verify raw source -> changed-path reconciliation
                       run evidence -> independent accuracy/cost comparison
```

The approved defaults are 16 KiB and 100 items for compact responses. Truncation always signals incompleteness and a follow-up route. Generation caches are optimization artifacts, never approval authority.

## Options Considered

1. Retain current behavior and add mandatory query counts: low change cost, but preserves silent extraction failures and may add ceremonial calls.
2. Replace the graph with a new database or semantic search platform: higher operational and migration cost without first fixing existing contract defects.
3. Harden the existing design with explicit completeness, compact routing and independent evaluation: selected design; preserves useful infrastructure while targeting demonstrated gaps.

## Pros / Cons

The proposal improves routing reliability and makes model exposure measurable without adding services. It introduces schema/cache migration work and requires careful partial-result semantics. Conservative invalidation can increase local computation; that cost is preferable to stale results and must be measured separately from model tokens.

## Consequences

Implement F0010's eight stories in their dependency order. Keep planned future paths separate from verified live bindings. Do not remove committed symbols or alter consumer application policies as a shortcut. Publish framework changes before consumers adopt; retain rollback. Economic findings may be inconclusive even when reliability improvements are demonstrated.

## Security & Compliance Notes

No remote service or application permission change. Preserve local OS authority, source/evidence path containment, symlink checks, source-body/secret minimization and explicit lifecycle approval. Output artifacts and publication receipts require integrity checks; receipts do not authorize changes. No regulatory or business correctness claim follows from a graph validation pass.

## References

- [Requirements](../../features/F0010-knowledge-graph-reliability-and-efficient-retrieval/PRD.md).
- [Implementation plan and exact contracts](../../features/F0010-knowledge-graph-reliability-and-efficient-retrieval/feature-assembly-plan.md).
- [Research baseline](../../features/F0010-knowledge-graph-reliability-and-efficient-retrieval/research-baseline.md).
- [Existing solution patterns](../SOLUTION-PATTERNS.md).

## Follow-up Actions

- [x] PM records user approval of requirements and measurable acceptance on 2026-12-05.
- [x] Architect records user approval of numeric bounds, publication protocol and reuse eligibility on 2026-12-05.
- [ ] QE/Code Reviewer/Security/DevOps verify the implementation and portability evidence.
- [ ] PM records the observed economic verdict and default-promotion decision after independent accuracy passes.
