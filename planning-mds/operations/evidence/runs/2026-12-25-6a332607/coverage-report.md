# Coverage Report — F0011 / 2026-12-25-6a332607

## Coverage Target And Actual Per Layer

| Scope | Target | Actual | Source |
|---|---:|---:|---|
| Every changed production Python statement | 80% | 1579/1614 = 97.83% | artifacts/coverage/changed-lines.json |

## Raw Artifact Paths

artifacts/coverage/changed-lines.json; artifacts/test-results/py312-shards.txt.

## Feature-Scoped Notes

Measured on Python 3.12 in the validation container against base `c7f876b`, including code that runs in subprocesses. Tests are excluded, and a changed file with no coverage data counts as uncovered. Four shards of the full graph suite were combined from one working tree.

| File | Covered |
|---|---:|
| `scripts/kg/benchmark.py` | 89/89 |
| `scripts/kg/evaluation_protocol.py` | 163/165 |
| `scripts/kg/exploration_events.py` | 176/180 |
| `scripts/kg/explore.py` | 417/429 |
| `scripts/kg/extraction_contract.py` | 45/47 |
| `scripts/kg/index_cache.py` | 219/228 |
| `scripts/kg/kg_common.py` | 13/13 |
| `scripts/kg/mcp_server.py` | 15/15 |
| `scripts/kg/references.py` | 250/256 |
| `scripts/kg/shard_validate.py` | 15/15 |
| `scripts/kg/source_snippets.py` | 126/126 |
| `scripts/kg/symbols.py` | 37/37 |
| `scripts/kg/validate.py` | 14/14 |

## Waiver Block

None.

## Result

PASS
