# F0011 — Acceptance traceability

**Status:** Closed 2026-12-27. AC01, AC08 and AC10 are met only as far as they go without model trials; economics are inconclusive.

| PRD criterion | Stories | Required verification |
|---------------|---------|-----------------------|
| AC01 Controlled baseline | S0001, S0007 | Independent labels, dedicated trial sessions, frozen protocol, feature-first/known-source cohorts and thresholds, no source hints in feature-first tasks, pilot variance and derived sample size; baseline pinned on a fresh index before S0002/S0003 |
| AC02 Reference tiers and completeness | S0002, S0004 | F0011 -> ADR-010 while excluded, consumer `rationale` tier, `none_recorded`, supersession, missing target, cycle and overflow; shared-source ambiguity, combined scope/source, mismatch/unbound source; authored edge/shard/document drift without compilation while extraction stays current |
| AC03 Verified local source and freshness | S0003 | Exact bytes/hash/range, separate content/range trust, untracked refresh, refresh failure, CI mismatch, planning-only shard addition passing CI, race, invalid path and absent body; unchanged file with changed extractor/bindings/inputs/membership or corrupt output rejects range reuse; proven unrelated drift and explicit raw-range fallback |
| AC04 Honest legacy evidence | S0004, S0005 | Unknown callsite/dispatch; static candidate labels if paths are triggered |
| AC05 Compatibility and parity | S0006 | Normalized CLI/MCP equivalence for independent/combined selectors, ambiguity and mismatch; legacy contracts and lifecycle fixtures |
| AC06 Fixed bounds | S0004 | Entire encoded UTF-8 envelope, nested item accounting including scope alternatives, metadata-only references, oversized symbol and minimum error tests |
| AC07 Safe reuse | S0002, S0003, S0005, S0006 | Initial and reused reference-input freshness independent of extraction; source/contract/authored membership/edges/binding/extractor/policy and permission changes, raw verification and separate receipt identities |
| AC08 Accepted-task economics | S0001, S0007, S0008 | All attempt and discovery costs, acceptance counts and separate cohort verdicts; classified/unknown follow-ups, null/inconclusive paths; both cohorts meet frozen confirmatory thresholds before default promotion |
| AC09 Wider plan and review disposition | S0008 | Engineering plan covers packages 0/A/B/C/D and all five findings |
| AC10 Evidence-gated expansion | S0005, S0006, S0007 | Capability-specific follow-up need measured against frozen thresholds; expected source selection/document reads and unknown observations do not establish a trigger; trigger or not-built decision recorded, including declined model trials |

## Review conditions

- [x] Phase A requirements approval recorded by the operator (2026-12-25).
- [x] Operator confirms `governed_by` as mandatory and `rationale` as informational (2026-12-25).
- [x] Phase B design inputs listed in the PRD approved (2026-12-25).
- [x] Proposed reviewer matrix confirmed by the Architect (2026-12-25).
- [x] Each built story has acceptance and regression evidence. The review was done by one Codex assistant session; the test reports are the implementer's.
- [x] Candidate rollout is opt-in until quality/economics evidence and operator decision permit a default change.

Planning validation proves document/tracker consistency only; it does not satisfy the implementation checks above.
