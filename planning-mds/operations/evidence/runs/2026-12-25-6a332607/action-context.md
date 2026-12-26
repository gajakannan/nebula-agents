# Action Context

> Seeded by init-run.py. Fill the judgment sections before the first gate.

## Run Identity

- **NEBULA_PRODUCT_ROOT:** /home/gajap/uSandbox/repos/nebula/nebula-agents
- **action:** feature
- **contract_effective_date:** 2026-12-05
- **contract_version:** 2026-12-05
- **feature_id:** F0011
- **feature_index_root:** /home/gajap/uSandbox/repos/nebula/nebula-agents/planning-mds/operations/evidence/features/F0011-engineering-intelligence-and-context-retrieval
- **feature_slug:** engineering-intelligence-and-context-retrieval
- **mode:** clean
- **product_root:** /home/gajap/uSandbox/repos/nebula/nebula-agents
- **run_folder:** /home/gajap/uSandbox/repos/nebula/nebula-agents/planning-mds/operations/evidence/runs/2026-12-25-6a332607
- **run_id:** 2026-12-25-6a332607

## Inputs

- Approved PRD, eight stories, feature assembly plan, ADR-010, ADR-011, `contracts/kg-explore-v1.schema.json`
- Base revision `c7f876b94213583a53c2a991577bb043481baaca`
- Operator instruction 2026-12-25: create the feature branch and start with S0001

## Assumptions

- The shell's ambient `NEBULA_PRODUCT_ROOT` names insurance-brain; every command in this run overrides it with nebula-agents.
- Paid or cloud model trials are not authorized.

## Scope Boundaries

- F0011 only. Consumer repositories are read for source facts and cloned to scratch; they are not modified.
- S0002 and S0003 do not start until the S0001 protocol is frozen (S0001 AC12).

## Lifecycle Stage

- feature run initialized
