# Deployability Check — F0011 / 2026-12-25-6a332607

## Runtime / Deployment Config Changes

The `kg-reproducibility` workflow gains one step, `validate.py --check-extraction-inputs`. It installs nothing and needs no node or dotnet. No service or container changes.

## Migrations / Rollback

No database or format migration. The committed index was regenerated because the extractor changed. To roll back a checkout, run `explore.py --disable` and optionally delete `.kg-state/explore/`; rehearsed in artifacts/s0008/rehearsal.json.

## Env / Config Contract

Opt-in is `.kg-state/explore/config.json`, off when missing or unreadable. `NEBULA_PRODUCT_ROOT` behaves as before, and `--product-root` selects another product explicitly. No credential or global MCP setting is added.

## Manifest Boolean Cross-Check

runtime_bearing=false: local tooling only. frontend_in_scope=false. deployment_config_changed=true: a CI workflow changed. security_sensitive_scope=true: this is the first graph tool to return source text.

## Build / Start / Smoke Results

A fresh CLI process and a restarted MCP server both honor the setting. Refresh works in clones of all three repositories.

## Runtime Warnings

A cold refresh takes up to 20 s on insurance-crm. Consumers should copy the schema and regenerate before opting in.

## Result

PASS
