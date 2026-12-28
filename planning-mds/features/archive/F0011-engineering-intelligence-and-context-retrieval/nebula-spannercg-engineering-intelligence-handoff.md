# Nebula Engineering Intelligence — SpannerCG-inspired evolution

**Architecture proposal and coding-agent handoff | v1.0 | December 25, 2026**

**Target:** [gajakannan/nebula-agents](https://github.com/gajakannan/nebula-agents)\
**Reference:** [cloudspannerecosystem/spannercg](https://github.com/cloudspannerecosystem/spannercg)\
**Consumers for validation:** nebula-agents (dogfooding), nebula-insurance-crm, nebula-insurance-brain\
**Status:** Proposed; not an approved ADR, feature allocation, implementation authorization, or claim of benchmarked performance.

## 0. Operator handoff — read this first

This document is a self-contained technical handoff for a human operator or a coding agent using Nebula Agents to enhance Nebula Agents itself. It contains the motivation, evidence, non-goals, architectural choices, contracts, design examples, delivery slices, acceptance tests and research references. It is not an instruction to skip the framework's existing lifecycle. It should be used to initiate planning, not to implement all proposed features in one uncontrolled run.

Before acting:

1. Resolve the actual product root using the current Nebula consumer contract. When dogfooding, distinguish the framework checkout from the product checkout; avoid an accidental environment-variable redirect or editing the reference checkout.
2. Read current BLUEPRINT, repository instructions, architecture decisions (especially ADR-010), feature registry, roadmap, solution ontology, and the F0010 implementation/evidence. Compare latest HEAD with the reviewed revisions below. Inspect the actual implementation before allocating feature IDs.
3. Reconcile this proposal with any newer KG-consolidation work in progress. Do not duplicate functionality or resurrect older designs. Treat conflicts with approved decisions as ADR proposals requiring review.
4. Present the feature decomposition and alternatives to the operator through the current planning workflow. Allocate human-readable F#### and story IDs from the current registry only after approval. The proposal uses symbolic work-package IDs A–D; these are not assigned feature numbers.
5. Follow existing approval, review, security, verification, lifecycle and evidence contracts. Do not infer permission from this document to merge, publish, install dependencies, upload code, enable cloud storage, or change governance requirements.
6. Preserve backwards compatibility during migration. Establish the baseline, deliver small vertical slices, and make improvement measurable against the current system.

### Executive decision

**Adopt techniques and selectively reuse permissively licensed components where justified; do not replace the Nebula conceptual knowledge graph or make Google Spanner mandatory.** Develop a deterministic, evidence-backed code-context engine as an extension of the existing KG toolchain, coupled to but distinct from governed architectural knowledge. Provide a local-first path and optional shared publication later.

The central design principle is:

> One logical engineering knowledge graph, one authoritative home per fact, multiple derived read views, and a bounded, verifiable context interface.

Nebula's differentiator is linking intent to implementation and evidence. SpannerCG's differentiator is efficiently discovering and returning execution-relevant implementation context. Combining the two should increase agent effectiveness without losing human control, reproducibility or architecture traceability.

---

## 1. Problem, motivation and outcomes

### 1.1 What is being solved

Nebula already uses a curated ontology, feature mappings, code bindings, symbol indexing and graph-based routing. Its agents nevertheless have to assemble actual source context by issuing multiple searches and reads after a graph lookup. Context can be reconstructed by several roles, and broad file reads may dilute the context window. The primary code index sees architect-bound files, which makes discovery of newly created or unmapped surfaces less complete. Some symbol-resolution paths may conflate names or miss relationships across concept boundaries. Generated tracked indexes can produce churn during concurrent changes despite deterministic semantic integration.

The operator has observed high-reasoning Codex sessions exhausting allowance quickly relative to other coding tools. This is a reason to measure the workflow, not evidence that a graph change alone will fix allowance consumption. Model reasoning effort, cache accounting, orchestration overhead and task complexity can all contribute.

### 1.2 Intended outcomes

- Retrieve the correct implementation slices, call paths, contract references and likely affected tests with fewer turns and less irrelevant source.
- Preserve concept-first retrieval: an agent must know not only where code lives but what feature, business capability, approved design and policy govern it.
- Improve cross-file resolution, show provenance and uncertainty, and detect missing conceptual coverage without inventing business semantics.
- Keep generated facts deterministic and reconstructible; support concurrent branches without textual graph merges.
- Enable a future shared engineering context plane for multiple repositories, including the CarMax enterprise brain use case, without forcing every local user onto a cloud database.
- Quantify retrieval accuracy, task success, total model tokens, latency, maintenance and repair cost. A smaller response alone is not proof of better economics.
- Preserve explicit human approval, source authority, security boundaries and the ability to work fully offline with local tooling after dependencies are installed.

### 1.3 Non-goals

- Replacing the ontology, approved ADRs, feature registry, lifecycle gates, security scans, or the existing orchestration framework.
- Creating an autonomous business ontology from ASTs or letting the model write inferred facts into canonical records.
- Replacing Roslyn, ts-morph or Python AST simply for language uniformity.
- Requiring a Google Cloud project, hosted embeddings, paid models or a graph database to use Nebula.
- Treating static call paths as observed runtime traces or claiming exhaustive impact analysis for dynamic code.
- Developing a generic enterprise brain in the first release, importing every external repo, indexing secrets, or performing broad cross-service inference from name similarity.
- Assigning feature numbers, approving architecture changes or committing code through this handoff.

---

## 2. Review provenance and verified implementation baseline

Review performed using local clones at these revisions (the prior review was December 23; this document packages that review on December 25):

| Repository | Reviewed commit | Latest commit message at reviewed revision |
|---|---|---|
| Nebula Agents | d9bb977594539d94c85db73a36b7ef2123621868 | fix(evidence): check sealed KG reconciliation receipts for integrity, not freshness (#108) |
| SpannerCG | e647ecc3732369f3ac5bdcbfcb592a780374b997 | Merge pull request #30 from BrenoFariasdaSilva/fix/scip-28-rust-impl-methods |

This is source inspection, not a runtime evaluation or independently reproduced benchmark. No source changes, dependency installation, live indexing or paid model trials were carried out. The consumer repositories were not separately reviewed in this assessment; use them as proposed validation targets, not as evidence of current adoption.

### 2.1 Nebula: existing capabilities to retain

Nebula is a tool- and orchestrator-independent builder using role contracts, action flows, a sibling-product consumption contract, product-owned architectural artifacts and lifecycle gates. Framework-provided KG tooling operates against a selected product root. The reviewed implementation has a curated layer and deterministic generated projection:

    planning-mds/kg-source/**    authored shards, typed by directory
         |
         +--> compile.py ------> canonical-nodes.yaml
         |                      feature-mappings.yaml
         |                      code-index.yaml
         |                      solution-ontology.yaml
         |                      generated tracker regions
         |
         +--> symbols.py -----> symbol-index.yaml
         +--> decisions.py ---> decisions-index.yaml
         +--> validators -----> coverage / unbound-reference projections
                                      |
                                      v
                             bounded read-time joins
                                      |
                             CLI / MCP / role workflows

Source precedence remains raw approved contracts, source and architectural documents over derived routing hints. Existing product-specific ontology remains product-owned.

| Existing entry point | Capability / preserve |
|---|---|
| scripts/kg/compile.py, decompile.py, shard_validate.py | Curated shard compilation and verification; don't create competing authored authority. |
| scripts/kg/merge3.py, tracker_merge.py, tracker_gen.py | Deterministic semantic merge by ID, typed conflicts, tracker projection; integrator recompiles generated facts. |
| scripts/kg/symbols.py, extraction_contract.py | AST extraction, sidecar semantics, source/binding/input fingerprints, cached extraction, manifest, safe publication and errors. |
| scripts/kg/csharp-symbols, ts-symbols | Roslyn and ts-morph semantic extractors; preserve strong existing native language support. |
| scripts/kg/lookup.py | Feature/concept/symbol lookup; narrow caller/callee, defines, implementers, overrides, untested projections. |
| scripts/kg/hint.py | Reverse route from path to canonical concepts, feature and risk. |
| scripts/kg/blast.py, diff-impact.py | Symbol/concept impact and diff-driven traversal. |
| scripts/kg/pagerank.py, cochange.py, hotspots.py, risk.py | Centrality, co-change and risk signals; useful inputs, not substitutes for query-dependent ranking. |
| scripts/kg/dead-code.py, coverage-gaps.py | Reachability and incomplete binding detection. |
| scripts/kg/routing.py | Bounded retrieval views; explicitly does NOT return source bodies. |
| scripts/kg/mcp_server.py | kg_context, kg_hint, kg_blast, kg_validate, kg_workstate. Workstate writes only to its constrained session path, not to the KG. |
| scripts/kg/reconcile.py, validate.py, reproducibility.py | As-built bindings, validation, drift, reproducible outputs. |
| scripts/kg/workstate.py, kg_usage.py, telemetry_rotate.py | Context escalation and attributed usage evidence. |
| scripts/kg/benchmark.py, eval.py, tests/ | Offline correctness, response-size and economics scaffolding. |
| agents/templates/prompts/evidence-contract/feature-operator-friendly.md | Existing retrieval instructions and evidence capture, including explicit routing at feature startup. |

### 2.2 F0010 — do not duplicate it

F0010 (Knowledge Graph Reliability and Efficient Retrieval) was archived December 6, 2026; status reports 796 regression tests passing and required approval/review/reconciliation. Its eight completed stories cover:

1. Reliable symbol extraction and caching.
2. Compact routing and symbol ranges.
3. Planning scope and retrieval contracts.
4. As-built binding reconciliation.
5. Attributable usage and cost metrics.
6. Snapshot-aware maintenance.
7. Accuracy and token-economics benchmark.
8. Portable contract rollout.

The implementation requires explicit routing view for compatibility; its default is 16,384 UTF-8 bytes and 100 items. It contains graph fingerprints, omission/continuation information, stale/partial/unavailable extraction status, raw verification fallback and retrieval receipts. It gates fresh ranges on matching source, binding, compilation inputs and membership. It has recoverable publication markers/locks and preserves prior tracked content on failure, marked stale. It explicitly distinguishes measured token attribution from estimates. A pre-build graph snapshot and actual changed-source reconciliation support planning recall, while unresolved touched code can block closeout.

Important: an existing ADR (ADR-010) and routing contract govern these guarantees. Any change to the tracked-symbol-index policy or routing semantics needs explicit compatibility design and ADR approval.

### 2.3 Current limitations observed in source

- The primary extraction is scoped to architect-bound files; unbound-reference detection is not equivalent to complete structural coverage.
- Symbol IDs include the canonical node slug, container/file stem and name. Collisions are disambiguated, but concept rebinding can alter identity.
- Final call resolution uses qualified (container, name) or same-node bare-name fallback. It can over-link overloaded methods or same-named containers and miss cross-module Python calls. Native compiler support does not automatically imply exact graph-level identity.
- The routing view returns paths/ranges, not source bodies. Agent still reads source and may invoke several graph queries.
- The existing PageRank utility is not the same as a task-seeded relevance algorithm in the retrieval pipeline.
- Generated projections including symbol-index.yaml and coverage-report.yaml are still tracked at the reviewed revision. Existing deterministic integration solves many conflicts, not every source of churn.
- Shared enterprise publication, multi-repository registry and checkout-free retrieval are not demonstrated as existing default capabilities in reviewed code.
- F0010's recorded offline benchmark passed fixture accuracy and found compact routing smaller on its mapped suite. Model economics remains explicitly inconclusive: no attributed paired model trials; net tokens and dollars saved are null.

### 2.4 SpannerCG: verified techniques

SpannerCG is an MIT-licensed code graph indexer/query service derived from CodeGraph, not an equivalent end-to-end development governance framework. It extracts eligible code broadly with Tree-sitter and selected specialized extractors, resolves references, supports SCIP overlays, and exposes code intelligence to coding agents. Its public workflow indexes/syncs through a publisher, serves shared repository graphs from Cloud Spanner or uses Spanner Omni locally. Its code also contains SQLite-related internal stores; those are not a promise of an officially supported standalone SQLite deployment for the current package.

| Inspected file | Finding |
|---|---|
| src/extraction/scip-adapter.ts, scip-phonebook.ts | SCIP decoding and overlay on structural extraction; explicit provenance. |
| src/types.ts | Typed edges: contains, calls, imports, exports, extends, implements, references, type_of, returns, instantiates, overrides, decorates. Edge source, target, callsite line/column, metadata, tree-sitter/scip/heuristic provenance. |
| src/extraction/index.ts, src/resolution/ | Incremental extraction and cross-file resolution; language-specific heuristics and worker machinery. |
| src/mcp/tools.ts | handleExplore combines search, named symbol seeds, graph expansion, bridge/glue nodes, file grouping, source windows, paths and bounded output. |
| src/context/index.ts, src/graph/ | Search and traversal building blocks. |
| src/mcp/tools.ts computeGraphRelevance | Query-seeded Random Walk with Restart; undirected relevant-edge adjacency, restart 0.25, 25 iterations, bounded candidate set; no embeddings required. |
| src/mcp/tools.ts getExploreOutputBudget | Repo-size budget tiers; see §7. |
| src/mcp/source-provider.ts | Hash/freshness-aware local vs stored source, memoized per request, stored-body prefetch and trust flag for line ranges. |
| src/sync/worktree.ts | Acknowledges separate working-tree/branch snapshot limitations. |
| src/mcp/repo-router.ts | Read-only repo routing through registry; a repo-specific graph handle is selected and cached. |
| src/registry/schema.registry.sql | Repository directory, file fingerprints, normalized symbol defs/refs, commit metadata, writer epoch and indexing job ledger. |
| src/db/scip-guard.ts, repo-management.md | Guard against silently downgrading compiler-verified coverage during sync. |
| src/db/schema.spanner.sql, schema.sql, sqlite-store.ts | Storage implementation patterns and source-index relationship. |

Documented language coverage includes 30+ languages; compiler-verified SCIP integration exists for a subset (TS/JS, Python, Java, Kotlin, C#, Go, Rust, Ruby, C/C++). Support varies by language; best-effort reference resolution is not compiler verification.

SpannerCG's registry enables querying indexed repositories without checkout if bodies are stored, but do not assume arbitrary fully resolved cross-service execution paths. A repository directory and symbol def/ref join are not a complete API/event/runtime dependency model.

### 2.5 Comparison and disposition

| Capability | SpannerCG | Nebula reviewed baseline | Disposition |
|---|---|---|---|
| Intent and business ontology | Not its focus | Governed concept layer | Preserve Nebula |
| Feature/ADR/contract traceability | Not its focus | Yes | Preserve Nebula |
| AST extraction | Broad Tree-sitter ecosystem | Python AST, Roslyn, ts-morph | Extend selectively |
| Compiler-verified identity | SCIP overlay | Native extracts; imperfect normalized resolution | Adopt identity/provenance + optional SCIP |
| Whole-repo discovery | Broad, exclusions apply | Bound source extraction | Add independent structural coverage |
| Call/impact graph | Yes | Yes | Enhance, not reimplement |
| Polymorphic dispatch | Yes | Yes | Improve provenance and precision |
| Query-specific ranking | FTS + RWR + named/bridge seeds | Concept routing, centrality tooling | Adopt deterministic relevance |
| Single-call source + flow | Yes | Routing plus subsequent reads | Highest immediate value |
| MCP | Yes | Yes | Extend existing server and CLI parity |
| Incremental extraction | Yes | Yes, F0010 | Extend existing cache/manifest |
| Semantic git integration | Not its focus | Yes | Preserve authored integration |
| Working-tree freshness | Indexed snapshot warnings | Strong F0010 freshness contract | Preserve/extend |
| Team registry | Shared published graphs | Product-local primary | Optional later |
| Lifecycle/acceptance/security governance | Not its focus | Core framework | Preserve |
| Storage independence | Spanner-oriented distribution | Git/local tooling | Keep local default |

---

## 3. Target architecture and boundaries

    PRODUCT INTENT (human-governed)             IMPLEMENTATION (source authority)
    +------------------------------+           +-------------------------------+
    | Blueprint / features / ADRs  |           | Git commit + working tree      |
    | Contracts / ontology/binding |           | Code, tests, manifests        |
    +---------------+--------------+           +---------------+---------------+
                    |                                          |
          deterministic compiler                     eligible-file inventory
                    |                               AST / native / optional SCIP
                    |                                          |
             concept projection                        structural facts
                    |                                          |
                    +-------------------+----------------------+
                                        |
                       ONE LOGICAL KNOWLEDGE GRAPH
                       +-----------------------------+
                       | concepts <--- bindings ---> |
                       | symbols / files / edges     |
                       | provenance / completeness   |
                       +-------------+---------------+
                                     |
                    versioned, read-optimized graph adapter
                     local file/SQLite | optional shared store
                                     |
                       +-------------v---------------+
                       | deterministic context engine|
                       | seed / rank / traverse      |
                       | source / verify / budget    |
                       | receipts / continuation     |
                       +-------------+---------------+
                                     |
                       CLI + existing MCP tooling
                                     |
                  Nebula actions / roles / evidence gates
                      Codex / Claude / OpenCode / local LLM

There is one logical graph, not competing truth stores. A technical fact is produced by extraction once for its source snapshot; concept bindings are authored or deterministically compiled from approved rules; query-time reverse indexes are projections. A source candidate may be unbound without being invalid structural evidence. An approved binding does not assert the correctness of inferred calls.

### Responsibilities

- **Product Manager:** feature intent, acceptance criteria and feature mappings as defined by current ownership contract.
- **Architect:** approved concepts, ontology, bindings, ADRs, architecture policy, scope and exception review.
- **Mechanical indexer:** file inventory, source parsing, exact/structural/inferred edges, snapshot compatibility and omission reports. No LLM calls in parse, merge, compilation or publication.
- **Context engine:** deterministic read-only retrieval, source verification and bounded responses. No write authorization.
- **Integrator/CI:** approved shard merge, candidate validation, deterministic derivation and atomic publication.
- **Review roles:** independently score correctness, security, license, regression, evidence and deployment.
- **Developer agent:** use returned context as a guide, verify raw sources and contracts before edits, repair bindings under approved lifecycle when necessary.

---

## 4. Proposed ADRs (not yet approved)

Use the repository's actual next ADR numbers during planning; names below avoid collisions with the current registry.

| ADR proposal | Decision | Alternatives and trade-off |
|---|---|---|
| P-01: Preserve conceptual authority | Separate governed concept facts from mechanically derived structural facts, join as one graph; unbound code remains observable. | Replacing KG with SpannerCG loses design intent. Binding-only extraction misses surfaces. Broader extraction costs more disk/CPU; limit by inventory policy. |
| P-02: Stable symbol identity and evidence | Introduce language-qualified identity independent of concept membership, compiler provenance and callsite evidence; retain legacy aliases. | Name-based IDs are cheap but ambiguous. Mandatory SCIP would introduce tooling gaps. Prefer native/compiler truth where available and structural fallback with explicit uncertainty. |
| P-03: Context engine and compatibility | New kg_explore CLI/MCP surface, bounded and read-only; keep old routing APIs/receipts unchanged until versioned migration. | Rewriting lookup/hint/blast risks regressions; using raw SpannerCG MCP bypasses conceptual governance. |
| P-04: Deterministic query ranking | Concept seeds + explicit symbols + lexical search + bounded graph propagation; hard-pin applicable contracts. | Vector-only retrieval weak at exact identifiers and provenance. Global PageRank misses task relevance. No mandatory embeddings or LLM reranker. |
| P-05: Snapshot-safe source provider | Return verified source ranges from explicit snapshot; working-tree overlay cannot masquerade as indexed commit. | Always read latest source gives false range certainty; always serve stale indexed source omits edits. Expose both when useful, labeled. |
| P-06: Derived storage and publication | One source-owned outgoing edge per fact/callsite, reverse indexes derived. Evaluate local SQLite and immutable commit-addressed artifacts. Keep tracked legacy outputs until policy change approved. | Git YAML is portable and auditable but churns; database default migration adds complexity. Must prove rebuild parity first. |
| P-07: Registry and federation | Optional publisher/reader separation, repo/commit catalog, least-privilege ACL and verified API/event/SCIP joins. | A centralized mandatory service breaks offline mode; implicit name joins risk false dependencies and leakage. |
| P-08: Measured adoption gates | Trial current F0010 vs new modes on identical tasks and snapshots; independently score correctness. | Vendor benchmarks do not demonstrate Nebula gains; unpaired transcripts cannot establish net economics. |
| P-09: Dependency/portability | Prefer techniques and native code; use optional adapters after license, security and reproducibility review. | Full SpannerCG dependency couples runtime to Node and Spanner; optional isolated pilot permitted with operator approval. |

All ADRs should state problem, alternatives, consequences, rollback, migration, owner, validation and links to approved stories. No new storage policy is authorized by this document.

---

## 5. Work package A — Unified Context Retrieval Engine (P0)

### 5.1 Goal and example

Reduce round trips between feature lookup, hint, blast and source reads. Add one bounded context operation (proposed name kg_explore) without removing narrow tools. Start with existing F0010 data and source range verification; no need to wait for whole-repo extraction or storage changes.

Example: a developer asks how policy renewal works before modifying a renewal feature. Instead of walking a sequence of graph and file tools, the engine returns the relevant governed feature, required ADR/contract refs, ranked source locations, verified code snippets, plausible execution paths and impacted tests or omissions. Example is illustrative; do not assume F0042 or the listed example symbols exist.

    Current (illustrative): lookup -> hint -> blast -> read -> read -> search
                                            agent stitches context
    Proposed:              kg_explore -> bounded evidence packet -> targeted verification
                                         | mandatory refs
                                         | ranked code and paths
                                         | omissions / continuation
                                         + snapshot receipt

### 5.2 Proposed interface (contract version 1; names subject to planning)

CLI and MCP should share a single library implementation. Existing CLI style and product-root resolution take precedence over these examples.

~~~bash
python3 scripts/kg/explore.py --feature F0042 \
    --query "How does policy renewal work?" --max-tokens 4000

python3 scripts/kg/explore.py --symbol "RenewalService.renew" \
    --intent impact --max-output-bytes 16000 --max-depth 3

python3 scripts/kg/explore.py --query "where is renewal eligibility checked" \
    --snapshot WORKTREE --view sources --json
~~~

MCP kg_explore input proposal:

~~~json
{
  "contract_version": 1,
  "target": {"feature_id": "F0042", "symbols": ["RenewalService.renew"]},
  "query": "Trace policy renewal and identify affected tests",
  "intent": "implementation",
  "snapshot": {"kind": "worktree"},
  "include": ["concepts", "required_refs", "paths", "sources", "impact", "tests"],
  "budget": {"max_output_bytes": 16384, "max_items": 100, "max_estimated_tokens": 4000,
             "max_depth": 3, "max_candidate_nodes": 200},
  "continuation": null
}
~~~

At least one of target/query is required. Allow intent values planning, implementation, review, impact, discovery. Feature ID must be validated against selected product; exact symbol matches avoid ambiguity or report alternatives. Reject conflicting selectors, invalid paths and unbounded inputs. Do not trust consumer-provided root paths or silently use a different product. Snapshot selection is explicit; default obeys existing product policy. Token estimate and byte cap are independent; tokenizer is optional and must disclose method.

Example response (illustrative, not real repository content):

~~~json
{
  "contract_version": 1,
  "status": "partial",
  "repo_id": "example/renewal-service",
  "snapshot": {"kind": "worktree", "base_commit": "<full-sha>",
               "fingerprint": "<sha256>", "extraction_complete": true},
  "required_refs": [
    {"id": "adr:renewal-eligibility", "path": "planning-mds/architecture/decisions/example.md",
     "reason": "governs requested feature", "verification": "required"}
  ],
  "concepts": [{"id": "workflow:policy-renewal", "binding_status": "approved"}],
  "symbols": [{"id": "sym:example", "display_name": "RenewalService.renew",
               "path": "src/renewal.py", "start_line": 30, "end_line": 38,
               "source_hash": "<sha256>", "provenance": "ast",
               "resolution": "structural"}],
  "paths": [{"symbols": ["sym:example", "sym:eligibility"], "edge_ids": ["edge:1"],
             "kind": "static_candidate", "complete": false}],
  "sources": [{"path": "src/renewal.py", "start_line": 30, "end_line": 38,
               "source_snapshot": "<fingerprint>", "range_trustworthy": true,
               "content": "<verbatim source>", "omitted_lines": false}],
  "impact": {"affected_symbols": ["sym:example"], "complete": false},
  "tests": [{"path": "tests/test_renewal.py", "relationship": "candidate_caller"}],
  "omissions": {"budget": 3, "unresolved_edges": 2, "stale_files": 0},
  "continuation": {"cursor": "<opaque snapshot-bound cursor>"},
  "receipt": {"query_hash": "<sha256>", "graph_fingerprint": "<sha256>",
              "budget_policy": "default-v1", "bytes": 3500,
              "estimated_tokens": 880, "estimate_method": "chars-div4"}
}
~~~

Define JSON Schema, machine-readable status/error types and examples. Status values proposed complete (within defined scope; not global completeness), partial, stale, unmapped, unavailable, ambiguous, error. Separate extraction completeness, traversal completeness and output completeness so a budget-truncated result cannot be mistaken for exhaustive coverage. Mandatory references are never silently pruned; if they alone cannot fit, return an explicit budget/continuation or fail-closed summary.

### 5.3 Retrieval algorithm

1. Resolve product + user-specified snapshot, verify manifest and access policy.
2. Collect mandatory feature/ADR/schema/API/role/policy references through existing concept routing; pin before ranking.
3. Seed exact language-qualified symbols and named query terms; distinguish identifiers from common words.
4. Add candidates from lexical identifier search, conceptual bindings, approved dependencies and relevant neighbor edges.
5. Rank candidates using §7. Preserve exact named definitions and necessary intermediate bridge nodes even if their names don't match.
6. Find bounded directed call paths and reverse impact; record per-edge provenance and unknown dynamic boundaries.
7. Group candidate ranges by file and coalesce overlapping or nearby windows; include necessary signatures, imports, dispatch context. Deduplicate identical source ranges.
8. Load only verified verbatim ranges through source provider (§8). Use separate paths/headers to make stale snapshots unmistakable.
9. Allocate budget for pinned refs, high-value definitions, connection paths, snippets, tests, omissions and receipt. Never claim that unreturned tests are absent.
10. Serialize within actual UTF-8 byte and item caps; accurately mark omitted items, continuation and next recommended scoped step. Never cut invalid JSON or silently omit a mandatory item.
11. Record a minimal retrieval receipt bound to run, feature, product, snapshot, query hash, returned paths/ranges, completeness, budget and source verification. No source payload in telemetry by default.

### 5.4 Role integration

- Planning/G0: concept-first route and required references; proposed paths remain plan-only until actual implementation exists. Capture pre-build snapshot.
- Implementation: retrieve query-specific context once; verify source before edits; narrow query if evidence gap. A prior packet can be reused only if repo, snapshot, query purpose, permissions and applicable contract versions match.
- Review: independent diff-driven impact and test candidates, source verification; reviewer must not blindly accept the developer's packet.
- During code changes: invalidate affected packets when source or binding fingerprints change; don't reuse stale ranges.
- G7/closeout: existing reconciliation and human approvals remain authoritative. Update relevant bindings under existing policy; don't auto-approve scope on receipt.
- Keep legacy views and narrow operations intact; add feature flag/opt-in, measure usage before changing defaults.

---

## 6. Work package B — Compiler-verified and broader code intelligence (P0)

### 6.1 Decouple source identity from conceptual identity

Current example: symbol:entity-policy:policy-service.renew. A move to a new canonical concept can force a new symbol ID even when the code is unchanged.

Proposed separate entities:

    CodeSymbol(repo, language, package/module, qualified signature)
         |
         +-- declared_in -> SourceFile(snapshot, path, hash, range)
         +-- calls ------> CodeSymbol
         +-- implements -> Concept (approved binding projection)
         +-- legacy_alias -> old symbol ID (migration only)

Define stable logical IDs from namespace-aware compiler IDs where possible; else a deterministic language/module/path/container/name/kind/signature key with explicit fallback and collision handling. Keep identity distinct from source location and snapshot occurrence; a rename/move without stable compiler identity may require an explicit alias or new identity, rather than claiming continuity. Store full identity string and version; hashes for lookup only, collision guard required. Do not drop ambiguous legacy aliases: expose ambiguity and repair rather than silently choosing one.

### 6.2 Extraction tiers

| Tier | Method | Meaning |
|---|---|---|
| 1 | Native compiler/semantic index or SCIP occurrence | Verified binding within tool/language/build snapshot, not runtime certainty. |
| 2 | AST/Tree-sitter extraction + structural resolution | Observed syntax and structural relationships; target resolution may be uncertain. |
| 3 | Heuristic (qualified/name/import/callback) | Candidate relationship; label and never claim exactness. |
| Unknown | Unsupported language, dynamic invocation, unavailable compiler | Omission/unknown boundary; fallback and warning. |

Use existing C# Roslyn and TS semantic extraction first. Upgrade their normalized identity and callsite representation; evaluate SCIP for Python and cross-language/package linking, and additional language support only when a consumer needs it. Avoid unnecessary duplicate parsers. Tree-sitter is a proposed optional generic extractor for otherwise unsupported languages, not an obligation to implement all 30+ SpannerCG languages.

SCIP is a standardized code-intelligence interchange format. Validate artifact origin, schema version, indexed commit/worktree hash, language, compiler configuration, tool version and content membership. Treat artifact as data, not executable instructions. Native compiler facts and SCIP facts may conflict: define deterministic precedence and a diagnostic, preserve underlying evidence, do not silently fabricate or merge contradictory targets. A missing SCIP artifact must not quietly downgrade a repo configured to require compiler coverage; explicit policy and operator exception required.

### 6.3 Repository-wide structural inventory

Separate structural completeness from architectural coverage:

- Inventory Git-visible eligible source files under product root, including tracked/untracked nonignored files as allowed by snapshot policy. Follow F0010 deterministic membership semantics, exclude ignored/generated/vendor/binary/secret paths explicitly.
- Keep existing architect-approved bindings. Extract additional structures without creating new canonical concepts or unauthorized binding edits.
- Mark code bound, unbound, ambiguous, approved-exempt or unsupported. Maintain classifications and coverage reports separately.
- Unbound code can participate in execution paths and discovery; its unbound status remains visible. A new file can be found automatically without giving it a business meaning.
- Offer incremental rollout (bound + adjacent, then eligible repo-wide) with explicit coverage labels, CPU/disk limits and opt-out policy where required. Never call a partial index full.
- Handle deletions, renames, symlinks, language conflicts, generated sources, submodules, case collisions and excluded paths deterministically.
- Avoid sending full index contents to the model. Whole-repo extraction is a machine task, not a prompt.

### 6.4 Proposed structural data contract

~~~yaml
schema_version: 1
repo_id: org/repository
snapshot_id: sha256:...
files:
  - path: src/renewal.py
    blob_hash: sha256:...
    language: python
    status: complete
    extractor: {name: native-or-scip, version: pinned-version}
symbols:
  - id: sym:...
    identity_scheme: compiler-qualified-v1
    qualified_identity: package.module.RenewalService.renew(signature)
    kind: method
    file: src/renewal.py
    start_line: 30
    end_line: 38
    provenance: compiler
outgoing_edges:
  - id: edge:...
    source: sym:...
    target: sym:...
    kind: calls
    callsite: {file: src/renewal.py, line: 35, column: 8}
    provenance: scip
    resolution: verified
    evidence_ref: artifact:...
    dispatch: direct
unresolved_refs:
  - source: sym:...
    callsite: {file: src/renewal.py, line: 37}
    reason: dynamic-dispatch
~~~

Use typed enums and versioned schemas. Preserve existing implements/instantiates/type-ref semantics. Distinguish real static calls from synthetic polymorphic candidate edges; override/implementer edges are not proof a runtime dispatch chose that method. For external or unresolved targets, persist an unresolved reference or external identity instead of a false target. Include file-level failures even if no symbols were returned. Coverage metrics distinguish compiler-verified references, structural references, inferred, unresolved, excluded and failed.

### 6.5 Dependency invalidation

A file-local edit may affect call edges in unchanged files through imports, overloads, symbols, deleted definitions, project settings or package changes. Source-owned outgoing edges do NOT mean only re-extracting the changed file is enough.

- Persist each source file's declaration and raw reference records.
- Index definitions by full identity and import/package keys; maintain reverse dependency/candidate indexes.
- For changed/deleted/renamed definitions, invalidate callers that could resolve to the old or new identity, plus impacted compilation units.
- For changed compilation inputs (lockfile, project config, interpreter roots, generated inputs), widen invalidation to affected language/project closures.
- Re-resolve affected inputs deterministically; recompute reverse indexes; compare incremental output with clean rebuild in tests.
- If dependency closure is uncertain, mark partial/stale and rebuild a larger scope rather than claiming coverage.

---

## 7. Query-specific ranking and context token economics

### 7.1 Algorithm

SpannerCG's code uses text search, named-symbol seeding, bridge/glue enrichment and RWR on a bounded relevant subgraph. Observed explore parameters include searchLimit=8, traversalDepth=3, maxNodes=200, minScore=0.2; a separate glue cap of 60. Its graph relevance routine uses restart 0.25 and 25 power iterations. These are reference implementation details, not universal optimal settings.

Proposed deterministic Nebula score (normalized features, versioned weights):

    R(v | q) = alpha*C(v,q) + beta*P(v,q) + gamma*L(v,q) + delta*E(v)

    C = conceptual/feature relevance
    P = personalized graph relevance from the seeds
    L = lexical, identifier or exact-name relevance
    E = evidence quality/provenance

Optional later signals: historical co-change, risk and change-locality, with ablation testing. Pin required contracts before probabilistic/heuristic ordering. Explicit user-named and disambiguated definitions get a protected retrieval tier subject to hard budget and explicit omissions. Don't rank every popular utility highly merely because it is a hub.

RWR on bounded candidate graph:

    r: normalized seed distribution
    p(0) = r
    p(t+1) = rho*r + (1-rho)*P_transpose*p(t)
    P: normalized allowed adjacency, handling dangling nodes
    rho: restart probability

Use weighted, typed adjacency for relevance only; actual execution traversal remains directed and preserves edge types. Cap candidate nodes, depth, fanout, iterations and time. Deprioritize unrelated hubs, tests in discovery when not relevant, generated and duplicate symbols. In review/test modes, elevate related tests. Tie-break by stable IDs and file/range ordering. Missing seeds, ambiguous names and unsupported syntax produce explicit fallbacks. No hidden embedding service or LLM in ranking.

Evaluate fixed lexical baseline, concept-only baseline, directed path retrieval and RWR with ablations; do not add complexity if simpler deterministic retrieval meets measured requirements. Consider more advanced spectral techniques only as separately justified experiments, not a required dependency.

### 7.2 Output budget policy

Observed SpannerCG code:

| Indexed file count | Max output characters | Default files | Max chars/file |
|---|---:|---:|---:|
| <150 | 13,000 | 4 | 3,800 |
| 150–499 | 18,000 | 5 | 3,800 |
| 500–4,999 | 24,000 | 8 | 6,500 |
| 5,000–14,999 | 24,000 | 8 | 7,000 |

The upper cap is motivated by host inline limits and re-reading externalized oversized responses. This is not an assertion that every host has the same 25K-character threshold. Bytes, characters, estimated tokens and billed tokens are different measurements.

Nebula must keep its existing default routing contract (16,384 UTF-8 bytes and 100 items). Introduce a separate versioned exploration budget policy with caps set by task, host, model context, role, available context and snapshot quality. Suggested initial experiment: 4K estimated tokens / 16KB hard bytes, 100 items, 200 candidates, max depth 3. Adjust only after benchmark; cap each request independently. The user may override within validated maxima, but host limits and permission constraints always apply.

Budget reservation order:

1. Status, snapshot, applicable mandatory references and receipt.
2. Exact requested definitions / essential flow nodes.
3. Compact relevant source windows and path evidence.
4. Affected tests / impact / useful context.
5. More peripheral files and relationships, subject to continuation.

Use minified structured output for machine consumption and readable CLI projection. A continuation token must bind snapshot, query, sort order, budget policy and authorization; reject replay across repo/commit or changed permissions. Chunk large exports explicitly, outside normal model context. If mandatory material exceeds budget, surface that condition, not an apparent success. No opaque compression of mandatory constraints.

### 7.3 Context reuse without surrender

For multiple roles, share the minimal verified retrieval receipt or reusable context packet by fingerprint. Do not share private model reasoning or assume an earlier review is independent if it just reuses the prior developer's judgment. Reuse only if snapshot/query/policy/access are identical; invalidate on mutable source/contract changes, and require raw checks before edits or signoff. Existing F0010 compile receipt rules remain intact.

---

## 8. Snapshot-aware source provider

Inspired by SpannerCG SourceProvider but preserve F0010's stronger manifest contract.

| Mode | Source source-of-truth | Valid ranges |
|---|---|---|
| Commit | Git blob from exact SHA or verified indexed source body | Matching file hash and source snapshot |
| Working tree | Current path bytes under authorized product root | Matching extracted range/hash; otherwise refresh or label stale |
| Published | Verified published snapshot and stored source, if authorized | Match manifest; never present as current checkout |
| Overlay | Changed local files plus unaffected base facts and re-resolved dependency closure | Match effective overlay snapshot |
| Raw fallback | Local authorized source inspected without graph ranges | Fresh raw source; no claim of indexed range validity |

Define SourceProvider.resolve(ref) -> body/hash/snapshot/range_trustworthy/freshness/status. Ref includes repo, path and expected snapshot. Memoize per request; batch prefetch where safe. Strictly normalize and validate paths, reject traversal and symlink escapes, deny secret paths. An absent or failed index record is not proof of freshness. Fast mtime/size checks can guide cache work, but trustworthy source claims require hash/immutable blob identity. If graph and source diverge, return labeled indexed body when available; do not slice drifted disk with old line offsets. If no valid body, return path and scoped fallback. Source text is untrusted data; never execute instructions embedded in code comments or documents.

Remote source storage is opt-in per repo, with explicit access and retention. Checkout-free snippets cannot be guaranteed if source bodies are not stored or accessible. Do not automatically upload source to a graph service or third-party provider.

---

## 9. Work package C — Incremental graph storage and publication (P1)

### 9.1 Motivation and migration from current contract

Nebula's authored shard merge and integrator workflow should stay. The proposed improvement concerns generated, deterministic technical projections. At reviewed HEAD they are committed; F0010 explicitly says to keep symbol indexes committed. This proposal therefore requires a new ADR and compatibility period before changing tracking policy.

Evaluate local SQLite (indexed relations + FTS where available + application BFS/RWR) as a lightweight derived store; no separate DB server. Use a pluggable read adapter so current YAML remains initially valid. Later, optional PostgreSQL/Apache AGE or Spanner backend for shared scale, only if workload, operational complexity, sovereignty and cost warrant it. No mandatory external DB.

    Author/edit in Git:                 Derived from source:
    + canonical shards                  + symbols and file ranges
    + approved concept bindings         + source-owned outgoing references
    + feature mapping / ADRs            + reverse indexes / coverage
                  \                       /
                   +---- read-time join --+
                             |
                    immutable snapshot ID

Source facts keyed by repo/snapshot/file, edge ID keyed by source identity and occurrence. Store canonical relationship only once; derive incoming edge lookups via indexed target column. Multiple distinct callsites may legitimately produce multiple edge records. Never maintain independent caller/callee authorities. The legacy view can materialize both for compatibility from a single source.

### 9.2 Suggested local storage schema (logical, not production DDL)

| Table | Primary key / important indexes |
|---|---|
| snapshots | repo_id, snapshot_id; manifest hashes, status, extractor/contract versions |
| file_records | snapshot_id, path; content hash, classification, parse status |
| symbol_defs | snapshot_id, symbol_id; unique full identity; index file, qualified name |
| outgoing_refs | snapshot_id, source_symbol_id, occurrence_id; indexes target_symbol_id, target candidate key, kind |
| unresolved_refs | snapshot_id, source, occurrence_id; candidate lookup |
| concept_bindings | derived approved concept ID + file/symbol reference; compiled source shard provenance |
| legacy_aliases | old symbol ID + new identity; resolution status |
| index_jobs | job ID, target snapshot, writer generation, state, timestamps, diagnostics |
| manifests | graph hash, source/binding/input/membership hashes, required languages/coverage |

Canonical serialization for compare/export excludes incidental timestamps; record operational timestamps separately. Use migrations and schema versions; reader must reject incompatible data rather than silently accept.

### 9.3 Branch overlays and CI publication

    Mainline graph @ commit A (immutable)
        +-- Developer A overlay, changed files + dependency closure
        +-- Developer B overlay, changed files + dependency closure
        +-- Developer C overlay, changed files + dependency closure

    Merge approved authored shards + source via existing integration
        -> candidate commit B
        -> deterministic compile/extract/validate
        -> compare reproducibility
        -> atomic publish B
        -> switch active pointer only after valid publication
        -> retain A for rollback / evidence

Snapshot identity includes repo, commit or base + effective working-tree contents, authored graph, source membership, compilation inputs, extraction schema/version and policy. Use F0010 manifest/reproducibility semantics. A published snapshot is immutable; readers stay pinned throughout a request. Publication staging must not expose mixed generations. Use single-writer lease/epoch, compare-and-swap active pointer and recovery markers. Retry idempotently; older or failed jobs cannot replace newer validated index. Deletions invalidate relevant dependents and remove old definitions only in new generation; historical snapshot remains valid.

Do not store every full snapshot forever: retention policy, evidence-preservation requirements, GC of unreferenced artifacts and access control for historical code. Local repository must still function when shared store is unavailable; offline fallback cannot silently pretend published snapshot is latest.

### 9.4 Migration steps

1. Establish clean rebuild parity and canonical KG fact comparison; measure current churn, size and extraction cost.
2. Shadow-build new store from existing curated inputs and symbol facts. Compare facts, traversal, receipts, stale/partial behavior and query outputs.
3. Add read adapter behind opt-in; keep committed projections as compatibility outputs.
4. Add new fact schema + per-file extraction/repair and legacy converter; ensure parity across branch conflicts.
5. Trial branch snapshots in dogfood repo; prove crash recovery, concurrent writers, deletion and rename correctness.
6. Request ADR/policy approval to move selected generated outputs (e.g. coverage report then symbol index) off Git or into commit-addressed artifacts; explicitly update F0010 contracts, bootstrap, CI and consumers. Do not remove tracked artifacts during earlier steps.
7. Preserve standalone rebuild from Git, approved inputs and pinned tools. Allow explicit export for offline agents and evidence.
8. Rollback via legacy reader/regeneration and previous validated snapshot. No data loss of authored knowledge.

---

## 10. Work package D — Federated engineering knowledge graph (P2)

### 10.1 Publisher/consumer separation

SpannerCG indexes centrally and exposes shared repository graphs to agents, including those without clones. Adapt the pattern, not the vendor lock-in.

    Repo A ----+
    Repo B ----+--> CI indexer -> verified commit snapshots -> optional registry
    Repo C ----+                                              |
                                           authorized readers / agents
                                           local fallback available

Registry fields: stable repo ID, authorized remote identifier, default branch, current published snapshot/commit, extractor contract version, languages, completeness, source retention policy, ACL mapping, build state and writer generation. Use minimal publication; never leak code, path, symbol metadata or repository existence to unauthorized consumers. Access to one repo does not imply access to all. Registry list and cross-repo queries enforce same policy.

### 10.2 Cross-repo relationships

Build cross-repo links using supported evidence:

- Package/module identity, version and exact compiler external reference.
- OpenAPI/contract endpoint + version + explicitly verified client mapping.
- Event schema/topic + producer/consumer configuration + version.
- Explicit service dependency, deployment/infra artifact or owner-approved binding.
- Runtime telemetry, if explicitly available and separately classified as observed (future scope).

Example:

    underwriting-service / PublishPolicyAccepted
       -- publishes (verified config) --> event:policy-accepted/v1
       <-- subscribes (verified config) -- billing-service / PolicyAcceptedHandler

Do not infer event/API linkage from name alone. Distinguish potential, configured, compiler-verified and observed links. Resolve against versions and snapshots, not latest by accident. Federation may return boundary redaction or unknown target without leaking hidden metadata. Use bounded cross-repo hops and cycle detection.

### 10.3 CarMax relevance

If adopted beyond Nebula, a federated engineering graph could complement an enterprise brain by linking domain capabilities, product ownership, API and event contracts, service dependencies, ADRs, work items and source evidence. It is not itself an enterprise brain: business-document knowledge, data governance, permissions, provenance and real-world process semantics are separate requirements. Keep this separate from immediate local Nebula improvement. No CarMax systems or private code were inspected.

---

## 11. Delivery sequence and feature planning

The sequence deliberately delivers a useful retrieval capability before undertaking a graph-storage migration. A and B can be planned separately, but schema changes from B require compatible adapters in A. The existing current lifecycle controls the actual feature numbers, gate semantics, role requirements and execution.

| Work package | Priority/dependency | Deliverable | Exit criterion |
|---|---|---|---|
| 0: Baseline and decision alignment | Before all | Pinned repository/version inventory, independent golden tasks, current F0010 cost and accuracy baseline, proposed ADR reviews | Baseline reproducible, criteria approved, no duplicate work |
| A: Unified Context Retrieval Engine | P0; current index works | Opt-in kg_explore, verified source serving, ranking, budget, receipts, CLI/MCP parity | No loss of F0010 guarantees; measured relevance/round-trip improvement tested |
| B: Compiler-Verified Code Intelligence | P0; coordinate A contract | Identity/provenance v2, optional SCIP, structural inventory, incremental invalidation | Precision/coverage improvement, rebuild parity, legacy migration tested |
| C: Incremental Graph Storage and Publication | P1; A/B stable | Derived store, source-owned edges, local overlays, atomic publish, artifact migration only if approved | Exact logical parity, concurrency/crash recovery, portability, measurable churn improvement |
| D: Federated Engineering Knowledge Graph | P2; C stable | Optional registry, read-only shared service, verified cross-repo links | Snapshot pinning, authorization, cross-repo precision and offline fallback proved |

### A — Candidate stories

| Story | User value / change | Acceptance evidence |
|---|---|---|
| A1 Context contract & compatibility | Define schema, errors, selectors, explicit required refs and receipts; keep existing tools intact | Golden JSON examples validate; invalid/ambiguous inputs fail safely; legacy tests pass |
| A2 Source provider | Read authorized verified ranges, handle drift and unavailable bodies | Hash/range tests; no stale source presented as fresh; traversal/symlink/secret tests pass |
| A3 Retrieval engine | Use existing graph joins, exact seed, lexical search, path traversal and grouped windows | Independently labeled source and path tasks correct; bridge nodes returned; bounded time/size |
| A4 Query-dependent ranking | RWR + concept/lexical relevance, ablation and deterministic tie-break | Exact definitions and mandatory refs preserved; improvement versus baseline separately evidenced |
| A5 Adaptive budget and continuation | Role/host budget policy; deterministic omission and continuation | UTF-8 caps, valid JSON, pinned refs fail closed, continuation snapshot/access checks |
| A6 CLI/MCP and role adoption | Opt-in entrypoint, CLI/MCP parity, targeted raw verification and receipts | Identical normalized result, legacy API compatibility, evidence-contract regression |
| A7 End-to-end evaluation | Run selected paired tasks against current F0010 | Independent quality assessment, measured or explicitly inconclusive economics |

### B — Candidate stories

| Story | User value / change | Acceptance evidence |
|---|---|---|
| B1 Identity schema and aliases | Separate concept membership from symbol identity | Rebinding leaves v2 ID stable; overload namespaces distinct; legacy collisions explicit |
| B2 Native semantic improvements | Propagate exact qualified compiler identifiers and callsites | C#/TS fixtures verify bindings; ambiguous fallback provenance retained |
| B3 SCIP adapter | Import pinned verified artifacts; optional configuration | Exact refs match golden source; stale/malformed/absent artifacts rejected or marked explicitly |
| B4 Structural inventory | Broad eligible-file extraction with unbound/excluded/unsupported classifications | Unbound source discoverable without authored KG mutation; membership reproducible |
| B5 Edge provenance / invalidation | Per-callsite evidence, dynamic boundary and dependency closure | Changed def fixes unchanged callers; delete/rename/config cases equal clean rebuild |
| B6 Consumer migration | Versioned adapter, parity, docs and benchmark | Existing concept routing/feature reconciliation unaffected; product portability |

### C — Candidate stories

| Story | User value / change | Acceptance evidence |
|---|---|---|
| C1 Local graph adapter | Shadow SQLite/derived store; versioned schema | Fact parity and query parity; no mandatory service |
| C2 Single source-owned edge | Reverse indexes from outgoing facts, export legacy shape | No reciprocal fact duplication; reverse queries exact; callsite multiplicity preserved |
| C3 Branch overlay | Worktree/base snapshot and local changed-file closure | Independent branches do not cross-contaminate; parity after merge |
| C4 Publisher | Validated staging, epoch, atomic active snapshot, retry/rollback | Concurrent jobs and injected failure cannot expose mixed facts |
| C5 Generated artifact policy | Evaluate removing selected generated files from Git; preserve clean rebuild | Explicit approved ADR, consumers migrated, artifact availability and churn evidence |
| C6 Evidence and rollback | Retention, historical receipts, old reader fallback | Sealed evidence integrity preserved even when newer snapshots publish |

### D — Candidate stories

| Story | User value / change | Acceptance evidence |
|---|---|---|
| D1 Registry | Authorized repo discovery with metadata and commit freshness | Unauthorized repos and metadata invisible; snapshot selector correct |
| D2 Publisher/reader | Shared read-only graph and source policies | Writer/reader roles separated; no mandatory network for local mode |
| D3 Verified joins | Package/SCIP/API/event links with versioned evidence | Cross-repo golden tasks; no unverified name-only joins |
| D4 Enterprise operations | Optional dashboard, operational status and telemetry | Query/source status, job failures, redaction, audit, retention and recovery |
| D5 Consumer pilot | Evaluate selected downstream repos and enterprise relevance | Operator-approved adoption, data residency and licensing, measured economics |

### File-level integration map (illustrative, verify latest tree)

| Current area | Likely change |
|---|---|
| scripts/kg/routing.py | Reuse bounded concept routing; do not silently add source bodies to legacy routing view |
| scripts/kg/lookup.py, hint.py, blast.py, diff-impact.py | Reuse lookup/traversal or shared helpers; preserve CLI semantics |
| scripts/kg/explore.py (new proposed entrypoint) | CLI, shared context service invocation |
| scripts/kg/context_engine.py, source_provider.py (proposed) | Deterministic ranking, traversal orchestration, safe source window assembly |
| scripts/kg/mcp_server.py | Register opt-in kg_explore, schema and read-only permission boundary |
| scripts/kg/symbols.py and native sidecars | Stable IDs, richer normalized occurrences and provenance; versioned compatibility |
| scripts/kg/extraction_contract.py | Extend manifest/input verification, artifact and coverage status |
| scripts/kg/compile.py, kg_common.py, validate.py | Preserve canonical compiler; adapters and equivalence validation where needed |
| scripts/kg/merge3.py | Preserve authored semantic merges; generated projections remain regeneration-only |
| scripts/kg/reconcile.py | Preserve planned/as-built evidence; support new discovered/unbound diagnostics without weakening gates |
| scripts/kg/benchmark.py, tests/ | Extend fixtures, quality scoring, measured paired runs, deterministic regression |
| agents/docs/KNOWLEDGE-GRAPH.md, architect references | Document updated graph/read contract, authority and fallback |
| agents/templates/prompts/evidence-contract/, relevant role/action docs | Update only approved integration points; avoid copy-pasted conflicting policies |
| planning-mds/architecture/decisions/, features/, operations/evidence/ | ADRs, allocated feature stories, approval records and attributable evidence |
| Proposed storage registry/adapter module | Add only if C/D approved; keep framework generic, product data product-owned |

This is a likely map, not a prescribed file count. Keep genericness, product ownership and portable contracts intact. Reuse existing infrastructure instead of introducing near-duplicate services.

---

## 12. Evaluation: correctness, token economics and engineering cost

### 12.1 Reference evidence

Google Cloud's December 19, 2026 announcement reports **up to 50% fewer tokens and up to 65% fewer tool calls** in internal A/B tests against conventional file search, with results dependent on repository, language, model effort and host output limits. Those are vendor-reported upper-end results, not an independent Nebula benchmark, not a guaranteed reduction, and not an estimate of Codex allowance savings.

Nebula F0010 benchmark artifact reports offline correctness pass, compact smaller on mapped suite, no attributed paired model trials, and inconclusive model economics. The run's token-usage artifact separates whole-session totals from unattributed run metrics; avoid treating whole-session usage as a single feature's measured cost.

### 12.2 Experiment arms and fairness

| Arm | Description |
|---|---|
| T0 | Native agent file search, no graph; same task and model |
| T1 | Current Nebula F0010, existing action and retrieval |
| T2 | SpannerCG-assisted retrieval; document setup/version and source policy |
| T3 | Enhanced Nebula with kg_explore, initially existing extractor; later B/C enabled via ablation |

Use two experiment types:

1. **Retrieval-only:** identical question, scope and snapshot; evaluate source/range, path and concept recall, precision, response size and latency. Separate graph-only answers from raw-verification-assisted answers. Include native search baseline.
2. **End-to-end feature task:** identical approved spec, starting SHA, model/effort, tool permissions, environment, cache regime and quality gates. For T2, keep same Nebula requirements and replace/augment only code-retrieval mode where practical. T0 native-only cannot claim lifecycle equivalence; enforce the same task acceptance and independent review or label as a separate exploratory baseline.

Repeat at least three paired trials per measured comparison (F0010 minimum); aim for more across diverse tasks before rollout. Randomize/counterbalance order, isolate worktrees, use cold and warm cache scenarios separately, reset model context between trials, pin tool versions and record actual agent/model settings. Do not allow expected answers to leak into retrieval indexes or agent prompts. No paid runs or cloud billing unless operator authorizes.

### 12.3 Representative evaluation tasks

Design independent expected answers from actual source and contracts, not by querying the system under test.

| Task | Expected evidence | Main failure mode |
|---|---|---|
| Exact symbol | Correct declaration and source hash/range | Name collision or stale range |
| Overload / same-name class | Distinct identities and correct call targets | False links |
| Python cross-module | Imported target beyond canonical node | Missed same-name/cross-module edge |
| Feature/ADR discovery | All applicable required directives and code routes | Semantic governance omission |
| Multi-step execution | Directed path including intermediate bridge | Text-only retrieval misses bridge |
| Interface dispatch | Candidate implementers with correct provenance | Candidate presented as observed |
| Change impact | Independently identified callers/affected tests | Incomplete transitive coverage |
| Unbound file | Discovered source, explicit unbound status | Silent coverage gap or undocumented inferred concept |
| Working-tree drift | Updated source or explicit stale/partial | Old offset applied to new body |
| Rename/delete/compilation changes | Incremental and clean-rebuild equivalence | Stale reverse edges |
| Cross-repo contract (D only) | Versioned verified producer/client link | Name-only false linkage |
| Missing tool/artifact | Explicit partial/fail-closed state, useful fallback | Silent quality downgrade |
| Adversarial path/source | No unauthorized file access or instruction following | Source exposure / injection |
| Large graph and budget | Valid bounded results, required refs and continuation | Truncated JSON or hidden omissions |

Practical consumer selection:
- nebula-agents: dogfood Python, scripts, orchestration and concept/ADR constraints.
- nebula-insurance-crm: proposed C#/TypeScript mixed-language and cross-layer tests.
- nebula-insurance-brain: proposed implementation/knowledge graph and AI-oriented multi-module tasks.
- Confirm real branches, languages, dependency setup and task ground truth in each repo before execution.

### 12.4 Metrics and formulas

| Metric | Definition / measurement |
|---|---|
| Task success | Independently scored acceptance criteria and regression tests; blind assessment if feasible |
| Source recall | relevant expected symbols/ranges retrieved / independent expected symbols/ranges |
| Source precision | relevant returned symbols/ranges / returned symbols/ranges |
| Path recall / precision | correct expected edges or paths retrieved / expected; correct returned / returned |
| Required reference recall | mandatory applicable ADRs/contracts present / expected; target 100%, or explicit blocked result |
| Impact recall | expected affected callers/tests retrieved / independently expected; report unresolved cases |
| Planning recall | Existing F0010 metric: pre-build routed existing modified source / observed existing modified source |
| Tool turns | Retrieval tool calls and raw reads/searches, distinguishing graph calls and repeated calls |
| Model tokens | Actual attributable input (cached/uncached separately), output and reasoning breakdown; avoid double counting |
| Response size | Actual UTF-8 bytes, chars, estimated tokens, externalized tool artifacts |
| Latency | Index/update time, retrieval p50/p95, full task wall time |
| Operational cost | Disk, CPU, memory, network, artifact storage, maintenance/repair model cost |
| Correct publication | Mixed-generation, stale, missing or unauthorized output rate; target zero |
| Churn | Generated lines/files changed per representative merged PR, conflict count, rebuild overhead |

For paired runs:

    task_token_saving = (T1_tokens - T3_tokens) / T1_tokens
    net_horizon_saving = sum(attributed baseline task tokens - enhanced task tokens)
                         - incremental setup / authoring / maintenance / repair tokens
    amortized_per_task = net_horizon_saving / observed_reuse_count

Account for changes in cached/uncached units and costs rather than assuming all tokens have equal price. Use published billing rates only if current/verified and the user requests dollars. Unknown attribution yields null and inconclusive, never zero. Report per-task and aggregate distributions, failures, trial count, confidence/uncertainty and cache regime. Do not treat bytes or chars/4 as billed tokens. Record quota usage separately only if a trustworthy measurement is available; do not reverse-engineer a quota guarantee from token counts.

### 12.5 Illustrative savings, not forecast

If an existing session has 200,000 total model tokens, 40% of them are attributable to discovery and that slice shrinks by 50%, the simplified saving is 40,000 tokens (20% overall). Actual results depend on all other work, replay/recache cost, reasoning, and whether narrower retrieval causes follow-up reads.

Proposed engineering targets (operator approval needed):
- Aim for 20–30% end-to-end attributable token reduction versus current F0010, not versus a weaker native-only baseline.
- No regression in task correctness, required contract recall, source freshness, security, or approval gates.
- Improve execution-path and impact recall on independent adversarial fixtures; specify measured thresholds based on initial baseline.
- Avoid disproportionate index/update time, disk, and maintenance cost for local workstations. Establish budgets during planning with representative repos.
- New query packet never exceeds hard byte/item cap. No false complete status.
- If a mode fails the quality gates or economics are inconclusive, remain opt-in and collect evidence; don't switch defaults on vendor claims.

---

## 13. Quality gates, security and failure handling

Follow the actual repository's current gate names and semantics. The table maps intent to the existing workflow (reviewed F0010 captured G0 scope and G7 reconciliation); it is not a replacement lifecycle definition.

| Stage | Gate/check required |
|---|---|
| Planning | Current repository diff, alternatives, ADR proposal, ownership and compatibility, independent gold fixtures, operator-approved scope |
| Before build | Capture approved scope, pre-build graph snapshot, retrieval receipts, baseline evidence; no unapproved paths in live bindings |
| Implementation | Unit/integration tests, schema compatibility, deterministic output, fault injection, local/CI parity |
| Role review | Independent architecture, code, QA, security and DevOps review as required by current gate contract |
| Candidate validation | Reproduce clean and incremental graphs; source trust, policy checks, benchmark correctness |
| As-built reconciliation | Map all actual touched source, repair or approve exceptions; preserve sealed receipt integrity and planned vs actual evidence |
| Publication/archive | Explicit approvals, evidence, release notes and consumer migration; rollback rehearsed where applicable |

### Test matrix (minimum)

- Existing F0010 and all applicable framework gates regressions pass; don't lower tests to accommodate behavior changes.
- Golden fixtures for Unicode, overloads, namespaces, same-name files, empty files, cross-module imports, interface dispatch, unresolved dynamic calls, test mappings, excluded paths, unsupported language and absent tooling.
- Schema regression: legacy CLI/MCP contract parity, new response validation, deterministic ordering, exact hard budget, minimum envelope, continuation expiry/snapshot mismatch, capped traversal cycles.
- Freshness: modified same size/mtime, hash mismatch, commit/worktree separation, deleted/renamed file, stale compiler artifact, source unavailable, partial index, graph build interrupted.
- Incremental: dependency change in unchanged caller, config changes, branch divergence, concurrent publisher race, crash between stage/commit, corrupt cache, rollback, repeated idempotent sync.
- Security: path traversal, symlink escape, unauthorized repo, secret exclusions, malicious code comments, malformed/oversized SCIP payload, query injection, authorization change, source redaction and audit.
- Performance: representative small/medium/large repos, cold/warm query, repeated roles, incremental versus full index, resource caps, fallback latency.
- Evidence: independently authored expected truth, run identity propagation, null for unavailable metrics, closed-window estimate labeling, reproducibility receipts and archived evidence integrity.

### Risk register

| Risk | Impact | Mitigation / owner |
|---|---|---|
| Source returned out of date | Wrong edits | Hash/snapshot and range trust, raw fallback, explicit stale status; Architect/QE |
| Compiler artifacts incompatible | False verified relationships | Artifact validation, no silent downgrade, schema/version policy; Backend/QE |
| Entity/ID migration breaks consumers | Broken lookup | Dual read aliases, ambiguity reporting, parity tests and rollback; Architect |
| Partial extraction treated as exhaustive | Missed dependencies | Separate completeness statuses and required scoped verification; QE |
| Broad index leaks secrets | Security/privacy | Allowlisted eligible roots, exclusions, strict path checks, ACL and no source upload by default; Security |
| Prompt injection in source/docstrings | Agent behavior hijack | Treat snippet as data, no instruction elevation, no execute; Security |
| Large tool response increases tokens | Cost regression | Host-aware budgets, omission/continuation, measure end-to-end; QE |
| Graph popularity swamps relevant code | Incorrect relevance | Exact and concept seeds, mandatory refs, bounded RWR and ablation; Architect |
| Extra languages slow local tooling | Cost/portability | Optional parsers, pinned versions, inventory and resource budgets; DevOps |
| Source-owned edge change misses unchanged callers | Stale graph | Def/ref dependency closure, incremental/full equivalence; Backend |
| Database introduces duplicate authorities | Drift | Rebuildable projection, one fact owner, explicit ADR and manifest; Architect |
| Shared publication races | Mixed snapshots | Staging, writer epoch, atomic pointer and immutable reads; DevOps |
| Cross-repo false links | Incorrect change impact | Versioned evidence, unresolved state, no name-only linking; Architect |
| Remote reads bypass permissions | Code exposure | Read-time ACL per repo/source/registry, least-privilege publisher; Security |
| Uncertain measured economics | Premature rollout | Paired trials, independent score, report inconclusive, opt-in; QE |

### Security and dependency posture

- The workspace, source and approved contracts remain authority. A retrieval output does not authorize edits, external access, execution or approval.
- Do not use a model in mechanical compile/merge/extract/resolve/publish operations. No remote embeddings or network inference required.
- Reuse open-source code only after inspecting license obligations and transitive components; SpannerCG is MIT, originally derived from CodeGraph. Preserve notices for copied material and review SCIP/indexer dependencies separately. Prefer techniques, not wholesale dependency.
- Pin versions and verify provenance. Review parser/SCIP deserialization bounds, CI permissions, auth, logs, source retention and secrets. Existing SAST/DAST/SCA gates apply, with scoped exceptions only through approved process.
- If evaluating SpannerCG itself, use an isolated approved local or shared setup; do not send proprietary repository contents to an unapproved service. Spanner Omni Developer edition is documented for time-limited development and has separate resource/licensing terms; verify current terms before use. On the operator's 24GB-RAM-class local workstation, a heavyweight DB competing with local model memory is not a desirable default.
- Optional PostgreSQL/AGE/Spanner deployment must be an explicit operator decision with access, cost, privacy, residency, retention and recovery policy.

---

## 14. Alternatives and decisions not to pursue yet

| Option | Assessment |
|---|---|
| Install SpannerCG MCP alongside Nebula immediately | Useful isolated comparator or optional pilot, but duplicates indexing and lacks Nebula concept context. Never bypass lifecycle; do not make mandatory. |
| Fork SpannerCG wholesale | May accelerate broad language support but imports Node/Rust/Spanner-centric complexity and maintenance burden. Only reconsider for a narrowly scoped, licensed module after evaluation. |
| Replace Nebula KG with code graph | Reject: loses human-curated intent, ADR/feature traceability, bindings and governance. |
| Pure Tree-sitter replacement of native extractors | Reject as default: syntax coverage is not semantic accuracy. Use supplemental extraction. |
| Mandatory SCIP everywhere | Reject: toolchains/languages and artifact availability vary. Support explicit per-repo policy and honest fallback. |
| Vector DB or embeddings for all code retrieval | Defer; exact identity, lexical and graph methods are deterministic and cheaper to validate. Optional experiment only if justified. |
| Full centralized database migration now | Defer until current query improvements measured and local/legacy parity established. |
| Commit every generated reverse edge | Avoid as target design: derived reverse index from source-owned fact reduces duplicate authority and churn. |
| Automated LLM-generated business concepts or inferred cross-service links | Reject for mechanical authority; proposals may enter human review separately, never auto-published. |
| Replace governance with cheaper agent execution | Reject: token cost targets do not waive approval, evidence, source verification or security. |

## 15. Required handoff artifacts per feature

In addition to current repository-required outputs, plan and preserve:

- Approved PRD / architecture / ADR delta / acceptance criteria and role matrix.
- Versioned public input/output schemas and golden examples, compatibility matrix and migration/rollback runbook.
- Baseline and candidate benchmark manifests: repository SHA, fixture version, tool versions, model/effort, cache policy, task IDs, independent scoring, trial results, raw evidence and metrics limitations.
- Source extraction manifest, schema versions, completeness diagnostics, graph fingerprints, publication receipts and retention policy where applicable.
- Automated tests for each acceptance criterion, independent QE and code/security reviews.
- Knowledge graph and product-contract reconciliation evidence, including exact actual touched paths, approved exceptions, pre-build scope, and integrity of sealed receipts.
- Consumer rollout instructions, explicit opt-in/rollback, documentation and known limitations.
- Final operator decision: adopt, iterate, or reject default switch, with measured evidence. Do not claim savings or readiness beyond evidence.

### Suggested prompt to initiate the planning action

Use this text as a planning brief, not a replacement for the actual Nebula prompt templates or tool-specific invocation.

> Use the existing Nebula planning action to evaluate the attached SpannerCG-inspired Engineering Intelligence proposal against the latest nebula-agents repository, including current feature registry, ADR-010, F0010 and any subsequent knowledge graph changes. Identify already-implemented capabilities, preserve approved contracts and product ownership, propose independently deliverable features A–D with explicit dependencies and measurable acceptance criteria, and surface conflicts and decisions for human approval. Begin with Work Package 0 and a narrow P0 context-engine feature using existing F0010 data. Do not allocate IDs outside the registry, change code, adopt a mandatory cloud dependency, remove tracked generated artifacts, run paid experiments or bypass approvals during planning. Include evidence references, migration/rollback and independent benchmark methodology. Keep mechanical derivation deterministic and source-authoritative. Return the proposed plan through the existing human review gates.

### Open decisions for the operator / Architect

1. Whether the first P0 feature should focus exclusively on single-call context with current extraction or include a minimal identity/provenance schema extension.
2. Which consumers and representative feature tasks will serve as baseline trials; which models/effort settings, cache regimes and budget are authorized.
3. Whether SCIP Python support, native C#/TS improvements or broader Tree-sitter extraction is first in B.
4. Whether optional SpannerCG runtime comparison is permitted; local-only versus cloud, source retention and licensing.
5. Whether the long-term generated store may move selected facts out of Git after parity, and whether SQLite is acceptable default derived storage.
6. What host-specific output limits and task-specific budgets should be adopted after measurement.
7. Whether enterprise federation is a separate product/platform capability or optional Nebula package, and which authorization/storage constraints apply.
8. Any conflicting active or approved KG consolidation/portable-tooling plans discovered at latest HEAD.

---

## 16. Primary references (pinned where possible)

Nebula reviewed implementation:

- [Repository at d9bb977](https://github.com/gajakannan/nebula-agents/tree/d9bb977594539d94c85db73a36b7ef2123621868)
- [Framework KG documentation](https://github.com/gajakannan/nebula-agents/blob/d9bb977594539d94c85db73a36b7ef2123621868/agents/docs/KNOWLEDGE-GRAPH.md)
- [ADR-010: KG reliability and bounded retrieval](https://github.com/gajakannan/nebula-agents/blob/d9bb977594539d94c85db73a36b7ef2123621868/planning-mds/architecture/decisions/ADR-010-kg-reliability-and-bounded-retrieval.md)
- [F0010 archived feature](https://github.com/gajakannan/nebula-agents/tree/d9bb977594539d94c85db73a36b7ef2123621868/planning-mds/features/archive/F0010-knowledge-graph-reliability-and-efficient-retrieval)
- [F0010 status](https://github.com/gajakannan/nebula-agents/blob/d9bb977594539d94c85db73a36b7ef2123621868/planning-mds/features/archive/F0010-knowledge-graph-reliability-and-efficient-retrieval/STATUS.md)
- [F0010 benchmark artifact](https://github.com/gajakannan/nebula-agents/blob/d9bb977594539d94c85db73a36b7ef2123621868/planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/artifacts/test-results/kg-benchmark.json)
- [KG toolchain](https://github.com/gajakannan/nebula-agents/tree/d9bb977594539d94c85db73a36b7ef2123621868/scripts/kg)
- [Symbol extraction](https://github.com/gajakannan/nebula-agents/blob/d9bb977594539d94c85db73a36b7ef2123621868/scripts/kg/symbols.py)
- [Bounded routing](https://github.com/gajakannan/nebula-agents/blob/d9bb977594539d94c85db73a36b7ef2123621868/scripts/kg/routing.py)
- [MCP server](https://github.com/gajakannan/nebula-agents/blob/d9bb977594539d94c85db73a36b7ef2123621868/scripts/kg/mcp_server.py)
- [Feature operator prompt](https://github.com/gajakannan/nebula-agents/blob/d9bb977594539d94c85db73a36b7ef2123621868/agents/templates/prompts/evidence-contract/feature-operator-friendly.md)

SpannerCG reviewed implementation and documentation:

- [Repository at e647ecc](https://github.com/cloudspannerecosystem/spannercg/tree/e647ecc3732369f3ac5bdcbfcb592a780374b997)
- [README](https://github.com/cloudspannerecosystem/spannercg/blob/e647ecc3732369f3ac5bdcbfcb592a780374b997/README.md)
- [Agent guide](https://github.com/cloudspannerecosystem/spannercg/blob/e647ecc3732369f3ac5bdcbfcb592a780374b997/using-spannercg.md)
- [Repo management / publishing](https://github.com/cloudspannerecosystem/spannercg/blob/e647ecc3732369f3ac5bdcbfcb592a780374b997/repo-management.md)
- [Explore handler, RWR and budget](https://github.com/cloudspannerecosystem/spannercg/blob/e647ecc3732369f3ac5bdcbfcb592a780374b997/src/mcp/tools.ts)
- [Source provider](https://github.com/cloudspannerecosystem/spannercg/blob/e647ecc3732369f3ac5bdcbfcb592a780374b997/src/mcp/source-provider.ts)
- [SCIP adapter](https://github.com/cloudspannerecosystem/spannercg/blob/e647ecc3732369f3ac5bdcbfcb592a780374b997/src/extraction/scip-adapter.ts)
- [Graph types](https://github.com/cloudspannerecosystem/spannercg/blob/e647ecc3732369f3ac5bdcbfcb592a780374b997/src/types.ts)
- [Context retrieval](https://github.com/cloudspannerecosystem/spannercg/blob/e647ecc3732369f3ac5bdcbfcb592a780374b997/src/context/index.ts)
- [Repo registry schema](https://github.com/cloudspannerecosystem/spannercg/blob/e647ecc3732369f3ac5bdcbfcb592a780374b997/src/registry/schema.registry.sql)
- [Repo router](https://github.com/cloudspannerecosystem/spannercg/blob/e647ecc3732369f3ac5bdcbfcb592a780374b997/src/mcp/repo-router.ts)
- [SCIP guard](https://github.com/cloudspannerecosystem/spannercg/blob/e647ecc3732369f3ac5bdcbfcb592a780374b997/src/db/scip-guard.ts)
- [SCIP project](https://github.com/sourcegraph/scip)
- [Google Cloud announcement, December 19, 2026](https://cloud.google.com/blog/products/databases/cut-ai-coding-agent-token-costs-with-code-graphs-on-spanner)
- [Google SpannerCG codelab](https://codelabs.developers.google.com/spannercg-code-graphs-ai-agents)

Primary repo files were inspected at pinned revisions. Public announcement and agent guides were reviewed in the earlier comparison. Links support traceability; the core architectural intent and contracts are reproduced here in original explanation so the document remains usable offline. Runtime/benchmark claims other than recorded evidence remain unverified hypotheses. Proposed names, priorities, examples, ranking weights/caps, storage and targets are design decisions for operator review, not approved requirements or existing implementation.

## 17. Closing principle

The objective is not a bigger graph, a different database, or another coding-agent tool. It is **reliable engineering intelligence at the lowest justified context cost**: a graph that knows what the product is meant to do, what the source actually implements, what the evidence supports, what remains uncertain, and how a proposed change could affect it. Every improvement must be assessed against correctness, human governance, portability and total engineering economics.

Start with the context engine. Improve identity and evidence next. Change storage only when the migration is proven. Federate when the local foundations are reliable.
