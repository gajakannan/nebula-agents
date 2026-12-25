# F0011 — Getting started

## Current state

Planning documents and eight unstarted stories exist. `kg_explore` is a proposed interface and has not been implemented. Review [PRD.md](PRD.md), [engineering-plan.md](engineering-plan.md) and [STATUS.md](STATUS.md) before activation.

## Prerequisites and ownership

Use the nebula-agents checkout as both selected product and framework while dogfooding. The creation session found an ambient `NEBULA_PRODUCT_ROOT` naming insurance-brain; do not inherit that redirect. Set the variable per command or pass an explicit product root. Do not globally change the shell profile. A consumer's data and policies remain consumer-owned.

Read the current feature registry, roadmap, [KG contract](../../../agents/docs/KNOWLEDGE-GRAPH.md), [ADR-010](../../architecture/decisions/ADR-010-kg-reliability-and-bounded-retrieval.md) and F0010 before architecture. Python 3 and the existing toolchain dependencies are sufficient for planning checks; this feature does not introduce installation steps, services or environment secrets.

## Planning sequence

1. Review Phase A requirements and the original handoff disposition; record explicit approval through the current plan workflow.
2. Begin Phase B from persisted requirements. Define the exploration/applicability/legacy-evidence contracts and review matrix; resolve the schema and numeric limits before build approval. Include combined task scope/source selection, ambiguous ownership, authored-reference freshness independent of extraction, and proof of indexed range trust during failed-refresh fallback.
3. At feature activation capture current scope and baseline evidence; existing stale extraction must not be treated as fresh. Regenerate only as required by the active lifecycle with supported tools available.
4. Implement the local opt-in slice, then evaluate it against F0010. Freeze and report feature-first and known-source task cohorts separately; include all searches and reads needed after a feature-only route list. Future compiler, storage and federation work follows the entry gates in the engineering plan.

## Verification commands

Run from the nebula-agents repository root; replace the absolute product root if the checkout moves.

```bash
NEBULA_PRODUCT_ROOT=/home/gajap/uSandbox/repos/nebula/nebula-agents python3 scripts/kg/compile.py
python3 agents/product-manager/scripts/validate-stories.py --product-root /home/gajap/uSandbox/repos/nebula/nebula-agents --strict-warnings planning-mds/features/F0011-engineering-intelligence-and-context-retrieval
python3 agents/product-manager/scripts/generate-story-index.py --product-root /home/gajap/uSandbox/repos/nebula/nebula-agents planning-mds/features
python3 agents/product-manager/scripts/validate-trackers.py --product-root /home/gajap/uSandbox/repos/nebula/nebula-agents --skip-feature-evidence
NEBULA_PRODUCT_ROOT=/home/gajap/uSandbox/repos/nebula/nebula-agents python3 scripts/kg/validate.py --write-coverage-report
NEBULA_PRODUCT_ROOT=/home/gajap/uSandbox/repos/nebula/nebula-agents python3 scripts/kg/validate.py --check-drift
NEBULA_PRODUCT_ROOT=/home/gajap/uSandbox/repos/nebula/nebula-agents python3 scripts/kg/validate.py --check-reproducible
NEBULA_PRODUCT_ROOT=/home/gajap/uSandbox/repos/nebula/nebula-agents python3 scripts/kg/validate.py
```

Author the feature shard and documents, then regenerate projections/trackers; never edit generated tables or YAML. Phase A uses base-run planning evidence only, not a feature-completion package or `latest-run.json`. Paid trials, remote source storage, runtime SpannerCG evaluation and downstream repository changes are separate decisions.
