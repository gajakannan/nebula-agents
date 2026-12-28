# Feature Assembly Plan — F0011 Engineering Intelligence and Context Retrieval

**Created:** 2026-12-25
**Author:** Architect role
**Status:** Approved 2026-12-25. Implemented, except S0005, and closed 2026-12-27 in run `2026-12-25-6a332607`; amendments are marked below.

## Overview

Add `kg_explore`, one opt-in local read operation that returns governing references and verified source in a bounded packet. It is a Python addition to `scripts/kg` with a CLI and an MCP adapter. There is no HTTP endpoint, database, UI, application entity or model call.

Decisions are in [ADR-011](../../../architecture/decisions/ADR-011-governed-source-backed-exploration.md). The wire contract is [`contracts/kg-explore-v1.schema.json`](contracts/kg-explore-v1.schema.json) with [examples](contracts/kg-explore-examples.json); where prose and schema differ, the schema wins.

```mermaid
flowchart LR
    R[CLI or MCP request] --> V[Validate and check opt-in]
    V --> A[Read and hash authored shards]
    A --> S[Resolve scope] --> G[Resolve reference tiers]
    V --> I[Select or refresh index generation]
    I --> P[Read and verify source slice]
    G --> B[Compose within budget]
    P --> B
    B --> D{Inputs unchanged?}
    D -- yes --> O[Packet and receipt]
    D -- no, once --> A
```

## Build order

| Step | Story | Exit checkpoint |
|------|-------|-----------------|
| 0 | — | Committed index regenerated; the extraction-input check would pass |
| 1 | S0001 | Baseline and protocol frozen; limits below confirmed or amended |
| 2 | S0002 | Reference fixtures reach 100% recall or an explicit blocked result |
| 3 | S0003 | Snippet, refresh and range-trust fixtures pass; CI check active |
| 4 | S0004 | Packets validate against the schema at every tested budget |
| 5 | S0006 | CLI/MCP parity; disabled mode leaves F0010 behavior unchanged |
| 6 | S0007 | Pilot report, or recorded decision to decline trials |
| 7 | S0005 | Only triggered capabilities, or a recorded not-built decision |
| 8 | S0008 | Rollback rehearsed; promotion decision recorded |

S0002 and S0003 may proceed in parallel after step 1.

## Files

| New file | Responsibility | Story |
|----------|----------------|-------|
| `scripts/kg/evaluation_protocol.py`, `tests/test_evaluation_protocol.py` | Freeze, verify and leak-check the S0001 protocol; summarize observed retrieval usage. Added at G0 of run `2026-12-25-6a332607`: the approved table had no home for S0001's offline command | S0001 |
| `scripts/kg/references.py` | Authored snapshot, scope resolution, reference tiers | S0002 |
| `scripts/kg/source_snippets.py` | Path authorization, verified reads, line slicing | S0003 |
| `scripts/kg/index_cache.py` | Generation selection, refresh, locking, range-trust proof | S0003 |
| `scripts/kg/explore.py` | Request validation, composition, budget, opt-in, CLI | S0004, S0006 |
| `scripts/kg/exploration_events.py` | Follow-up correlation from trial transcripts | S0006 |
| `planning-mds/schemas/kg-explore-v1.schema.json` | Installed copy of the contract | S0004 |
| `scripts/kg/tests/test_references.py`, `test_source_snippets.py`, `test_index_cache.py`, `test_explore.py`, `test_exploration_events.py` | Unit and contract tests | each |
| `scripts/kg/tests/fixtures/explore/` | Synthetic product with independently authored answers | S0001 onward |

| Existing file | Change | Story |
|---------------|--------|-------|
| `scripts/kg/shard_validate.py`, `planning-mds/schemas/kg-source/node.schema.json` | Accept optional `supersedes` (ADR IDs) on `adr` nodes | S0002 |
| `scripts/kg/symbols.py` | Split `_generate` so outputs can go to a staging directory; default behavior unchanged | S0003 |
| `scripts/kg/extraction_contract.py` | Add `verify_extraction_inputs`; leave `verify_generation` unchanged | S0003 |
| `scripts/kg/validate.py`, `.github/workflows/kg-reproducibility.yml` | Add and run `--check-extraction-inputs` | S0003 |
| `scripts/kg/mcp_server.py` | Register `kg_explore` when enabled | S0006 |
| `scripts/kg/benchmark.py` | Accepted-task economics beside the existing v1 trial format | S0007 |
| `agents/actions/spec/plan.yaml`, `feature.yaml`, `review.yaml`, then regenerated prompts | Opt-in retrieval step | S0006 |
| `agents/docs/KNOWLEDGE-GRAPH.md`, `agents/templates/kg-adoption-template.md`, `agents/templates/ci-gates-template.yml` | Usage, adoption, rollback, CI | S0006, S0008 |

## Limits

These are design defaults. S0001 measures them, then freezes or amends them before candidate trials.

| Limit | Default |
|-------|---------|
| Response | 16,384 UTF-8 bytes; allowed 1,024–1,048,576 |
| Items | 100; allowed 1–10,000 |
| Reference resolution | 3 s |
| Refresh, including lock wait | 60 s |
| Source file | 2 MiB |
| Diagnostics, omissions, follow-ups | 8 each; messages 300 characters |
| Cached generations | 2 most recent |

## Step 1 — Baseline and protocol (S0001)

1. Regenerate the committed index, then record revision, F0010 settings, observed routing usage and index state.
2. Author expected answers before running either arm. Store them under the run's evidence, outside trial worktrees.
3. Time regeneration on scratch copies of all three repositories.
4. Freeze `protocol.json` with a SHA-256. Amendments create a new version.

Proposed protocol values, for S0001 to confirm:

| Value | Proposal |
|-------|----------|
| Pilot size | 3 tasks per cohort × 2 cohorts × 3 pairs × 2 arms = 36 dedicated sessions |
| Quality threshold | Candidate acceptance rate no lower than F0010 in each cohort; zero missed mandatory references |
| S0005 trigger, per capability | At least 20% of a cohort's candidate trials contain a follow-up classified to that need |
| Smallest effect of interest | 20% fewer tokens per accepted task |

This plan does not authorize the sessions. The operator approves or declines them under S0007 AC11.

## Step 2 — References (S0002)

```python
@dataclass(frozen=True)
class AuthoredSnapshot:
    input_id: str                      # digest of sorted (path, sha256), including membership
    files: dict[str, str]
    features: dict[str, dict]          # excluded features included, edges intact
    nodes: dict[str, dict]
    bindings: dict[str, dict]

@dataclass(frozen=True)
class ScopeResult:
    requested: str | None
    effective: str | None
    basis: Literal["explicit", "inferred", "none"]
    resolution: Literal["resolved", "ambiguous", "mismatch", "unmapped", "not_found"]
    alternatives: tuple[str, ...]
    concept_ids: tuple[str, ...]

def load_snapshot(root: Path, *, deadline: float) -> AuthoredSnapshot: ...
def resolve_scope(snapshot, scope: str | None, source_path: str | None) -> ScopeResult: ...
def resolve_references(snapshot, scope: ScopeResult, root: Path, *, deadline: float) -> ReferenceResult: ...
```

**Snapshot.** List `kg-source/**` including `projections-meta.yaml` and the ontology, read each file once, hash and parse those bytes, and run the existing shard validation. Invalid shards return `authored_invalid` and a blocked verdict. Reuse `compile._records`, `kg_common.edge_ref_ids` and the existing binding matcher rather than writing second parsers.

**Scope.**
1. Explicit scope: look it up; missing gives `not_found`. With a source, find the concepts bound to the path. None bound gives `unmapped`; no overlap with the scope's `affects` gives `mismatch`. A story without its own `affects` uses its feature's.
2. Source only: find features and stories whose `affects` includes a bound concept, and group them by feature.
   - No feature: `unmapped`. Several features: `ambiguous`.
   - One feature with no matching story, or whose matching stories all have the same mandatory set: use the feature, or the story if exactly one matches.
   - One feature whose matching stories differ: `ambiguous`, listing the stories.
3. Archived features count. Never infer from names.

**Tiers.** Collect `governed_by` from the effective scope, the parent feature for a story, and in-scope concepts. A feature request does not add its stories' references. Collect `rationale[].adr` from the same concepts as related. Merge by ID; mandatory wins and keeps all reasons. Follow ADR `supersedes` in reverse to fill `superseded_by`, add the successor to the same tier, and stop at visited nodes. Sort by ID.

**Verdict.**

| Condition | Verdict |
|-----------|---------|
| Scope not resolved | `incomplete` |
| Missing node or file, invalid shards, timeout, second drift, or does not fit | `blocked` |
| Resolved, nothing recorded | `none_recorded` |
| Resolved, every target read and hashed | `complete` |

**Drift.** Before returning, re-list and re-hash the shards and referenced documents. If they changed, restart once; if they change again, return `reference_drift`.

**Amendments made while building S0002 (run `2026-12-25-6a332607`).** None changes the wire contract.

- Source ownership uses whole-path glob matching with the same meaning as index extraction, not `match_bindings_for_path`. That matcher uses `fnmatch`, whose `**/` needs at least one directory, and it misses 12 bound files in insurance-crm.
- When every matching story shares a rule set that the feature itself lacks, the result is `ambiguous`. Using the feature would have dropped the shared story rule.
- Several features or stories matching through inherited `affects` count as matches.
- A missing related decision is reported but does not block; only mandatory evidence and unknown concepts do.
- A successor's reason names the ADR it replaces.
- `validate.py` rejects a `supersedes` entry that names an unknown ADR, and `shard_validate.py` gains `validate_shard_data` so the exact bytes read are the bytes validated.

**Fixture note.** Phase B removes `coverage_excluded` from the live F0011 shard, so S0002 AC02 must use a fixture copy of the Phase A shard. insurance-brain's 48 excluded features give a second real case.

## Step 3 — Source and index (S0003)

```python
def authorize(root: Path, rel: str) -> Path: ...                    # raises path_forbidden / path_not_found
def read_slice(root: Path, rel: str, start: int, end: int | None) -> Slice: ...
def current_generation(root: Path, snapshot, *, deadline: float) -> GenerationResult: ...
def prove_range(generation, snapshot, symbol: dict, root: Path) -> RangeProof: ...
def verify_extraction_inputs(manifest: Path, root: Path) -> list[str]: ...
```

**Authorization.** Require a relative path with no `..`; no symlink in any component; a regular file; Git-visible (tracked, or untracked and not ignored); not matched by `.agentignore`; and not on the denylist: `.git/**`, `.kg-state/**`, `.env*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `id_rsa*`, `id_ed25519*`, `*credentials*.json`. Open with `O_NOFOLLOW` and check the descriptor. Forbidden, ignored and denylisted paths return the same message, so a caller cannot probe for them.

**Reading.** Read the file once. Hash it, decode as strict UTF-8, and slice on `\n` boundaries so CRLF and a missing final newline survive. `sha256` covers the returned bytes and `file_sha256` the whole file. Re-hash after composing; retry once, then return `source_drift`. An empty file returns `range_invalid`.

**Choosing a generation.**
1. Use the committed generation if `verify_extraction_inputs` passes and its `code-index.yaml` bindings equal the authored bindings.
2. Otherwise use the generation named by `.kg-state/explore/current.json` if its receipt verifies the same way.
3. Otherwise take `.kg-state/explore/lock` with `flock`, re-check step 2, and refresh.
4. If refresh fails, try `prove_range`.

**Refresh.** Run `symbols.py --staging-dir <tmp>` as a subprocess in its own process group, using bindings compiled in memory from the authored snapshot. Kill the group at the deadline. On success write the receipt last, rename the directory to `.kg-state/explore/generations/<key>/`, then atomically replace `current.json`. The key is the digest of inputs, memberships, bindings and extractor implementation. A refresh may read the existing extraction cache but writes only under `.kg-state/explore/`. It must not call `mark_stale` or `publish_generation`. Remove older generations under the lock; a reader whose generation disappears retries once.

**Proof for reusing a range.** All must hold, or return `range_untrusted`:
1. Stored outputs match the receipt hashes and the receipt is complete.
2. Extractor implementation matches.
3. The file's current hash equals the receipt's.
4. The receipt's bindings are recoverable, and the file maps to the same nodes under the authored bindings. For the committed generation, `code-index.yaml` must still match its receipt hash.
5. The ID has no collision suffix, and no changed, added or removed source file is bound to the same node.
6. For C# and TypeScript, no compilation input of that language changed. Python ranges depend only on their own file.

Reused ranges are labeled `validated_reuse`, relationships `stale`. If proof fails, a symbol request gets a path follow-up and a path request returns a raw range.

**CI input set.** `verify_extraction_inputs` checks receipt outputs, extractor implementation and every hashed input. For memberships it compares all files under compilation roots, but only `.py`, `.cs`, `.ts` and `.tsx` files for other bindings. This excludes `kg-source/**` shards while still covering bound source. It needs no extractor installed. Binding changes surface through `code-index.yaml`, which the reproducibility check ties to the shards.

The check fails at the current HEAD because #108 changed two bound files. Regenerate the index in the change that enables it.

## Step 4 — Composition and budget (S0004)

`explore.explore(request: dict, *, root: Path) -> dict` performs:

1. Validate the request; reject unknown fields, both source selectors, or neither scope nor source.
2. Load the snapshot. For a symbol, match a full ID exactly, else an exact name. Several name matches return `symbol_ambiguous` with IDs in `symbols` and no snippet.
3. Resolve scope and references. If blocked, stop and return no source.
4. Resolve the source. An incomplete verdict still returns the explicitly requested source, with status `partial`.
5. For a scope-only request, list files from `routing.build_routes` in its existing order, with no snippets.
6. Compose, re-check drift, write the receipt and encode with `routing._encode`.

**Budget.** Measure the real encoded response. Reserve the envelope with worst-case counters, then all mandatory references. If those exceed a limit, return `blocked` with the total and required limits. If the envelope itself does not fit, return the `budget_too_small` error. Then add symbols and snippets, related decisions and routes, stopping each category at its first item that does not fit. Fit an oversized snippet by binary search on whole lines and report `omitted_range`. If not even one line fits, return `line_too_long`. Merge overlapping or adjacent ranges in a file before encoding.

Items counted: each reference, scope alternative, symbol, snippet and route.

**Status.** `ok` means the scope resolved, the verdict is `complete` or `none_recorded`, requested content was returned and nothing was omitted. `blocked` follows the verdict. Everything else is `partial`.

**Receipt.** The response carries only an ID, the digest of the receipt body, so identical requests stay identical. The body goes to `.kg-state/telemetry.jsonl` through `emit_telemetry`: scope, basis, selector, policy, reference and extraction identities, returned paths, ranges and hashes, trust labels, verdicts, omissions and codes. It holds no source text or document bodies. If it cannot be written, `recorded` is false.

## Step 5 — Surfaces (S0006)

```text
explore.py [--scope F####[-S####]] [--symbol ID|NAME | --path PATH[:START-END]]
           [--max-output-bytes N] [--max-items N] [--run-id ID] [--product-root DIR]
explore.py --enable | --disable | --status
```

| Outcome | CLI exit | MCP |
|---------|----------|-----|
| `ok`, `partial` | 0 | Result |
| Invalid request, disabled, forbidden | 2 | `isError` with the same error JSON |
| `blocked` | 3 | Result |
| Internal or budget error | 1 | `isError` with the same error JSON |

**Opt-in.** `--enable` atomically writes `.kg-state/explore/config.json` as `{"contract_version": 1, "enabled": true}`. A missing, unreadable or unknown-version file means disabled. The setting is read on every call. When disabled, `tools/list` omits `kg_explore` and calls return `disabled`. Changes are recorded in telemetry.

**Product root.** Keep the existing `kg_common` guard. An ambient root naming another product fails with `product_mismatch`; `--product-root` overrides it explicitly.

**Instructions.** Edit the action specs, regenerate prompts and pass `prompt_drift`. The text says: when enabled, prefer a scoped request; treat its source as read only for the exact range returned; reviewers choose their own scope.

**Follow-ups.** `exploration_events.py` reads one trial session's transcript and links later tool calls to the preceding receipt. It stores tool name, path, range and an S0001 class, never content. Shell commands it cannot parse are `unknown` and cannot trigger S0005.

**Amendments made while building S0003, S0004 and S0006 (run `2026-12-25-6a332607`).** The wire contract is unchanged.

- Raw path requests and scope-only requests never need the index, so they report extraction `not_needed` and a null `extraction_id`. The approved example that pairs a raw path with `stale` stays valid but is not produced.
- The extraction check matches patterns against Git's file list instead of globbing. On insurance-brain the older check takes 3.7 s and this one about 1 s.
- Staged extraction always starts cold. The shared cache is keyed by every compilation input, so any edit already invalidates it.
- The time limit kills the extractor's process group. When no prebuilt C# extractor exists, `dotnet run` still writes its own ignored `bin/` and `obj/`, as it does today.
- `Container.name` selects a symbol, because the frozen `legacy-dispatch` case asks for it. Matching is always exact.
- With a scope and a source, decisions attached to every concept that owns the source apply, not only concepts the scope affects. This can add related decisions, each naming its concept.
- A story without its own `affects` lists its feature's routes.
- One request selects at most one source range, so there is never an overlap to merge.
- `reference_input_id` is 64 zeros when the authored shards could not be read at all.
- `explore.py --product-root` selects the product before any path is bound, so that product's own schemas apply. An MCP server started with a mismatched ambient root still refuses to start, as before.
- The new modules are bound to `capability:governed-context-exploration` now, so reviewers see the final graph. G7 still reconciles it.
- Follow-up correlation reads Claude Code transcripts only. Another harness needs a reader before its trials.

## Step 6 — Economics (S0007)

Keep `evaluate_model_trials` and its v1 fixtures. Add `evaluate_accepted_tasks(trials: list[dict], protocol: dict) -> dict`:

1. Require protocol hash, cohort, task, pair, arm (`f0010` or `f0011`), order, session IDs, outcome (`accepted`, `failed`, `blocked`), token categories and follow-up classes.
2. Reject a session used twice. Missing tokens make that arm's economics null; the outcome still counts.
3. Per cohort and overall, report attempts, acceptance and blocked rates, tokens per accepted task (null at zero accepted), paired differences and variance.
4. Return `inconclusive`, `promising` or `regressed`. A quality miss is always `regressed`. `measured` requires the confirmatory sample.
5. With trials declined, return `inconclusive` with reason `trials_declined` and mark trial criteria not run.

## Step 7 — Conditional expansion (S0005)

Not designed here beyond the approved acceptance criteria. If triggered, the Architect adds an amendment and a contract version before work starts.

## Step 8 — Rollout (S0008)

Publish framework changes first and use them in nebula-agents. Consumers copy tooling and schema, regenerate, run the CI check, then opt in. To roll back, run `--disable` and delete `.kg-state/explore/`; no authored or committed file changes. Rehearse this and confirm the setting after restarting the MCP server.

## Mutation traceability

| Action | Carrier | Authority | Failure and concurrency | Evidence and test |
|--------|---------|-----------|-------------------------|-------------------|
| Refresh index | `.kg-state/explore/generations/` | Local OS user | Lock, deadline, atomic rename; prior generation kept | Receipt; concurrent, crash and timeout tests |
| Enable or disable | `.kg-state/explore/config.json` | Local OS user | Atomic replace; bad file means disabled | Telemetry; reload test |
| Record receipt | `.kg-state/telemetry.jsonl` | Local OS user | Failure reported, response still served | Content-exclusion test |
| Save protocol or results | Run evidence folder | Authorized operator | New version; never overwrite | Hash check on reload |

## Test plan

| Area | Required cases |
|------|----------------|
| References | Excluded feature; `rationale` only; both tiers; `none_recorded`; missing node and file; cycle; superseded ADR; shard added, removed or edited without compiling; document edited; drift during a request |
| Scope | Two features sharing source with different ADRs; story inheritance; stories with differing rules; unbound source; mismatch |
| Source | Unicode, CRLF, no final newline, empty, binary, over 2 MiB, long line; traversal, symlinked parent, ignored, denylisted; edit during read |
| Index | Committed current; refresh; two concurrent callers; timeout; missing extractor; crash before rename; each proof rule failing alone; unrelated edit permitting reuse |
| CI check | Source edit fails; binding edit fails; shard-only change passes; clean passes; runs without node or dotnet |
| Budget | 1,024, default and maximum bytes; item limits; every packet validates against the schema; repeated requests are identical |
| Surfaces | CLI/MCP equality for every outcome; disabled mode; wrong ambient root; unchanged legacy fixtures |
| Economics | Failed attempts counted; zero accepted; missing usage; reused session; one regressed cohort; declined trials |

Also run the existing `scripts/kg/tests` and `agents` suites, lifecycle gates and at least 80% coverage of changed production code. Python 3.12 (CI) and 3.14 must agree.

## Knowledge-graph binding plan

New nodes: `adr:011-governed-source-backed-exploration` and `capability:governed-context-exploration`. F0011 and its stories also affect the two existing KG capabilities. At G7, bind the new `scripts/kg` modules and installed schema to the new capability. No live binding is added now, because those files do not exist.

## Review matrix

All five proposed roles are confirmed for every story: Quality Engineer, Code Reviewer, Security Reviewer, DevOps and Architect. Security is required because this is the first KG operation to return source text. Frontend and AI Engineer are not in scope; there is no UI, prompt-driven behavior or model integration.

## Dependency audit

| Dependency | Evidence | Result |
|------------|----------|--------|
| F0006 | Run `2026-07-12-207a311b`, status approved | Satisfied |
| F0010 | Run `2026-12-05-7b3eaa95`, approved and archived, all required gates passed | Satisfied |
| F0007 | No approved feature run; implementation merged, rollout HOLD, five signoffs outstanding | Accepted by the operator as a non-blocking risk on 2026-12-25 |

## Risks

- **Source-only requests will often be ambiguous** where several features share tooling. This is the approved behavior; S0007 reports how often it happens.
- **Slow refresh on consumers.** Their regeneration time is unmeasured. If it exceeds 60 s, S0001 amends the limit or consumers rely on a current committed index.
- **Larger packets may cost more tokens than they save.** The pilot tests this, and the default stays off without evidence.
