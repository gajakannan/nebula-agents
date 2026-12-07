# Coverage Report — F0010 / 2026-12-05-7b3eaa95

## Coverage Target And Actual Per Layer

| Scope | Target | Actual | Source |
|---|---:|---:|---|
| Every changed production Python statement | 80% | 897/1111 = 80.74% | artifacts/coverage/changed-lines.json |
| Whole collected framework/PM tooling (context) | advisory baseline | 74.83% | artifacts/coverage/framework.json |

## Raw Artifact Paths

artifacts/coverage/framework.json; artifacts/coverage/framework.xml; artifacts/coverage/changed-lines.json; artifacts/coverage/measure-changed.py.

## Feature-Scoped Notes

The calculation includes ALL changed production Python files under agents/ and scripts/, including the dated feature-evidence validator. Tests are excluded from the changed-code denominator. A missing production coverage entry counts uncovered; none is missing. Diff lines compare frozen SCM base 840e724b72fdbaf8157dacfee579488252e1a193, including staged/unstaged changes and new files. Python coverage patch=subprocess measures real CLI paths. Whole collected framework coverage is separately labelled and is not represented as the feature percentage. TypeScript/C# behavior is verified through real parser and build receipts rather than Python statement coverage.

## Waiver Block

None. The required changed-code threshold passes without waiver.

## Result

PASS
