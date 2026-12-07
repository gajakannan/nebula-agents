# Feature Assembly Plan — F0010 Knowledge Graph Reliability and Efficient Retrieval

**Created:** 2026-12-02
**Author:** Architect role
**Status:** Completed and archived after G8 closeout (2026-12-06). The interfaces below were implemented; see GETTING-STARTED.md for the commands as built and STATUS.md for post-merge corrections.

## Overview

Extend the existing local KG tools and active action specifications. Retain authored shards, deterministic projections, committed derived indexes, raw-artifact authority, explicit approvals, and the CLI fallback. Add trustworthy extraction, bounded useful routing, evidence-backed planning/reconciliation, and attributable cost measurements. This feature adds no HTTP service, database, graphical UI, or application business entity.

## Architecture and data relationships

```mermaid
flowchart LR
    A[PM feature intent and Architect source shards] --> B[Existing compiler]
    B --> C[Committed graph projection]
    D[Bound source and required extractors] --> E[Validated extraction and cache receipts]
    E --> F[Committed symbol and sidecar indexes]
    C --> G[Bounded query builder]
    F --> G
    G --> H[CLI and MCP adapters]
    H --> I[Agent verifies authoritative source ranges]
    I --> J[Changed path reconciliation]
    J --> A
    H --> K[Run-scoped usage evidence]
    K --> L[Independent accuracy and economics benchmark]
```

The deployment boundary remains local files/processes: human/agent → CLI or existing stdio MCP → shared query/extraction builders → selected repository. Evidence writes remain confined to the resolved product/run roots. C4 context/container meaning is unchanged; the diagram details the internal tooling seam. No ERD for application entities is applicable. Derived data relationships are file → binding set → extraction receipt → symbol ranges; feature/story → existing canonical refs → route; operation → input/output fingerprint → stage-local receipt; run → identified turns → measured usage → benchmark observation.

## Build order

| Step | Stories | Required checkpoint |
|---|---|---|
| 1 | S0001 | Missing/failing extraction cannot publish fresh artifacts; cold/warm cache equivalence |
| 2 | S0002 | Compact routes contain paths/ranges within bytes/items bounds and CLI/MCP parity |
| 3 | S0003, S0005 | Active specs/prompts use query-first source precedence; attributable events and windowed usage |
| 4 | S0004 | Each changed source path has a verified binding or explicit disposition |
| 5 | S0006 | Reuse is restricted to equivalent successful generation within the same run/stage |
| 6 | S0007 | Independent task answers and paired cost/accuracy report |
| 7 | S0008 | Compatibility, cold checkout, adoption and rollback recipe verified |

Slice fixtures may be prepared independently; integration follows this order. F0006 provides the compiled graph baseline. F0007's active typed operations provide integration hooks; its outstanding feature closeout is not declared complete by this work.

## Existing code and exact change surfaces

These paths identify existing implementation to modify, not proof that F0010 behavior is delivered. The planning graph maps them through the existing compiled projection capability and a new explicitly planned capability.

| Files | Current seam | Planned change / stories |
|---|---|---|
| `scripts/kg/symbols.py` | `SubprocessExtractor.extract`, `run_extractor`, `build_symbol_bundle`, cache and index writers | S0001 explicit result states, identity-aware invalidation, transactional multi-language publication and sidecar parity |
| `scripts/kg/csharp-symbols/Program.cs`, `scripts/kg/ts-symbols/extract.js` | Existing subprocess extractors and line ranges | S0001 parse-status/completeness adapters; preserve language-specific semantics; no new model extraction |
| `scripts/kg/lookup.py`, `hint.py`, `blast.py`, `diff-impact.py`, `risk.py` | Query builders and unbounded legacy rendering | S0002 shared compact view and budget enforcement; preserve legacy calls |
| `scripts/kg/mcp_server.py`, `kg_common.py` | CLI builder adapters, result caching, `emit_telemetry` | S0002 parity/cache invalidation; S0005 explicit run context and query outcomes |
| `agents/actions/spec/plan.yaml`, `feature.yaml`, `build.yaml`, `review.yaml`, `defect-bugfix.yaml` | Context, typed operations and role judgment | S0003 route before discovery, durable concise evidence; S0004 touched-source verification; S0006 operation-local eligibility |
| `agents/actions/plan.md`, `feature.md`, `build.md`, `review.md`, `defect-bugfix.md` | Human workflow | S0003 source precedence, existing-node mapping, generated-file ownership and justified targeted search |
| `agents/product-manager/SKILL.md`, `architect/SKILL.md`, `backend-developer/SKILL.md`, `frontend-developer/SKILL.md`, `quality-engineer/SKILL.md`, `code-reviewer/SKILL.md`, `security/SKILL.md`, `ai-engineer/SKILL.md`, `technical-writer/SKILL.md`, `devops/SKILL.md` | Retrieval/authoring guidance | S0003 consistent role-owned shards, narrow verification and fallback; remove instructions to edit generated graph files |
| `agents/docs/KNOWLEDGE-GRAPH.md`, `CONTEXT-ENGINEERING.md`, `AGENT-USE.md` | Shared KG contract | S0002/S0003 compact routes, truthful tier semantics and bounded compilation-root analysis |
| `agents/scripts/render-prompts.py`, `audit-contract.py` | Prompt compiler and prose audit | S0003 regenerate active prompts from specs; include role skills and distinguish prohibitions from instructions |
| `agents/templates/feature-assembly-plan-template.md`, `kg-reconciliation-template.md` | Prediction and as-built evidence | S0003 existing refs versus anticipated files; S0004 verified path dispositions and snapshot identity |
| `agents/product-manager/scripts/validate-feature-evidence.py` | Active-policy feature evidence checks | S0004 machine-check touched dispositions under a new dated policy; keep historical policies immutable |
| `agents/scripts/capture-run-telemetry.py`, `run-gate.py`, `scripts/kg/kg_usage.py`, `eval.py` | Session aggregation, event identity, graph self-agreement | S0005 window/identity attribution and outcome-qualified metrics; S0006 local generation receipts |
| `scripts/kg/compile.py`, `validate.py`, `reproducibility.py` | Core compile, freshness, no-match and consistency checks | S0001 completeness validation; S0006 expose deterministic dependency/output fingerprints without weakening checks |
| `scripts/kg/generated_paths.yaml`, `agents/templates/prompts/evidence-contract/`, `blueprint-setup/` | Generated artifact/consumer scaffold policy | S0008 versioned manifest and generated prompt/scaffold updates; derived indexes remain committed |

Relevant existing tests include `scripts/kg/tests/test_symbols_sidecar.py`, `test_lookup_tier.py`, `test_mcp_server.py`, `test_eval_source.py`, and `agents/scripts/tests/test_capture_run_telemetry.py`, `test_run_gate.py`, `test_render_prompts.py`. Extend them and add focused fixtures; do not regenerate the entire product source as test expectations.

## New files proposed for implementation

| File | Responsibility |
|---|---|
| `scripts/kg/extraction_contract.py` | Explicit parse/completeness records and cache identity |
| `scripts/kg/routing.py` | Compact route construction, ranges, deterministic serialization and budget |
| `scripts/kg/reconcile.py` | Read-only changed-path inventory and disposition verification |
| `scripts/kg/benchmark.py` | Independent-task comparison runner; no model call by default |
| `agents/scripts/kg_generation_receipts.py` | Narrow same-stage generation eligibility and receipt verification |
| `scripts/kg/tests/test_extraction_contract.py`, `test_routing.py`, `test_reconcile.py`, `test_benchmark.py` | Contract, failure, determinism and independent relevance fixtures |
| `agents/scripts/tests/test_kg_generation_receipts.py` | Complete-invalidation and non-reusable operation fixtures |
| `scripts/kg/tests/fixtures/value-review/` | Synthetic generic Python/C#/TS, unmapped/stale fixtures and independently authored expected answers |
| `agents/docs/KG-ADOPTION.md` | Portable dependency, CLI/MCP diagnostic, pin-order and rollback recipe |

Wire schema publication into the existing product scaffold/manifest after implementation. The approved routing schema lives in this feature's `contracts/` directory; it is a planning contract, not an installed runtime schema yet.

## Step 1 — Extraction reliability and migration (S0001)

Proposed Python interfaces in `extraction_contract.py`:

```python
from dataclasses import dataclass
from typing import Literal

@dataclass(frozen=True)
class ExtractionIdentity:
    language: str
    file_sha256: str
    binding_set_sha256: str
    extractor_contract_version: str
    toolchain_version: str
    compilation_inputs_sha256: str

@dataclass(frozen=True)
class ExtractionResult:
    language: str
    status: Literal['success', 'failed', 'unavailable']
    requested_files: tuple[str, ...]
    parsed_files: tuple[str, ...]
    records: tuple[dict, ...]
    diagnostic_code: str | None
    diagnostic_message: str | None

def cache_identity(path: str, binding_ids: tuple[str, ...],
                   extractor_version: str, toolchain_version: str,
                   compilation_digest: str) -> ExtractionIdentity: ...
```

1. Resolve bound files and supported required languages from actual selected bindings. Pure bootstrap with no bound source is valid, not a failure.
2. Probe required toolchains even when the cache is warm. A legacy cache without identity/completeness version is a miss, never a trusted empty parse.
3. Hash sorted binding membership and actual compilation inputs, including additions/deletions and relevant extractor options/tool versions. Conservatively invalidate affected compilation scope when cross-file semantic changes cannot be localized.
4. Missing executable/dependency, timeout, nonzero exit, invalid response or requested-file parse omission returns failed/unavailable. Extractors must identify parsed files, including successful empty files. Do not infer success from an empty records list.
5. Assemble every required language and sidecar in staging. Resolve cross-file IDs and call edges after all records are available; the cache-independent sidecar must use the full bound set. A partial result publishes no new successful cache/index generation.
6. Publish index/cache/sidecar data using a generation identity and completion manifest written last. Readers reject mixed generations or missing completion markers; failure preserves the prior completed generation and marks it stale. Multi-file rename alone is not claimed to be a transaction.
7. Fresh reconciliation validates file membership, completeness and generation identity. Prior valid data may assist diagnosis but cannot satisfy current required extraction.

Required tests: unavailable → installed retry on unchanged input; failure in the second language leaves prior completed generation readable; empty valid module; moved binding; file addition/deletion; caller changes outside bound files; cold/warm sidecar equivalence. Preserve current CLI validation exit-code conventions: zero is complete success; nonzero is failure with concise recovery detail.

## Step 2 — Routing response and output bounds (S0002)

Proposed explicit opt-in flags for feature/story lookup:

```text
lookup.py F#### --view routing --tier 1 --max-output-bytes 16384 --max-items 100
lookup.py F#### --view legacy --tier 4
diff-impact.py <range> --view routing --max-output-bytes 16384
risk.py <existing target arguments> --view routing --max-output-bytes 16384
```

The `--view` flag is new. Unspecified view preserves legacy response shapes and tier behavior. MCP adds equivalent optional `view`, `max_output_bytes`, `max_items` arguments. Active prompts opt into routing only after compatibility tests. Tier controls legacy detail, not an invented multi-hop traversal; update contradictory depth prose. Transitive graph traversal is not redesigned in this feature.

`routing.build_routes(target: str, bundle: dict, *, max_items: int) -> dict` returns the approved `routing-v1.schema.json` shape. `routing.serialize_bounded(payload: dict, *, max_output_bytes: int) -> bytes` measures the actual UTF-8 serialization, not a token estimate. The approved budget range is 1,024–1,048,576 bytes; default 16,384. Values outside it are rejected. Numeric targets were approved with this architecture on 2026-12-05.

Return deterministic node/file routes, source references and optional symbols with existing start/end lines. Deduplicate files shared across nodes and record owners; do not embed file bodies, full notes or rationale history. Match file hashes when available; stale or unavailable hashes/ranges make verification necessary and cannot claim complete symbol discovery. Bounded feature results can still be useful without asserting exhaustive symbol recall.

Order by direct target relevance then stable node/file/symbol IDs. Remove optional symbol detail and then tail routes as needed to fit the byte/item limit. Record omitted counts by category, `status=partial`, `complete=false`, and a deterministic follow-up command. Omitting details must never masquerade as no match. Follow-up output can be persisted explicitly to a repository-contained artifact and returned by reference, with actual paths validated against symlink/traversal escape. Full output stays deliberate; errors remain bounded. Legacy CLI/MCP parity fixtures must pass unchanged.

## Step 3 — Planning and action contract (S0003)

PM records intent; Architect adds existing affected nodes using source evidence and existing binding routes. New anticipated paths belong in the assembly plan's prediction block, not fabricated live bindings. Existing compiler no-match rules continue to apply.

Planning and G0 retain a concise retrieval receipt with `target`, `run_id`, `graph_fingerprint`, `artifact`, `source_refs`, `gaps`, and `fallback_reason`. Queries may produce an unmapped result on a new product; record that outcome and justified narrow discovery rather than inventing nodes. An absence of evidence prompts repair, while the existence of a receipt never automatically approves scope.

Edit active action specs first, regenerate prompts, then align prose, all retrieval role skills and ontology retrieval instructions in scaffold/current authored ontology. Never hand-edit generated product ontology or tracker regions. Expand audit scope and handle negated phrases. Frozen historical action-policy fixtures preserve their old meaning; introduce active dated enforcement for new runs rather than rewriting historical evidence.

## Step 4 — Changed path inventory (S0004)

`reconcile.build_inventory(base: str, head: str, bundle: dict, *, plan_snapshot: str | None) -> dict` uses explicit Git revisions and rename-aware statuses. Proposed CLI:

```text
reconcile.py --base <revision> --head <revision> --plan-snapshot <revision-or-receipt> --json
```

Inventory records include `path`, optional `previous_path`, change type, matching binding IDs/patterns, disposition (`bound`, `exempt`, `unresolved`, `deleted`), rationale/owner/evidence, and pre-build snapshot confidence. Source-root/language inclusion and permitted generated/support exclusions are configurable and recorded. Deleted routes and renamed old paths are checked separately.

G7 verifies dispositions against compiled bindings rather than trusting narrative claims. Unresolved touched production code blocks the new active-policy reconciliation. Exemptions must carry source-specific rationale and an approver; broad new blanket exemptions do not satisfy coverage. Unrelated pre-existing gaps are reported, not automatically made blockers. Coverage-excluded completed touched features require repaired mappings or an explicit, attributable temporary migration waiver.

The actual contributor pre-build graph is the planning baseline. Unknown or squash-parent-only provenance yields null planning recall with explanation. All as-built path records remain independently verifiable. G8 verifies G7 and updates lifecycle paths only; any semantic delta returns to Architect ownership.

## Step 5 — Run identity and usage (S0005)

Add shared `NEBULA_RUN_ID` fallback; precedence is explicit argument, provided run context, then labeled ad-hoc ID. Propagate action/feature/mode/gate through `run-gate.py` and CLI/MCP. Feature ID is null only for genuinely unscoped queries. Separate `matched`, `unmapped`, `negative-result`, `partial`, `stale`, and `failed` query outcomes. Match semantics derive from the actual payload shape, not a nonexistent `scope` key.

`capture-run-telemetry.py` gains a pure selector:

```python
def select_run_turns(sessions: list, *, run_id: str,
                     start_utc: str, end_utc: str) -> tuple[list, dict]: ...
```

Select identified matching turns with `start <= timestamp <= end`; deduplicate harness/session/message IDs and distinguish child identities. Overlap without reliable identity is not sufficient attribution: omit or mark the segment unknown and record exclusions. Preserve separately labeled whole-session totals, and report missing/ambiguous sessions. Gate phases operate on the selected turns. Do not rewrite previous approved run artifacts.

Keep measured token categories distinct from chars/4 estimates and optional model-specific price assumptions. Unknown values remain null. Reasoning already included in output is not added twice. Cost/evaluation success joins an observed terminal gate outcome, not absence of escalation. Retain sanitized summaries in run evidence before rotating local detail.

## Step 6 — Conservative local reuse (S0006)

Proposed `kg_generation_receipts.eligible_receipt(run_id: str, stage: str, operation: str, fingerprint: str, outputs: dict[str, str]) -> dict | None` accepts only successful deterministic generation receipts from the same run and stage. Eligibility is allowlisted to compile/symbol/decision/coverage generation; initially disable individual operations until all dependencies have an explicit fingerprint.

Fingerprint covers canonical argv/options, script/transitive implementation and extractor versions, complete input contents and membership, output hashes and generation identity, Git refs/history for history-derived signals, and volatile metadata where output depends on it. If dependency completeness is uncertain, execute. A receipt cannot reuse failure, missing output, partial extraction, final plain validation, approval, role judgment, human checkpoint or any operation from a different stage/run. If coverage depends on mtimes/history, include them or leave it ineligible.

Retain both G7 and G8. Archive/status edits change fingerprints. Always execute final validation after the last relevant mutation; reuse saves equivalent generation subprocesses and output, not new authority. The runner records reuse as a distinct result linked to its original successful artifact; no mutable caller-supplied PASS file is accepted.

## Step 7 — Independent benchmark and acceptance (S0007)

`benchmark.py` runs synthetic fixture tasks offline by default and emits a versioned JSON comparison plus a short human verdict. Fixtures cover known Python/TS/C# definitions, authorization references, cross-feature shared changes, a stale binding and missing mapping. Independent QE ground truth contains expected relevant files/ranges/dependencies and behavioral assertions authored before running KG queries.

Measure graph-assisted versus scoped-search discovery on the same snapshot. Acceptance: no task loses relevant-file/dependency recall or critical contract correctness; compact routing beats legacy-full payload bytes on matched fixtures; unchanged-stage maintenance executes fewer eligible generation processes. Dynamic-call uncertainty remains explicit, not converted to a false completeness guarantee.

Optional model pilots require an explicit model/harness configuration and permission to use that provider; no automatic paid call in CI. Counterbalance order and collect at least three paired repetitions. Record actual token categories, elapsed time, source ranges opened, maintenance authoring/repair, confidence and observation horizon. Include observed later reuse to assess amortization. A 3–4-feature consumer observation is follow-up evidence, not a causal comparison between unrelated features. Unknown usage or absent comparable baseline yields `inconclusive`; unsupported monetary or defect claims are prohibited.

## Step 8 — Rollout and compatibility (S0008)

Publish the changed generic tooling/schema/scaffold manifest and framework revision before consumer pins advance. Test Python-only and mixed-language cold checkouts, explicit root selection and both CLI/MCP transports. Document workspace, framework and product launch examples without mutating global settings. CLI remains usable when MCP is absent; framework tool availability is diagnosed rather than assumed from one missing local config file.

Migration invalidates legacy caches once; preserve old indexes until a complete compatible generation succeeds. Query receipts identify index generation/version. Rollback restores the previous tooling and contract version with regeneration from authoritative source shards; source nodes are not discarded. Consumer-specific Python sidecar patches require generic regression coverage before upstreaming.

Retain current committed symbol-index policy. Review source shard deltas and concise compile summaries by default; generated full diffs are diagnostic artifacts only. Adopt compact workflow defaults only after accuracy passes and the PM records a measured or explicitly inconclusive economics decision. Consumer rollout itself is a separate owned change.

## Ownership and mutation traceability

| Entry/action | Carrier and authority | Failure/concurrency | Persistence and audit evidence |
|---|---|---|---|
| Architect changes semantic mapping | Role-owned source shards; local OS permissions | Compiler rejects invalid refs/zero-match paths; concurrent source changes invalidate receipt | Recompile; fresh-process lookup and verified inventory; source diff and operation log |
| Regenerate symbols/cache | Local extractor runner; no remote auth | Required-language failure/mixed generations block publication; serialize publication with a per-product lock | Completion manifest written last; fresh reader sees one completed generation |
| Explicit full-output artifact | CLI output beneath resolved allowed root | Reject traversal/symlink escape; no source graph overwrite | Hash/path reference in concise response |
| Record usage/reconciliation | Run-scoped evidence; existing role/checkpoint ownership | Invalid identity/window/schema cannot imply success; append new evidence rather than rewriting prior approved runs | Reload JSON, verify hashes and sanitized metadata |
| Reuse a generation receipt | Typed runner's same-run/stage allowlist | Any unknown dependency or altered artifact forces execution | Link new audit entry to original receipt, then execute final validation |

No HTTP endpoints, Casbin application policies, SQL migrations or DI container registrations apply. These are local script contracts. Permission and path-boundary failures use existing command exit conventions with stable bounded diagnostics.

## Integration checkpoints and required verification

- Extraction fixtures: valid empty module versus missing compiler; full generation failure recovery; node ownership move; compilation membership invalidation; cache-independent sidecar; legacy migration.
- Query fixtures: paths at workflow tier 1; actual UTF-8 cap and deterministic truncation; minimum budget rejection; ambiguous/unknown/stale/unmapped distinction; existing range reuse; MCP/CLI parity; legacy snapshots.
- Planning/reconciliation: existing shared module included; proposed future path kept separate; unsupported raw-layer authoring guidance rejected; missing/false binding claims fail; rename/deletion/exemption and unknown squash baseline handled.
- Metrics/reuse: successful lookup nonempty; intentional negative distinct; CLI/environment/ad-hoc precedence; multi-run/session windows and deduplication; missing usage null; no success inferred from silence; every dependency invalidation executes; final validation never reused.
- Rollout: focused pytest suites for KG, action specs/prompts, capture, runner and feature-evidence validator; static schema examples; cold checkout with real available toolchains, missing-tool failure tests, and framework lifecycle checks required by the active stage.
- Evidence: test results, source/input revisions, artifact hashes, extraction completeness, independent benchmark ground truth/verdict and rollout manifest under the feature run's durable artifacts. Planning approval creates no feature-completion approval or implementation signoff.

## Risks and decisions requiring review

The byte/item limits and default-promotion policy were approved as design on 2026-12-05; later default promotion still requires the specified accuracy evidence and PM decision. Complete dependency fingerprinting is harder than skipping a subprocess; begin with an empty allowlist and add proven deterministic cases. Atomic generation and cross-file cache invalidation require careful failure fixtures. Generic instructions must not absorb consumer business semantics. ADR-010 was Accepted with architectural approval on 2026-12-05. Semantic completeness and requirement correctness remain reviewer decisions even when all structural checks pass.
