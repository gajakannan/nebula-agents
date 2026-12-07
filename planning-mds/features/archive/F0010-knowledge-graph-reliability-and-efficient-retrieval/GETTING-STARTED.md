# F0010 getting started

## Start here

Read PRD.md, the story for your slice, feature-assembly-plan.md and accepted ADR-010. Requirements and architecture were approved on 2026-12-05; implementation and QA have passed; G4 user approval was recorded 2026-12-06; feature closeout is authorized. Framework product root is this repository itself; always pass its absolute path to generic action scripts.

## Prerequisites

Python with the repository's PyYAML/jsonschema/test dependencies; Node and the ts-morph extractor dependencies for TypeScript fixtures; .NET SDK for Roslyn fixtures. Missing required extractors are failures to fix, not successful empty coverage. Install dependencies through the declared project manifests during implementation; this planning change installs nothing.

## Planning verification from the repository root

```sh
python3 scripts/kg/shard_validate.py
python3 scripts/kg/compile.py --check
python3 scripts/kg/validate.py --check-reproducible
python3 agents/product-manager/scripts/validate-stories.py --product-root "$PWD" planning-mds/features/archive/F0010-knowledge-graph-reliability-and-efficient-retrieval --strict-warnings
python3 agents/product-manager/scripts/validate-trackers.py --product-root "$PWD" --skip-feature-evidence
python3 scripts/kg/validate.py
```

The approved-design compact query flags, reconciliation helper, and benchmark harness in the assembly plan are future interfaces. Do not interpret their examples as executable existing tools. Existing lookup/hint/blast remain available.

## Implementation verification

Run slice-specific tests in the assembly plan, then active action/prompt/schema compatibility checks. The benchmark must run on pinned fixture snapshots. Record raw outputs under the new feature run's durable artifacts; use explicit product/run identifiers and keep secrets/source bodies out of telemetry. No paid model call is required by default.

## Consumer rollout

Publish the framework revision first. Review each consumer's patches and language requirements, regenerate using its authoritative shards, verify compact/legacy retrieval and rollback, then advance its pin in a separate consumer-owned change. Workspace MCP installation is an explicit optional task, never a hidden prerequisite for CLI use.

## Implementation commands (F0010)

Pin `NEBULA_PRODUCT_ROOT` to the intended absolute product root before invoking shared tooling. Start with `python3 scripts/kg/lookup.py F0010 --view routing`, or `hint.py <file> --view routing`. File hashes and complete line ranges require a matching extraction manifest; verify raw source and use scoped `rg` on partial routes. `--output .kg-state/exports/context.json` explicitly exports larger results.

Use `python3 scripts/kg/portable.py --product-root <absolute-root> --mcp-unavailable` for required-language diagnostics and the bounded CLI fallback. TypeScript requires Node>=22 and the locked pnpm workspace configuration; C# requires .NET SDK10. `symbols.py --force` regenerates all required languages; valid-empty sidecars remain explicit files.

Run `python3 scripts/kg/benchmark.py` for the fixed offline accuracy/byte comparison. Net token economics remain inconclusive without attributed model usage, maintenance/repair and observed reuse. The disk compile ledger is audit-only; trusted reuse is same-process/run/stage only, with normal separate CLI invocations claiming no observed reuse saving.

The implementation evidence is `planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/`. This open run uses its frozen starting policy; future runs use the published 2026-12-05 policy. Consumer adoption and rollback require consumer-owned review and are documented in `agents/templates/kg-adoption-template.md`.
