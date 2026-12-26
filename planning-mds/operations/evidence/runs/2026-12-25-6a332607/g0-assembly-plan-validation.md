# F0011 G0 Assembly Plan Validation

Reviewer: Claude Code / Architect role
Date: 2026-12-25
Result: PASS

This is the Architect role's validation inside the feature action. It is not an independent review; those happen at G3.

## Scope and approved requirements

Requirements (run `2026-12-25-d97a13d5`) and architecture (run `2026-12-25-4457a941`) are approved. The plan covers all eight stories. S0005 stays conditional on the S0007 pilot.

## Plan checked against the tree at c7f876b

- None of the planned new files exists. Every planned existing-file change resolves to a real file.
- Plan step 0 is already met: the committed index was regenerated in #110, and `validate.py` passes with no stale-extraction finding.
- CI runs Python 3.11, 3.12 and 3.14. This host has 3.14 only.

## Amendment

`scripts/kg/evaluation_protocol.py` and its test are added to the plan's file table. S0001's interaction contract requires an offline command that saves a versioned protocol, verifies its hash on reload and rejects invalid input without replacing prior evidence. The approved table assigned S0001 no code file. No contract, schema or limit changes.

## Role split

Backend builds the tooling, QE owns fixtures and test evidence, DevOps owns the CI check and preflight, and Code, Security, QE, DevOps and Architect reviews are required for every story as recorded in STATUS.md.

## Knowledge-Graph Binding Plan

Unchanged from the assembly plan: new `scripts/kg` modules bind to `capability:governed-context-exploration` at G7. Until then the existing `scripts/kg/*.py` glob covers them, so each new module makes the committed symbol index stale and the index is regenerated with the change.

## Integration checkpoints

S0001's protocol freeze blocks S0002 and S0003. The remaining checkpoints are the plan's build-order exit column.
