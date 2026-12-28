# F0011 — Engineering plan and review disposition

**Date:** 2026-12-25
**Status:** Planning input; not an accepted ADR or implementation assembly plan.

## Source and scope

This feature incorporates the [SpannerCG-inspired engineering intelligence handoff](nebula-spannercg-engineering-intelligence-handoff.md), v1.0, and the two reviews in the originating conversation. Reviewed Nebula revision: `d9bb977594539d94c85db73a36b7ef2123621868`. Reconcile against the active tree when architecture starts. Vendor runtime behavior and savings have not been independently reproduced.

Preserve one authoritative home per fact: raw source/approved documents, governed authored shards and deterministic generated projections. Preserve F0006 integration, F0010 reliability and ADR-010. Local execution remains available; Spanner is not required. No LLM participates in mechanical compilation, extraction, merge, ranking or publication.

## Delivery boundaries

| Original package | Treatment | Entry / exit evidence |
|------------------|-----------|-----------------------|
| 0 Baseline and alignment | F0011-S0001 | Actual compact-routing usage, pinned tasks, independent truth, experiment and resource limits frozen before candidate trials |
| A Unified Context Retrieval | F0011-S0002–S0008 | Reference and freshness data fixes, thin capped exploration, CLI/MCP parity, pilot economics and opt-in rollout; S0005 expansion only if the pilot triggers it |
| B Compiler-verified broader intelligence | Future feature proposal; no ID allocated | Observed resolution/coverage failures, approved identity/provenance contract, native extractor improvement first, compatibility fixtures |
| C Incremental storage/publication | Future feature proposal; no ID allocated | Measured query/churn bottleneck, B-compatible facts, logical parity, ADR/policy approval and rollback |
| D Federation | Future feature proposal; no ID allocated | Concrete authorized cross-repository task, stable local snapshots, versioned joins, access and operational policy |

F0011 may complete without B–D. Their planning records stay here until a later operator decision allocates separate features. They are not partially implemented F0011 stories and cannot be represented as delivered functionality.

## First delivery: compose existing capabilities

The first `kg_explore` slice composes reference discovery, exact symbol lookup and verified source range reads under a hard cap. Task scope (feature/story) and source selection (exact symbol or path/range) are independent and may be combined in one request. Feature-only requests return references and routed file paths; they do not automatically select snippets. Source-only requests infer scope only from current approved bindings and unambiguous authored scope relationships; shared ownership requires explicit selection. Continuation, call paths and test candidates follow only if the S0007 pilot triggers S0005; lexical/concept ranking is a later experiment. Existing narrow tools remain usable. A shared implementation serves CLI/MCP, retaining product selection guards and existing source authority.

The initial backend is the current committed projection. No stable-ID migration, parser addition, database, RWR or adaptive budget is required. Legacy IDs remain accepted. Existing call and synthetic dispatch relationships receive a conservative legacy/unverified representation; unavailable callsite and dispatch data remain null/unknown. A cannot claim per-edge compiler provenance that B has not produced.

Resolve the governing-reference set from underlying authored/compiled facts, not a pre-trimmed routing response. `governed_by` references are mandatory; concept `rationale` ADRs are returned as informational related decisions, subject to operator confirmation. Excluded features keep their authored references. The acceptance suite includes F0011 -> ADR-010 and a consumer `rationale` case; missing evidence cannot yield a complete verdict. Pin applicable mandatory material before code ranking. If it cannot fit, return a blocked/incomplete reference result with a bounded follow-up.

Reference freshness is independent of extraction freshness and is checked before the first response as well as reuse. Read current authorized authored facts or verify that the projection matches its authored inputs, including reference edges, approved bindings for scope resolution, shard membership, ontology/applicability policy and governing document contents. Authored edits without compilation must return updated references or a blocked result, even when source extraction is current. Rebuild reference projections only in the untracked cache or bypass them through authored reads; pin one input/document snapshot per packet and reject unresolved drift. Keep the reference-input identity separate from extraction identity in receipts.

Use exact local source bytes with hash/snapshot/range verification. Detect dependency/input drift as well as file drift. Never slice changed source with old offsets. A stale generation refreshes into an untracked local cache. If refresh fails, unchanged file bytes are necessary but insufficient for indexed range reuse: also validate saved generation/output integrity and matching relevant binding, membership, extractor implementation/contract and compilation/dependency identities. Unrelated drift permits reuse only when that evidence can be proven; otherwise offer a caller-selected raw range or scoped search follow-up. Report content verification, indexed symbol-range trust and range origin separately. A content-verified snippet satisfies raw-read verification for exactly its returned bytes, range and hash; it does not establish symbol identity, complete references or fresh relationships. Edits, needed surrounding context or contract changes require a new read.

Budget defaults are proposed to match F0010's 16,384 bytes and 100 items, while the exploration schema is new and requires approval. S0004 sets item counting, metadata-only references, oversized-symbol splitting and selectors; Phase B defines the schema and default snapshot, plus cursor lifetime if S0005 is triggered. Exploration requests and any continuations stay tied to product, source/graph snapshot, query, policy, ordering, budget and permission state. Changed inputs reject stale continuation rather than mixing snapshots.

Separate mandatory-reference, extraction, traversal and output completeness. Unknown dynamic boundaries and unavailable tests stay visible. No positive completeness flag asserts exhaustive runtime impact. Keep snippets and private reasoning out of receipts and telemetry.

## Feature review corrections — 2026-12-25

These requirement changes address the subsequent feature review; implementation and architecture approval remain pending.

| Gap | Required behavior | Acceptance owner |
|-----|-------------------|------------------|
| Shared source does not identify the task's governing scope | Combine scope with source; infer only unambiguous ownership, validate associations and block complete reference verdicts on ambiguity/mismatch | S0002 AC10–AC11; S0004 AC02/AC11; S0006 AC02 |
| Current source can coexist with outdated authored-reference projections | Check authored-input/document identity on initial retrieval and reuse; use current facts or block, independently of extraction | S0002 AC05/AC12; S0006 AC05 |
| Known-symbol savings do not establish feature-first discovery savings | Freeze and report both task cohorts; include all discovery/read costs and distinguish ordinary follow-ups from capability gaps | S0001 AC10–AC11; S0007 AC04/AC07/AC10; S0008 AC03 |
| Unchanged bytes do not prove old symbol-range trust | Validate range provenance and relevant extraction inputs; distinguish raw content verification from indexed range trust | S0003 AC01/AC03/AC05/AC08/AC10; S0004 AC08 |

## Readiness review corrections — 2026-12-25

These requirement changes address the implementation-readiness review. Requirements were approved on 2026-12-25; Phase B was approved on 2026-12-25.

| Gap | Required behavior | Acceptance owner |
|-----|-------------------|------------------|
| Entry gate required a baseline that S0001 produces | Pin the baseline as S0001's exit gate, before S0002/S0003 | S0001 AC12; feature shard validation gate |
| Feature could not close without separately authorized model trials | Declined trials close economics as inconclusive; S0005 not built and mode stays opt-in | S0007 AC01/AC11; S0005 |
| CI freshness check would fail planning-only changes | Limit the check to inputs that can change extracted symbols | S0003 AC04 |

## Second-review findings incorporated

| Finding | Required disposition | Owner / evidence |
|---------|----------------------|------------------|
| P1 Mandatory-reference discovery is not existing bounded routing | Separate mandatory and related tiers resolved before pruning; excluded-feature, `rationale`, missing target, cycle and budget fixtures | Architect design; S0002 acceptance evidence |
| P1 A cannot manufacture B's edge provenance | Legacy adapter with unverified evidence, unknown callsite/dispatch; no synthetic-to-direct promotion | S0004 labels, S0005 paths if triggered, and S0006 compatibility fixtures |
| P2 One symbol may have several declarations | Future B/C separates logical symbol identity from one-to-many declaration occurrences | Future B/C design and C# partial-type fixtures |
| P2 Raw token savings can hide task failures | Tokens per accepted task include every failed attempt, retry, fallback and repair; report success/blocked counts | S0001 protocol and S0007 evaluation |
| P2 RWR is accidentally mandatory in A4 | Exact-symbol retrieval ships first; concept/lexical ranking, RWR and adaptive policies are gated experiments | S0004 thin slice and S0007 pilot |

## Accuracy gaps observed in the first release — 2026-12-27

Packages B–D and the five second-review findings above are still accounted for. These gaps are input to package B:

- **TypeScript call links depend on installed packages.** With `experience/node_modules` present, regeneration in insurance-crm linked calls to Node's `resolve` to an app function with the same name, and insurance-brain lost one link. Clean clones agree with each other. Resolve links by declaration, not by name.
- **Routing misses files a story needs but does not list.** F0010 routing for F0001-S0004 omits `domain/transitions.py`, because the story does not affect the concept that owns it.
- **Shared tooling is often ambiguous.** A source-only request on a file used by several features needs an explicit scope. This is the approved behavior.
- **Follow-up tracking reads Claude Code transcripts only.** Other tools' follow-up reads stay unknown.

## Follow-on B: identity, evidence and structural coverage

Start with concrete accuracy gaps from F0011 fixtures. Propagate native Roslyn/TypeScript full identifiers and callsites before adding duplicate tooling. Evaluate optional SCIP where it materially improves coverage; validate artifact origin, build/configuration, source membership and freshness. Required compiler coverage must not silently downgrade. Structural extraction, heuristic resolution and compiler bindings remain distinguishable; verified static binding does not establish runtime dispatch.

Separate logical symbol identity from concept membership and snapshot-specific declaration occurrences. A symbol may have multiple declarations in one snapshot, including C# partial types and TypeScript merged declarations. Model identity, declaration occurrences and reference occurrences separately; test overloads, namespace collisions, partial declarations, rebinding and aliases. Preserve ambiguous legacy aliases explicitly. Reserve native `implements`/`overrides` for code relationships; conceptual binding uses a separately typed relation.

Inventory Git-visible eligible source independently of conceptual coverage. Exclude generated/vendor/ignored/secret paths by explicit policy; report unsupported, failed, unbound, ambiguous and exempt cases separately. Discover unbound code without writing concepts or approved bindings. Start bound-plus-adjacent if appropriate and never label it repository-wide completeness.

Persist outgoing references and evidence by source/callsite; reverse indexes are derived. Re-resolve unchanged callers affected by changed definitions, imports, package/configuration or compilation inputs. Incremental/full rebuild equivalence, deletions, renames, tool absence and dynamic boundaries are required evidence. A compatibility adapter preserves first-release retrieval and reconciliation semantics.

## Follow-on C: derived storage and publication

Measure tracked churn, extraction/query latency and maintenance before selecting storage. Evaluate rebuildable local SQLite in shadow mode only if a bottleneck warrants it; YAML and Git remain supported during migration. Database records are projections, not a second authored authority. PostgreSQL/AGE or Spanner are optional future deployments requiring a separate operational decision.

Logical storage separates snapshots, files, logical symbols, declaration occurrences, outgoing reference occurrences, unresolved/external references, approved binding projections, aliases and jobs. Multiple distinct declarations or callsites must survive. Do not maintain independently authoritative caller/callee copies.

Prove fact/query parity, source/binding/input identity, branch isolation and incremental correctness before overlays or publication. Immutable snapshots, staged writes, generation/epoch checks, atomic pointer activation, crash recovery and rollback prevent mixed generations. Retention must preserve sealed evidence while permitting garbage collection. Changing tracked-symbol policy requires a new approved ADR, bootstrap/CI/consumer migration and offline recovery proof; F0011 does not remove generated files from Git.

## Follow-on D: federation

Begin only with an identified cross-repository task and authorized data sources. A repository registry does not establish cross-service execution. Link package references, OpenAPI client/endpoint mappings, or event producers/consumers using explicit versions, configuration and evidence. Name similarity is insufficient. Distinguish potential, configured, compiler-verified and observed links.

Separate publishers and readers, pin repository snapshots, enforce read-time access for graph/source/metadata, bound cross-repository hops and avoid leaking unauthorized repository existence. Source retention/upload is explicit opt-in. Checkout-free source needs authorized stored bodies or an authorized provider; local fallback remains honest about freshness. No enterprise or CarMax access is implied.

## Evaluation and promotion

Primary comparison: current F0010 versus F0011 on identical approved tasks/snapshots. Native agent and isolated SpannerCG comparison arms are optional, separately authorized experiments. Use independent expected answers, counterbalanced order, isolated worktrees/context, pinned settings, and separate cold/warm cache regimes. Each trial uses one dedicated session. At least three paired repetitions form a pilot; its variance sets the confirmatory sample size.

Freeze feature-first and known-source cohorts, starting information, sample allocation and quality/economics thresholds before candidate trials. Feature-first tasks start without source hints and include routing, searches, source selection and all subsequent reads through acceptance. Report each cohort separately; known-source gains cannot establish feature-first savings or conceal its regressions. Default promotion requires confirmatory evidence meeting both cohorts' thresholds. Classify follow-ups so expected source selection and mandatory document reads do not automatically trigger continuation or traversal. Correlate observable session events after retrieval with the initial receipt; unobserved shell reads and uncertain reasons remain unknown.

Report accepted-task rate, blocked outcomes, correctness, mandatory-reference recall, source/path/impact precision and recall, raw reads/tool calls, bytes, attributable cached/uncached input and output/reasoning without double counting, task latency and maintenance. A blocked reference result is safe behavior but not a completed task.

For each arm, `tokens_per_accepted_task = all_attempted_task_tokens / accepted_task_count`, including failed attempts, retries, fallback discovery and task repair. A zero accepted count is undefined, never zero cost. Separately subtract incremental setup/authoring/maintenance from observed-horizon savings without charging repair twice. Unknown attribution yields null/inconclusive; proxy bytes and closed-window estimates are labeled. Freeze stopping rules, quality thresholds and operational budgets before candidate trials. Do not infer subscription allowance or dollars from token counts.

Default changes require passing quality gates, attributable evidence and an operator decision. Inconclusive economics keeps the mode opt-in. RWR, historical co-change, risk signals, adaptive budgets and broader extraction are evaluated separately against the simplest working baseline.

## Architecture handoff

Requirements review precedes Phase B. The Architect then authors the assembly plan, versioned exploration schema, the PRD's Phase B design inputs, exact error behavior, proposed ADR changes, review matrix and test/rollout plan. The schema must express combined scope/source selection, ownership ambiguity, independent reference freshness and separate content/range trust. Phase B chooses how to prove relevant per-file inputs for range reuse; inability to prove them uses the explicit raw fallback rather than weakening trust. Do not allocate ADR numbers or call proposals accepted before that review. Existing governance and sealed evidence remain authoritative throughout.
