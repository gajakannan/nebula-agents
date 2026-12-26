# Test Plan — F0011 / 2026-12-25-6a332607

## Scope

Reference discovery, verified source reads, index refresh and reuse, packet composition and limits, both transports, opt-in, follow-up correlation, accepted-task scoring and rollback.

## Test Levels

Unit and contract tests run on a synthetic product with hand-written answers. Integration tests run the real CLI, MCP server and extractors as processes. Offline scoring runs the frozen S0001 cases on clones pinned to exact revisions.

## Developer-vs-QE Test Ownership

The implementer wrote these tests and the S0001 answer key. An independent Quality Engineer still has to review both.

## Test Data / Fixtures

`scripts/kg/tests/fixtures/explore/` and the frozen `artifacts/s0001/` protocol, tasks, answer key and hidden tests.

## Happy / Edge / Error / Auth / Accessibility / Regression Cases

Happy: scope, symbol, path and combined requests. Edge: Unicode, CRLF, empty files, long lines, name collisions, every budget step. Error: drift, timeout, crash, failed parse, missing extractor, damaged cache. Authorization: traversal, symlinks, ignored and denylisted files, wrong product, disabled mode. Regression: full graph and framework suites. Accessibility does not apply; there is no UI.

## Risks And Mitigations

Economics cannot be tested without authorized trials, so results stay inconclusive. The answer key and code share an author, so independent review is required at G3.
