# Self Review — F0011 / 2026-12-25-6a332607

## Scope Review

Stories S0001–S0004 and S0006 are built. S0007's scoring and S0008's rollout material are built; their operator decisions are open. S0005 is not started, because only a trial result and an operator decision can trigger it. No consumer repository, global MCP setting or this checkout's opt-in setting was changed.

## Acceptance Criteria Review

- S0002: governing decisions come from authored shards on every request; missing evidence blocks.
- S0003: hashes describe exactly the returned bytes; old ranges are reused only with proof; the CI check names changed files.
- S0004: every packet is measured after encoding, and every tested budget validates against the schema.
- S0006: CLI and MCP share one entry point and return equal results; existing tools are unchanged when disabled.
- S0007: failed and blocked trials keep their cost; missing data stays null. AC01, AC04, AC07 and AC10 need trials and are not run.
- S0008: enable, restart, disable and rollback are rehearsed. The promotion decision is open.

## Implementation Risks

- The denylist matches names. A secret inside an ordinary bound source file would be returned, as any file read would.
- Source text and authored labels are untrusted data. The packet does not execute or interpret them, but a consuming agent reads them.
- A symbol request after an edit can take up to 20 s on insurance-crm, because extraction starts cold.
- A source-only request is often ambiguous where features share tooling. This is the approved behavior.
- Follow-up correlation reads Claude Code transcripts only.
- Economics are unproven.

## Defects Found And Fixed Before Review

- Nested workflow states caused 7 false blocks in insurance-crm.
- An absent path was reported as forbidden.
- A missing extractor folder was reported as a general failure.
- A product without shard schemas could end the MCP server process.
- `--product-root` validated against the ambient product's schemas.
- A malformed MCP message ended the server for every tool (existing defect, found by the dynamic scan).
- The new CI command and the unknown-`supersedes` error had no test.

## Validation Evidence

See test-execution-report.md, coverage-report.md, g2-deployability-check.md and artifacts/s0002 through artifacts/s0008. This is the implementer's own review; it is not independent evidence.
