# F0010 acceptance criteria checklist

**Owner:** Product Manager; Architect verifies feasibility. **Status:** Requirements approved by the user on 2026-12-05; implementation acceptance approved by the user at G4 on 2026-12-06; technical checks and independent review passed.

- [x] [F0010-S0001](F0010-S0001-reliable-symbol-extraction-and-cache.md): all six ACs and negative cases reviewed.
- [x] [F0010-S0002](F0010-S0002-compact-routing-and-symbol-ranges.md): all six ACs and negative cases reviewed.
- [x] [F0010-S0003](F0010-S0003-planning-scope-and-retrieval-contract.md): all six ACs and negative cases reviewed.
- [x] [F0010-S0004](F0010-S0004-as-built-binding-reconciliation.md): all six ACs and negative cases reviewed.
- [x] [F0010-S0005](F0010-S0005-attributable-usage-and-cost-metrics.md): all six ACs and negative cases reviewed.
- [x] [F0010-S0006](F0010-S0006-snapshot-aware-maintenance.md): all six ACs and negative cases reviewed.
- [x] [F0010-S0007](F0010-S0007-accuracy-and-token-economics-benchmark.md): all six ACs and negative cases reviewed.
- [x] [F0010-S0008](F0010-S0008-portable-contract-rollout.md): all six ACs and negative cases reviewed.

## Cross-story release conditions

- [x] Missing extraction cannot pass as an empty successful index.
- [x] CLI/MCP compatibility and cold/warm semantic parity pass.
- [x] Compact output exposes omissions; no trusted negative is derived from incomplete coverage.
- [x] Existing surfaces, proposed future paths and as-built dispositions remain distinct.
- [x] Final post-mutation validation and human approval boundaries remain mandatory.
- [x] Independent benchmark has no critical correctness/recall regression.
- [x] Usage attribution, estimated versus measured tokens, maintenance and reuse horizon are disclosed.
- [x] Rollout manifest, consumer smoke instructions and rollback evidence exist.

Boxes were checked at G4 (2026-12-06) against the evidence in run 2026-12-05-7b3eaa95. Defects found by the post-merge review are recorded in STATUS.md under Post-merge review corrections.
