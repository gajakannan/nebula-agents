# Test Plan — F0010 / 2026-12-05-7b3eaa95

## Scope

Verify extraction completeness, cache identity and recoverable publication; bounded useful CLI/MCP routing; authored-shard workflow consistency; actual changed-path reconciliation; identified/windowed/deduplicated usage; conservative compile reuse; independent source-grounded benchmark; portable adoption and rollback.

## Test Levels

Developer unit regressions cover failure/valid-empty, binding moves, cold/warm caches, malicious recovery markers, symlinked source/output/telemetry paths, UTF-8/item bounds, stale routes, reconciliation forgery, migration exclusions, resumed/child usage and untrusted receipt ledgers. QE integration uses the real Python/TypeScript/C# parsers, typed runner subprocesses, actual temporary Git repositories and fresh CLI launch contexts. Existing framework/PM/lifecycle suites guard compatibility.

## Developer-vs-QE Test Ownership

Backend owns targeted regression fixtures; Quality Engineer owns the full container suite, coverage review, independent task expectations and reconciliation evidence. Code Reviewer and Security independently audit the result. DevOps owns mixed-toolchain image and CI/adoption verification.

## Test Data / Fixtures

Versioned value-benchmark fixture has independently authored expected files, exact AST authorization/implementation definitions, dependency direction, ranges and duplicate identities; TypeScript/C# declarations complement the real parser contract suite. Stale and unmapped cases explicitly fall back to scoped source discovery. No provider model call is required.

## Happy / Edge / Error / Auth / Accessibility / Regression Cases

Happy: real parse, valid empty parse, current range, successful same-process repeated generation. Error: unavailable tool, syntax error, missing receipt, malformed record, interrupted publication, source/binding/tool/membership changes. Auth: endpoint checks authorization before save and guard denies a different owner; mutation bypass fails the benchmark. Security: source/output/log/default telemetry escape attempts, forged receipt, bounded malformed diagnostics. No graphical interface is added; accessibility UI testing is not applicable.

## Risks And Mitigations

Filesystem concurrency is bounded by publication lock and manifest verification. Unknown/partial extraction never becomes coverage proof. Historical policy bundles and current-run frozen specs remain unchanged. Model economics and default-CLI reuse savings remain unmeasured and inconclusive. Keep legacy view default and consumer adoption explicit.
