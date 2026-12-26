# Feature Roadmap (Now / Next / Later)

**Last Reviewed:** 2026-08-17

## Purpose

This roadmap sequences Nebula Agents work so the team can validate one delivery step before starting the next. It is intentionally conservative: tmux-native session orchestration comes first because it preserves the current interactive quality of Codex and Claude Code. Managed SDK/provider orchestration comes later only after parity is proven.

## Update Rules

- Move a feature between `Now`, `Next`, `Later`, and `Completed` when its execution state changes.
- Keep links aligned with `REGISTRY.md`, `STORY-INDEX.md`, and `BLUEPRINT.md`.
- Do not place F0002 in `Now` until F0001 validates provider auth reuse, interactive approval preservation, gate visibility, transcript recovery, and validator integration.

## Now

<!-- generated:begin roadmap:now -->
| Feature | Status | Why Now | Validation Gate |
|---------|--------|---------|-----------------|
| [F0007 — Spec-Driven Orchestration and Prompt Compilation](./F0007-spec-driven-orchestration-and-prompt-compilation/README.md) | In Progress | The fixed orchestration contract is paraphrased across actions, 24 evidence prompts, skills, validators, and prose linters. F0007 makes versioned policy authoritative, compiles prompts, executes typed procedure, and preserves historical evidence semantics. | Historical policy fixtures retain baseline verdicts; typed runtime has no shell path; generated prompts pass drift plus independent semantic checks; one governed pilot reaches closeout. |
<!-- generated:end roadmap:now -->

## Next

<!-- generated:begin roadmap:next -->
| Feature | Status | Why Next | Entry Criteria |
|---------|--------|----------|----------------|
| [F0002 — Managed Agent Orchestration](./F0002-managed-agent-orchestration/README.md) | Planned | Add provider adapters and richer orchestration once tmux behavior and runtime control-plane contracts are understood and testable. | F0001 is implemented, F0003 runtime contracts are validated, and evidence shows native interactivity can be preserved or matched. |
| [F0009 — Project-owned instructions and required checks](./F0009-project-owned-instructions-and-checks/README.md) | Planned | Keep consumer-specific instructions and scripts local while sharing generic discovery, required-check execution, and gate evidence. Candidate implementation exists in the working tree; review and coordinated consumer rollout remain pending. | Generic and product fixtures pass; PR2 and PR4 enforce fresh required checks; framework lifecycle gates pass; publish the framework revision before consumer pins advance. |
| [F0011 — Engineering Intelligence and Context Retrieval](./F0011-engineering-intelligence-and-context-retrieval/README.md) | Planned | Deliver opt-in source-backed context over F0010 with governing-reference completeness, honest legacy edge evidence, fixed budgets and accepted-task economics. Preserve the SpannerCG-inspired compiler, storage and federation plan as gated follow-on proposals. | Requirements and architecture approved; governing-reference and legacy-evidence contracts defined; implementation authorized under the existing lifecycle. S0001 then pins the F0010 baseline/protocol before S0002 or S0003 starts. |
<!-- generated:end roadmap:next -->

## Later

<!-- generated:begin roadmap:later -->
| Feature | Status | Notes |
|---------|--------|-------|
| [F0004 — Reflective Learning Loop and Strategy Playbook](./F0004-reflective-learning-loop/README.md) | Planned | Closes the context-engineering loop (learn -> Write -> Select). Needs run evidence/telemetry from F0003 evidence store before reflection has useful input. Ships behind a default-off flag, candidate-only at first. |
| [F0008 — Agent Cockpit Landing Shell](./F0008-agent-cockpit-landing-shell/README.md) | Planned | F0001 delivered a working curses cockpit but no front door — it boots straight into a session table, has no landing/navigation home, and delegates all free-form input to the native provider. F0008 adds a keyboard-first landing shell (select-driven home, `/` command palette, workspace health panel) over F0001's existing application services, gating not-yet-built surfaces gracefully, while preserving the tmux-native boundary. |
<!-- generated:end roadmap:later -->

## Abandoned

<!-- generated:begin roadmap:abandoned -->
| Feature | Superseded By | Rationale |
|---------|---------------|-----------|
| [F0005 — Move-Invariant Knowledge-Graph Feature-Doc References](./archive/F0005-move-invariant-kg-doc-references/README.md) | F0006 | Fully absorbed by F0006's compiled-projection design. |
<!-- generated:end roadmap:abandoned -->

## Completed

<!-- generated:begin roadmap:completed -->
| Feature | Completed Date | Evidence |
|---------|----------------|----------|
| [F0006 — Compiled Knowledge-Graph Projection and Governed Integration](./archive/F0006-compiled-kg-projection-and-integration/README.md) | 2026-07-11 | All 9 stories Done; feature-review PASS; framework Phase-B PRs |
| [F0001 — Tmux-Native Agent Cockpit](./archive/F0001-tmux-native-agent-cockpit/README.md) | 2026-07-15 | All 6 stories Done; 514 runtime tests and 186 compiled-KG toolchain tests pass; Code, Security, DevOps, QE, and Architect signoffs complete; G4 explicitly approved; G7 reconciliation and G8 archive closeout complete in run `2026-07-14-b885d64c`. |
| [F0003 — Local Agent Runtime Control Plane](./archive/F0003-local-agent-runtime-control-plane/README.md) | 2026-08-30 | All 7 stories Done; 732 engine tests pass on Python 3.11/3.12/3.14 at 92.3% line and 82.7% branch coverage; QE, Code Reviewer, Security Reviewer, and Architect signoffs complete; G4 approved with four carried decisions confirmed; G7 bound six capabilities to as-built code (symbol index 1608 to 2034); G8 closeout in run `2026-08-29-16075bda`. Served as F0007-S0009's live governed pilot and produced nine framework findings. |
| [F0010 — Knowledge Graph Reliability and Efficient Retrieval](./archive/F0010-knowledge-graph-reliability-and-efficient-retrieval/README.md) | 2026-12-06 | All 8 stories Done; user approved G4; independent code/security reviews passed; 796 tests passed with 2 justified skips; 80.74% changed-code coverage. Net token economics inconclusive. |
<!-- generated:end roadmap:completed -->

## Notes

- F0001 is a subscription-first implementation path. It should call authenticated local CLIs, not API-key-only SDK flows.
- F0003 is the local runtime hardening layer that turns launch, status, evidence, summaries, metrics, and learning review into concrete implementation contracts.
- F0002 may support SDK and exec-based providers, but it must keep a tmux fallback until managed orchestration proves equivalent engineering quality.
- F0004 is a context-engineering layer, not a runtime path. It depends on F0003 evidence/telemetry being available to reflect from, and it never mutates `SKILL.md` or applies an unapproved change.
- F0005 was superseded by F0006 on 2026-07-04 (see `REGISTRY.md` Retired Features): its logical doc-ref design is fully absorbed as the compiled-projection compiler's reference format.
- F0006 is independent of the F0001 → F0003 → F0002 runtime line and does not displace F0001. Phase A promoted on 2026-07-06; Phase B completed and promoted on 2026-07-11; recovery G8 closeout archived it on 2026-07-12.
- F0007 is framework hardening and may proceed alongside F0001 because it reduces prompt/contract maintenance risk without changing the runtime product sequence.
- F0007 stories S0001-S0009 are implemented and merged (PRs #55-#61). It stays in `Now` rather than moving to `Completed` because its validation gate is not fully met: the live governed pilot and the five required role signoffs are outstanding. See its `STATUS.md` and `rollout-report.md` for the remaining closeout items.
- F0003's entry criteria are met: F0001 completed and archived on 2026-07-15, so its session registry and transcript model are available as implementation dependencies. F0003 is the natural candidate to serve as F0007's live governed pilot rather than a throwaway pilot feature.
