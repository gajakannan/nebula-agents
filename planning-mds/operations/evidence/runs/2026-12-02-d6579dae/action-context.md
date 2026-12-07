# F0010 action context

## Identity and request

- Product/framework root: /home/gajap/uSandbox/repos/nebula/nebula-agents
- Action: plan; phase: A+B draft; feature: F0010
- Run: 2026-12-02-d6579dae; contract: 2026-07-11
- Request: turn the reviewed KG reliability, planning/code routing and token-economics improvements into a framework feature using Product Manager and Architect roles.

## Role work and source precedence

PM authored requirements, personas, eight stories, acceptance and status. Architect authored implementation design, proposed ADR-010, routing schema/examples and mappings to existing tooling. Both roles were applied sequentially in this session. No delegated or independent review is claimed.

Existing F0006 mapping and scripts/kg/symbols.py hint established the implementation seam. capture-run-telemetry.py had no matching binding and was inspected directly, then mapped as an existing planned change surface. Raw source and role-owned shards remain authoritative over retrieval summaries. The workspace review findings are summarized portably in research-baseline.md.

## Scope and decisions

Keep the current compiled source model and committed indexes. Fix fail-open extraction/cache behavior; return compact useful paths/ranges; include existing modified nodes in planning; verify touched paths; correct run-window metrics; permit conservative same-stage generation reuse; measure economics independently; document explicit consumer rollout. Retain targeted grep, CLI fallback, G7/G8 ordering, final fresh validation and human approvals.

Numeric bounds and default-promotion rules are proposed design targets. No causal token savings, implementation completion, consumer adoption or passing role signoff is asserted.

## Lifecycle boundary

This is a reviewable draft package, not an approved execution of Phase A or B. G3/G5 approval checkpoints have not been attested. The initializer's feature-shaped seed assembly PASS and nonexistent G0 file reference were removed; the base-run manifest remains draft. No feature latest-run pointer is created. Dependencies F0006/F0007 reuse existing seams; F0007 closeout remains pending.

## 2026-12-05 approval continuation

The user authorized both approvals after the kickoff prompt. Codex resumed the existing run, executed G1–G4 through run-gate.py, attested G3 as PM, and passed G5 pre-approval checks. The Architect records G5 approval of the existing design, ADR and numeric limits. The historical draft description above remains provenance; current planning approval is recorded in gate-decisions.md and published only by approve-plan.py after the post-approval operations. No feature implementation was requested or started by this continuation.
