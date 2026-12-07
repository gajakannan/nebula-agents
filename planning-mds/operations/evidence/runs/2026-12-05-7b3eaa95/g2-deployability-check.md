# Deployability Check — F0010 / 2026-12-05-7b3eaa95

## Runtime / Deployment Config Changes

Added docker/kg-validation/Dockerfile (Python 3.12, Node 22, .NET SDK 10; non-root runner) and coverage.ini for subprocess-aware coverage. CI adds real mixed extractor tests and offline benchmark. TypeScript uses frozen pnpm workspace overrides for patched minimatch/brace-expansion and explicitly requires Node >=22. No product runtime deployment is required.

## Migrations / Rollback

No database migration. Legacy extraction caches are invalidated by identity, not trusted as valid empty output. Consumer adoption/rollback is explicitly documented in agents/templates/kg-adoption-template.md and scaffolded operations/KG-ADOPTION.md; consumer owners restore compatible package/schema/policy and regenerate from authoritative shards. Tracked symbols stay committed. Interrupted generation recovers under a lock and cannot validate as current.

## Env / Config Contract

NEBULA_PRODUCT_ROOT selects the product for shared tooling; explicit validator root scopes library calls and overrides ambient context. Run driver propagates NEBULA_RUN_ID, FEATURE_ID, ACTION and GATE. Existing MODE remains optional. No credential or global MCP configuration is added. Missing MCP transport uses the documented equivalent bounded CLI.

## Manifest Boolean Cross-Check

runtime_bearing=false, frontend_in_scope=false, deployment_config_changed=true and security_sensitive_scope=true describe framework tooling, Docker/CI and path/privacy security changes. Required DevOps and Security roles are populated separately from implementation approval.

## Build / Start / Smoke Results

Mixed image build passed (artifacts/test-results/build-validation.log). Actual C# Release build passed with zero warnings/errors (artifacts/test-results/csharp-build.log). Real TypeScript/C# empty/function/missing/syntax receipt cases run in the full suite with KG_REQUIRE_REAL_EXTRACTORS=1; actual full symbol extraction passed (artifacts/test-results/symbols-generate.log). Fresh-process portable CLI tests cover product/framework/workspace launch contexts. The independent parser evidence is under artifacts/test-results/independent-extractors/.

## Runtime Warnings

No HTTP service is introduced. Security scans and their exact coverage/triage are reported by the independent Security reviewer. Model economics remain inconclusive. Process-memory reuse cannot skip compile after a fresh CLI restart.

## Result

PASS
