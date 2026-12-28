# Knowledge Graph Reconciliation — F0011 / 2026-12-25-6a332607

Gate: G7. Owner: Architect. Date: 2026-12-27.

## Binding Delta

At G7 no new binding was needed. During G8 the tracker validator changed, so it and its test were bound to `capability:kg-reliability-and-efficient-retrieval` in `f0010-planning.yaml`, next to the evidence validator. The build had added `kg-source/bindings/f0011-exploration.yaml`, which binds `capability:governed-context-exploration` to its six modules, its schema and its tests.

`reconcile.py` compared `c7f876b94213583a53c2a991577bb043481baaca` with the working tree (`artifacts/kg-reconciliation.json`):

- 36 changed source files, all bound; no exemption used.
- Planning recall 10 of 12: the graph slice saved before the build named every existing file the build modified. It did not name the tracker validator and its test, changed at G8.
- `scripts/kg/` files are also bound to `capability:compiled-kg-projection` through its folder pattern. The overlap existed before F0011.

## Canonical Nodes

No node was added, renamed or removed at this gate. F0011 uses `capability:governed-context-exploration` and `adr:011-governed-source-backed-exploration`, both added earlier. There are no orphan nodes.

## Validator Results

| Check | Result |
|-------|--------|
| `compile.py` | Pass; no projection change |
| Regenerate and check symbols and decisions | Pass; 2959 symbols, up from 2,573 before the feature |
| `--check-drift` | Pass |
| `--check-orphans` | Pass |
| `--write-coverage-report` | Not run; the spec forbids it at G7 |

## Handoff to Closeout

G8 regenerates the coverage report after the archive move. Every F0011 binding points to code, tests or `planning-mds/schemas/`, so the move breaks none. The feature shard still says "Planned" and "Not implemented"; G8 corrects it.

## Result

PASS
