# Code Review Report — F0010-knowledge-graph-reliability-and-efficient-retrieval run 2026-12-05-7b3eaa95

Independent Code Reviewer review, 2026-12-06. Security review runs separately. This report evaluates local implementation; it does not approve G4, publication, a consumer upgrade, or a merge. The current run retains its frozen 2026-07-11 contract; 2026-12-05 enforcement applies to future runs.

## Reviewed Files

The canonical changed-file set is `scm.diff_artifact`: `artifacts/diffs/changed-files.txt` in this run. Reviewed implementation includes extraction/publication, Python/C#/TypeScript adapters, bounded CLI/MCP routing, reconciliation, benchmark fixtures, portability, telemetry, generation receipts and their typed-runner integration. Reviewed integration includes the module `agents → product-manager → scripts → validate-feature-evidence.py`, dated action policy, action/prompt changes, scaffold/adoption instructions, and extractor CI. The validator module's exact repository path is recorded in the canonical changed-files artifact.

The feature assembly plan, eight story contracts, routing schema, solution patterns and Code Reviewer skill were used as review requirements. Review was read-only for implementation. Temporary fixtures and the review artifacts below were written; consumer repositories were not accessed or changed.

## Validation Artifacts

- Independent latest focused run: **61 passed**, 1.11 seconds, in `nebula-kg-validation:f0010`, network disabled, source mounted read-only, `NEBULA_PRODUCT_ROOT=/workspace`. This covered extraction, routing, benchmark, reconciliation, portability, receipts, attribution and transcript capture tests.
- After the final dated-validator and sanitized failure-event changes, independent focused rechecks passed **9 tests** and **18 tests**, respectively. The latter verifies valid-empty repair, bounded failure metadata, dated inventory integration and typed-runner reuse.
- Independent real extractor evidence: `artifacts/test-results/independent-extractors/`. C# compiled with zero warnings/errors; eight real TypeScript/C# valid-empty, function, syntax-error and missing-file cases passed. Current `Program.cs` and `extract.js` hashes match that tested snapshot. This is parser smoke evidence, not a claim of complete language-semantic coverage.
- Replayed emitted file and feature continuation commands successfully. Durable outputs: `artifacts/test-results/independent-followup-file.json` and `independent-followup-feature.json`.
- `artifacts/test-results/independent-diff-impact.json` identifies `capability:compiled-kg-projection` and `capability:kg-reliability-and-efficient-retrieval`. Independent risk artifacts score these **6/elevated** and **2/routine**, respectively.
- Tracker validator: zero errors and warnings. New helper quality-check commands completed; these are supplementary checks, not proof of behavior.
- Final full-suite and coverage artifacts: `artifacts/test-results/final-reviewed-suite.log`, `artifacts/coverage/framework.json`, `framework.xml` and `changed-lines.json`. The completed final run after the failure-event change has **796 passed, two skipped**, exit zero, in 151.71 seconds. The failure-event change also independently passes the focused recheck above.

## Severity-Ranked Findings

No outstanding severity-ranked finding. **CR-01 is resolved:** coverage now includes the module `agents → product-manager → scripts → validate-feature-evidence.py`; its new enforcement has **23/24** changed statements covered. The real dated-boundary fixture verifies explicit root selection, SCM provenance, forged inventory rejection, historical policy preservation, invalid-base error handling and excluded-feature rejection. Independent inspection of `measure-changed.py` confirms that missing changed production modules count as uncovered rather than disappearing from the denominator.

Earlier concrete findings were addressed: stale/partial extraction, valid empty files, full-bound sidecars, transactional publication, unsafe paths, missing routing coverage, executable continuations, reconciliation range/root trust, feature discoverability, forged reuse receipts, dependency membership, session aggregation, benchmark assertions, locked CI dependency installation and sanitized extraction-failure events.

## Non-Blocking Recommendations With Owner/Follow-up

- [low] Preserve the explicit limitation that trusted reuse survives only within one process. The stable repeated-run fixture demonstrates one avoided subprocess; normal separately launched gate commands have no measured reuse. Do not convert that fixture into a claim of observed workflow or token savings. — owner: Product Manager; follow-up: deferred-no-followup
- [low] Keep economics inconclusive until comparable model usage, maintenance/repair cost and observed later reuse are measured. Synthetic byte reductions are useful evidence about response size. — owner: Product Manager; follow-up: deferred-no-followup

## Vertical-Slice Completeness

The local slice connects authored graph data, extraction receipts, bounded CLI/MCP queries, raw-source verification, reconciliation, typed runner and durable audit artifacts. There is no new application HTTP/API/UI slice. Consumer adoption and a paid model pilot are separate work. Conservative unknown states remain explicit; receipts cannot authorize a human checkpoint or final validation.

## AC / Test Adequacy

| Story | Review assessment |
|---|---|
| S0001 | Required parser failures, empty success, stale/partial generations, cache identity, membership and sidecar handling implemented. Real parser smoke evidence and Python publication tests reviewed. |
| S0002 | Explicit bounded views preserve legacy defaults; file and feature follow-up commands replay successfully. CLI/MCP builders share routing semantics; incomplete discovery is not a trustworthy negative. |
| S0003 | Specs, regenerated prompts and role guidance use query-first/shard-only authoring; G0 captures routing and a pre-build snapshot. Raw artifacts and explicit approval remain authoritative. |
| S0004 | Current WORKTREE inventory is anchored to the run base; rename/deletion/exemption and discoverability checks exist. The dated integration and its negative cases pass and are included in coverage. |
| S0005 | Run identity, closed windows, session aggregation/deduplication, unknown attribution, source/mode metadata and null unsupported economics implemented. An observed terminal gate join is not fabricated. |
| S0006 | Disk ledger is audit-only; successful process-local receipts require matching inputs/outputs/run/stage. Membership changes force execution. The third stable typed-runner request reuses; final validation/approval remains ineligible. |
| S0007 | Independently checked all seven expected file sets against raw fixture source. Reviewed definition/range/dependency, authorization order, duplicate identity and mixed-language assertions. All seven tasks pass; stale/unmapped cases require fallback. Economics remains inconclusive. |
| S0008 | Nested mixed-language bindings, explicit root, missing tooling, CLI fallback, locked pnpm installation, compatibility and rollback guidance reviewed. No consumer adoption is claimed. |

The fixture benchmark is deliberately small. It cannot establish application-level requirement correctness for arbitrary products or net model-token savings. Caller-visible file hashes are retained. Compact output is smaller in aggregate across mapped tasks; the mixed-language extension and unmapped task are explicit individual byte exceptions, not suppressed observations.

## Architecture Compliance

Correctness, dependency boundaries, responsibility separation, test adequacy, error handling, performance, readability, AC mapping and over/under-engineering were checked. The implementation remains deterministic local tooling; the small shared helpers avoid parallel implementations of routing/publication contracts. Source authority and future-policy gating are preserved.

Both affected nodes have hotspot rank at most five and bus-factor flags. This independent review and the separate Security review provide additional reviewer evidence. Explicit primary-owner acknowledgement remains pending before any PR approval/merge; none is invented here. G4 remains a user checkpoint.

## Coverage Verification

Final raw whole-framework statement coverage is **15761/21062 = 74.831%**; it is not the changed-code percentage and no whole-repository 80% claim is made. The final run records **897/1111 = 80.738%** changed-statement coverage, including the dated validator. No changed production module is missing from collection. I independently inspected the raw file-level data and reran the durable calculator in the read-only container against frozen SCM base `840e724b72fdbaf8157dacfee579488252e1a193`; the result exactly matches the saved summary and passes the 80% floor. The full-run artifact and coverage summary must be refreshed after any subsequent implementation mutation.

## Result

**APPROVED WITH RECOMMENDATIONS** for the reviewed local implementation, with the two non-blocking recommendations above. CR-01 is resolved and the final regression/coverage evidence passes. Separate Security review and explicit G4 user approval remain independently owned; this code review does not grant those approvals.
