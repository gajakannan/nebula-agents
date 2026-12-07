# F0010 implementation report — Knowledge Graph Reliability and Efficient Retrieval

## Run Summary

Implemented on branch `feature/F0010-kg-reliability-and-efficient-retrieval` in nebula-agents. Source changes, generated prompts/graph, tests and review evidence are present locally. No commit, push, consumer pin update or global MCP change is part of this run.

Extraction now requires successful required parsers and complete file receipts, distinguishes valid empty from failure, invalidates caches on bindings/tooling/compilation inputs, and publishes symbols plus sidecar with recoverable locking and freshness verification. Routing gives concrete paths and current ranges at the initial view, enforces actual UTF-8/item limits, preserves completeness/omissions and executable continuations, and shares builders across CLI/MCP. Scoped source search and raw contracts remain authoritative.

Active planning/feature prompts and roles use queries and authored shards. Dated reconciliation independently verifies actual changed source against bindings/dispositions, run SCM base/current worktree and discoverable feature mapping. Usage records propagate run/source/mode context, deduplicate identified multi-session turns inside the run window and keep unknown cost null. Generation reuse trusts only successful process-local observations with complete fingerprints; mutable disk PASS records never authorize it. Portability diagnostics, mixed toolchain CI, patched locked dependencies and adoption/rollback guidance are included.

## Status

Implementation, QA and all gates G0–G8 are complete. Code review is approved with two accepted low recommendations; Security review passed. User implementation approval is recorded at G4. G5 signoff, G6 candidate checks, G7 Architect reconciliation and G8 PM closeout all passed. Feature is archived at planning-mds/features/archive/F0010-knowledge-graph-reliability-and-efficient-retrieval. The feature-completion manifest and latest-run pointer are approved; final evidence, tracker and graph validations passed. This already-open run uses its frozen 2026-07-11 action specs; future runs use published policy2026-12-05. Earlier history bundles are unchanged.

## Evidence Index

- test-execution-report.md and artifacts/test-results/framework-all.xml: full regression outcome.
- coverage-report.md, artifacts/coverage/changed-lines.json and measure-changed.py: every changed production module, missing collection counted uncovered, frozen SCM base.
- code-review-report.md and security-review-report.md: independent review and actual scan triage.
- deployability-check.md: container/build/CI and rollback evidence.
- artifacts/test-results/kg-benchmark.json: seven independent source-grounded tasks and explicit economics verdict.
- token-usage.json: actual attempted capture; unknown attribution yields null usage rather than zero cost.
- artifacts/kg-reconciliation.json and artifacts/pre-build-graph.json: current touched paths and actual G0 snapshot provenance.
- artifacts/action-spec-snapshot/: original contract for this run. commands.log and lifecycle-gates.log retain real command/gate results, including failed iterations.

## Validation Summary

Final mixed Python/Node/.NET container suite:796 passed,2 justified skips,0 failed. Required real TypeScript/C# parser tests passed. Six lifecycle checks passed. Changed production Python coverage:897/1111=80.74%, including dated enforcement; the whole collected framework percentage is separately reported. Graph integrity/reproducibility and current touched-source reconciliation pass. Four security scan classes have durable raw artifacts; independent report records exact findings and dispositions.

The seven fixed tasks retain expected relevant files and enforce source-grounded definitions, authorization guards/order, dependency calls, ranges and collision identities. Mapped-suite serialized routing totals4209bytes versus5428legacy bytes. This is a byte result, not token savings. Extension is1001vs903bytes and unmapped320vs171bytes; retaining explicit hashes and incomplete-state metadata has measurable overhead. Stale/unmapped tasks require scoped fallback.

Token economics remain **inconclusive**. This run has no identified model turns; its unknown token categories are null. Mapping authoring/maintenance/repair and observed later reuse are not measured. A stable repeated in-process typed-runner fixture avoids one compile; separately launched normal CLI operations have no claimed reuse saving. No dollar, defect-reduction or general model-accuracy result is inferred from these tests.

## Open Follow-ups

User G4 implementation approval is recorded; all eight stories have complete signoff evidence. Primary-owner acknowledgement is still required before any future PR approval/merge under the reviewer hotspot/bus-factor policy. Consumer adoption and measured paired model trials are separate work; keep compact view opt-in for consumers until they accept its measured or inconclusive economics. No blocking implementation defect is being waived.

## Approved closeout

All gates G0–G8 completed with passing actual execution results. User approval is retained in artifacts/implementation-approval.json. PM archived all eight Done stories and regenerated trackers/graph. The approved pointer is planning-mds/operations/evidence/features/F0010-knowledge-graph-reliability-and-efficient-retrieval/latest-run.json. No implementation source changed during this approved closeout.

Archived retrieval smoke passed: the default response is16382UTF-8bytes and explicitly partial; expanded routing also preserves partial index/range completeness, and its source references resolve into the archived F0010 folder. These states require raw-source verification rather than implying a trustworthy negative. See artifacts/archived-routing-bounded.json and archived-routing-expanded.json for actual responses.
