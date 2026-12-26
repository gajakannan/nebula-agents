# Knowledge graph tooling adoption

Package: F0010 / 2026-12-05; routing and extraction contract v1; action policy 2026-12-05.

Consumer owner records the selected framework commit, previous compatible commit, product root, authored shard snapshot,
tool/schema digests, required language dependencies, smoke results, benchmark verdict and rollback result in a committed
document that its `kg-source` binds, and links that document from its adoption PR. A PR description alone is not a record.
No consumer is upgraded by the framework release. Retain committed symbols and existing product-owned node IDs and policies.
Ownership rules for seeded tooling (product-owned copy, marked patches, what may go upstream) are in the nebula-agents
`CONSUMER-CONTRACT.md` §2, "Seeded tooling ownership".

1. Pin the reviewed framework revision in a consumer-owned change. Copy the complete `scripts/kg/` tooling package,
   `planning-mds/schemas/kg-routing-v1.schema.json` and the matching source schemas; merge product customization explicitly.
   Upgrade action specs, renderer, validators and published policy together. Keep historical bundles unchanged.
2. Python-only products need Python 3.12+, PyYAML and jsonschema. TypeScript products additionally install the locked
   `scripts/kg/ts-symbols/pnpm-lock.yaml` dependencies with Node 22+ and pnpm (`pnpm install --frozen-lockfile`). C# needs .NET SDK 10 and the declared Roslyn package;
   `symbols.py` ignores a prebuilt `csharp-symbols/bin/Release` DLL older than its sources and rebuilds it.
   Use the product's own bindings and compilation roots. Missing required tooling blocks generation even with a warm cache.
3. Run `portable.py --product-root <absolute-root>`, compile authoritative shards, regenerate symbols, then validate
   `--check-symbols`, `--check-reproducible` and `--check-drift`. Verify fresh-process routing for an existing module,
   authorization dependency, duplicate name, stale path and unmapped feature. Run the offline benchmark; economic
   conclusions remain inconclusive without attributable controlled model trials and measured maintenance/reuse.
4. Launch CLI from product, framework and workspace directories using the same explicit `NEBULA_PRODUCT_ROOT`.
   Verify MCP parity if transport is available; `portable.py --mcp-unavailable` prints the equivalent bounded CLI command.
   Do not edit global MCP configuration as part of adoption.
5. Compact view remains opt-in. Promoting a consumer workflow requires passing accuracy evidence and an explicit PM
   decision accepting measured or inconclusive economics. Record that decision; usage counts alone cannot justify it.

6. Optional `kg_explore` (F0011) stays off until a checkout runs `explore.py --enable`. Before enabling it, copy
   `planning-mds/schemas/kg-explore-v1.schema.json`, confirm `.kg-state/` is ignored by Git, regenerate the index once,
   and add `validate.py --check-extraction-inputs` to CI. Then rehearse `--enable`, one scoped request, an MCP server
   restart, `--status` and `--disable`. Enabling it is a product-owned decision, and no saving is claimed for it.

Rollback: restore the previous pinned tooling/schema/policy commit in a consumer-owned change, preserve authored shards,
discard only local cache entries from the failed version, and regenerate using the previous compatible package. Restore
the prior tracked symbol/sidecar/manifest generation together if generation cannot run. Keep it explicitly stale until
successful regeneration and verification. Re-run the same smoke commands in a fresh process and record hashes/results.
An interrupted publication is recovered by `symbols.py` under its lock; never mark a partial or failed migration complete.

Audit fields: owner, reviewer/date, previous/new revision, product root, source/output/tool/schema hashes, dependencies,
smoke artifact references, benchmark verdict, economics decision, rollback command/result and unresolved follow-ups.
