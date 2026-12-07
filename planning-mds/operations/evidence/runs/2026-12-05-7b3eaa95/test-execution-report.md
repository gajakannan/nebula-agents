# Test Execution Report — F0010 / 2026-12-05-7b3eaa95

## Commands Executed

The final mixed-container pytest command in commands.log is recorded with exit0 in artifacts/test-results/final-reviewed-suite.log. It requires real TypeScript/C# tools, disables network and runs as non-root. All six lifecycle gates passed in artifacts/test-results/lifecycle-final.log. Actual symbol generation, C# build, benchmark and reconciliation commands have durable output artifacts and matching commands.log records.

## Pass/Fail Counts

| Lane | Pass | Fail | Skip |
|---|---:|---:|---:|
| Full framework/KG/PM regressions | 796 | 0 | 2 |
| Lifecycle checks | 6 | 0 | 0 |
| Offline independent task accuracy | 7 | 0 | 0 |

## Skipped Tests And Rationale

scripts.kg.tests.test_mcp_server::test_kg_hint_parity has no hint-matching fixture path. Explicit routing CLI/MCP parity is separately tested. agents.scripts.tests.test_render_prompts::test_every_declared_constraint_reaches_the_committed_prompts[spec_path0] excludes shared contract metadata because it is not an action. Real TS/C# contract tests are required and passed; neither is skipped.

## Raw Test Artifact Paths

artifacts/test-results/framework-all.xml; artifacts/test-results/final-reviewed-suite.log; artifacts/test-results/lifecycle-final.log; artifacts/test-results/kg-benchmark.json; artifacts/test-results/independent-extractors/; artifacts/coverage/changed-lines.json; artifacts/kg-reconciliation.json.

## Failed / Retried Command History

Earlier full runs exposed policy-version golden/count expectations, prompt/projection regeneration, malformed output/valid-empty publication and typed-runner membership invalidation. Fixes were verified with focused regressions, then the final full run passed. Independent review found and repaired disk-receipt trust, range/root anchoring, discoverability, incomplete coverage collection, metadata, malformed diagnostics and symlink boundaries. Logs retain failed iterations; they are not current passing evidence.

## AC Coverage Result

S1 real extractors, valid empty, cold/warm identity, publication recovery and symlink tests pass. S2 initial file/range routes, actual byte/item limits, explicit incomplete states, CLI/MCP parity and executable continuation replay pass. S3 active specs/role contract audit and immutable history checks pass. S4 actual Git/graph, anchored range, rename/deletion, exemption/discoverability and historical boundary tests pass. S5 identified multi-session/window/dedup and unknown-cost tests pass. S6 stable third typed-runner invocation reuses one compile after conservative membership invalidation; new process/stage/run/inputs cannot authorize reuse. S7 seven source-grounded fixed tasks pass, including auth-bypass rejection, dependencies/ranges/collision and mixed declarations. S8 mixed toolchains, nested bindings, fresh-process roots, dependency diagnosis, bounded malformed privacy and adoption/rollback documentation pass.

The mapped fixture suite returns4209routing bytes vs5428legacy bytes. Extension is1001vs903 and unmapped320vs171: per-task overhead is explicit. The benchmark proves these fixture results only, not model implementation correctness or net savings. Actual captured run usage is unattributable (0identified turns, unknown counts remain null), so total economics is inconclusive. No default consumer rollout, dollar savings or observed normal-CLI compile savings is claimed.

## Result

PASS
