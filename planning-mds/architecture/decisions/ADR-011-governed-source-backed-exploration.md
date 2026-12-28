# ADR 011 — Governed, source-backed context exploration

**Date:** 2026-12-25
**Feature:** F0011 Engineering Intelligence and Context Retrieval
**Owner:** Architect
**Accepted:** 2026-12-25 — operator approval recorded in planning run `2026-12-25-4457a941`

## Status

- [ ] Proposed
- [x] Accepted
- [ ] Superseded
- [ ] Rejected

## Context

ADR-010 gave agents bounded routes and ranges and deliberately returned no source bodies. F0011's approved requirements add one opt-in operation that returns governing references and verified source together. That raises four questions ADR-010 does not answer: which data proves a reference set is current, when an old symbol range may be trusted, where refreshed indexes live, and what source may be served.

Measured on 2026-12-25, reading and validating all authored shards takes about 0.1 s in nebula-agents, 0.4 s in insurance-brain and 0.8 s in insurance-crm. Loading the full compiled bundle takes 1.0 s, 2.9 s and 2.8 s.

## Decision

1. **References come from authored shards, not the projection.** Every request reads `kg-source/**`, resolves references from it and pins the shard and document hashes. The committed projection still omits edges of `coverage_excluded` features and is unchanged.
2. **Three kinds of trust stay separate:** reference freshness, extraction freshness and content verification. None implies another.
3. **Refreshed indexes go to an untracked, content-addressed store** at `.kg-state/explore/generations/`. A refresh never writes, or marks stale, the committed generation.
4. **Old ranges need proof.** After a failed refresh, an indexed range is reused only when every input that could change it is shown to match. Otherwise the caller may request a raw range, labeled as having no symbol trust.
5. **Source serving is local, read-only and denied by default outside Git-visible, non-excluded files.** Source text never enters receipts or telemetry.
6. **The operation is opt-in per checkout** through an untracked setting. Disabled is the default, and disabling restores F0010 behavior exactly.
7. **CI checks extraction inputs only.** Planning-only shard changes do not require extraction tooling.

```text
kg-source shards + documents --(read + hash each request)--> references + scope
committed index --valid?--> use | --stale--> untracked refresh --failed--> proven range | raw range
references first, then source, related decisions, routes --> one bounded packet
```

## Compatibility with ADR-010

ADR-010 stays Accepted and unmodified. The 16,384-byte and 100-item defaults, the 1,024–1,048,576 byte range, explicit incompleteness, and "caches never approve anything" all carry over. Its no-source-body rule continues to apply to `lookup`, `hint` and `blast`; only the new operation returns source.

## Options considered

1. **Keep excluded features' edges in the projection.** Simple to read, but changes a committed contract for every consumer and still goes stale between compiles.
2. **Refresh the committed index in place.** Fewer moving parts, but a read would dirty the worktree and could commit unreviewed output.
3. **Read authored facts and use a separate cache.** Selected. It costs under a second per request and leaves committed files alone.

## Consequences

- Each request pays the shard read; consumers with larger graphs pay more. S0001 freezes the limit.
- Shared source is common: in nebula-agents most KG tooling belongs to several features, so source-only requests will usually return `scope_ambiguous`. Callers should pass a scope.
- The shard validator must accept `supersedes` on ADR nodes. The ontology already declares that edge, but no ADR shard can record it today.
- Concept-level `governed_by` is read if present, but the shard validator does not accept it yet. Adding it is a separate ontology decision.

## Security notes

No network, service or new permission. Paths are checked for traversal, symlinks, Git visibility, `.agentignore` and a secret-file denylist before opening. Repository text is untrusted data and is never executed or treated as an instruction. A receipt authorizes nothing.

## References

- [Requirements](../../features/archive/F0011-engineering-intelligence-and-context-retrieval/PRD.md)
- [Assembly plan](../../features/archive/F0011-engineering-intelligence-and-context-retrieval/feature-assembly-plan.md)
- [ADR-010](ADR-010-kg-reliability-and-bounded-retrieval.md)
