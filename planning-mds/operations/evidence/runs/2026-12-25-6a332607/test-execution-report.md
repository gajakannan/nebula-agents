# Test Execution Report — F0011 / 2026-12-25-6a332607

## Commands Executed

Graph suite in three parallel shards, framework suite, lifecycle gates, story and tracker validation, reproducibility, drift and extraction-input checks, all on Python 3.14. The graph suite also ran on Python 3.12 in the validation container without network access.

## Pass/Fail Counts

| Lane | Pass | Fail | Skip |
|---|---:|---:|---:|
| Graph suite, Python 3.14 | 550 | 0 | 1 |
| Graph suite, Python 3.12 container | 550 | 0 | 1 |
| Framework suite | 581 | 0 | 1 |
| Lifecycle gates | 6 | 0 | 0 |
| Frozen reference answers (S0002) | 12 | 0 | 0 |
| Frozen cases and tasks through the CLI (S0004) | 30 | 0 | 0 |
| Opt-in rehearsal (S0008) | 12 | 0 | 0 |
| Dynamic security probes | 23 | 0 | 0 |

## Skipped Tests And Rationale

Both skips predate F0011: `test_kg_hint_parity` finds no matching fixture path, and one prompt test excludes the shared contract file because it is not an action.

## Raw Test Artifact Paths

artifacts/test-results/g2-host1.txt; g2-host2.txt; g2-host3.txt; g2-agents.txt; g2-gates.txt; g2-checks.txt; py312-shards.txt; artifacts/s0002/reference-scores.json; artifacts/s0003/refresh-all-symbols.jsonl; artifacts/s0004/explore-scores.json; artifacts/s0008/rehearsal.json; artifacts/security/dast.json.

## Failed / Retried Command History

- On Python 3.12, `test_kg_workstate_init_decision_dump_roundtrip` failed because the container mounted the repository read-only. It passed there with a writable temporary `.kg-state`, and on the host.
- The first S0004 scoring runs failed on scorer assumptions: a routed file the graph does not list, a third valid decision reason, and extra related decisions. The scorer now records these; product code did not change for them.

- The first dynamic security run found that a JSON message that is not an object ended the MCP server for every tool. The defect predates F0011. It is fixed, with seven regression cases. Three other probes expected an error where the tool correctly returns `partial` without source; those probes were corrected.
- The S0004 scoring and S0008 rehearsal ran before that MCP fix. The scoring uses the CLI only, and the fix does not change valid MCP messages.

- After G2, a trial adoption in insurance-crm and insurance-brain showed that four tests depend on files or features that exist only in nebula-agents. The protocol is now a test fixture, checked against the frozen copy here, and the other framework-only checks skip in a product. This adds one test: 551 passed, 1 skipped.

## AC Coverage Result

S0001–S0004 and S0006 criteria have passing automated evidence. S0007 AC02, AC03, AC05 and AC06 are tested offline; AC01, AC04, AC07 and AC10 need trials and are not run. S0008 AC01 is rehearsed; AC03 needs an operator decision. S0005 is not started.

## Result

PASS
