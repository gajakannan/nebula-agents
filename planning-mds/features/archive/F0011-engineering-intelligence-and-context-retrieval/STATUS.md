# F0011 — Engineering Intelligence and Context Retrieval — Status

**Overall Status:** Archived
**Archived:** 2026-12-27
**Last Updated:** 2026-12-27
**Phase:** MVP

## Planning and approval state

| Checkpoint | State | Evidence / next action |
|------------|-------|------------------------|
| Feature creation | Drafted | Operator requested a feature incorporating the reviewed engineering plan |
| Phase A requirements | Approved | PRD, eight stories, engineering-plan disposition and synchronized trackers |
| Phase A approval | Approved | Operator approval recorded 2026-12-25 at G3 of planning run `2026-12-25-d97a13d5` |
| Phase B architecture | Approved | [Assembly plan](feature-assembly-plan.md), schema and Accepted ADR-011; planning run `2026-12-25-4457a941` |
| Phase B approval | Approved | Operator approval recorded 2026-12-25 at G5 of planning run `2026-12-25-4457a941` |
| Implementation | Done | Feature run `2026-12-25-6a332607`; S0001–S0004 and S0006 built; S0007 scoring and S0008 rollout material built. Model trials declined and S0005 not built, by operator decision. Merged as #111 before G3. The three G3 findings are fixed and merged as #112. G3 passed and the operator approved G4 on 2026-12-27. G5 to G8 were completed the same day |
| Rollout / default promotion | Opt-in only | Off by default in nebula-agents, insurance-crm and insurance-brain. Promotion needs confirmatory economics and an operator decision |

Planning run: `2026-12-25-d97a13d5` (Phase A, base-run-only). This is not a completed-feature evidence package.

Requirements revision on 2026-12-25, requested after feature review: clarified combined task scope/source selection and ambiguous ownership, independent authored-reference freshness, feature-first versus known-source evaluation, and indexed range reuse after failed refresh. PRD, all affected stories and acceptance traceability reflect these changes. See [feature review corrections](engineering-plan.md#feature-review-corrections--2026-12-25). This revision updates requirements; implementation, acceptance signoffs and Phase B approval remain pending. Earlier planning-run validation evidence does not attest to this later revision.

Readiness revision on 2026-12-25, requested by the operator: moved baseline pinning to S0001's exit gate, defined closeout when model trials are declined, and limited the CI freshness check to extraction inputs. See [readiness review corrections](engineering-plan.md#readiness-review-corrections--2026-12-25). The operator approved the requirements, including this revision, on 2026-12-25; the run's `phase-a-approval-validation.json` covers it.

Revision checks on 2026-12-25 (before the readiness revision): `validate-stories.py --strict-warnings` passed all eight F0011 stories; `validate-trackers.py --skip-feature-evidence` passed with zero errors and warnings, both with nebula-agents explicitly selected. These are document/tracker checks, not runtime acceptance evidence.

## Story Checklist

| Story | Title | Status |
|-------|-------|--------|
| F0011-S0001 | Baseline and evaluation protocol | Done |
| F0011-S0002 | Governing-reference discovery | Done |
| F0011-S0003 | Verified local source snippets | Done |
| F0011-S0004 | Context retrieval with legacy evidence | Done |
| F0011-S0005 | Bounded responses and continuation | Deferred (not built) |
| F0011-S0006 | CLI MCP and role integration | Done |
| F0011-S0007 | Accepted-task economics | Done |
| F0011-S0008 | Opt-in rollout and engineering handoff | Done |

## Story × Role Progress

Every story except S0005 is built and self-tested; S0005 closes as not built because model trials were declined; code and security review passed at G3 on 2026-12-27. The operator signed all five roles at G5 the same day. The seven built stories are Done.

| Story | Backend | Frontend | AI | QA | Code Review | Security | DevOps | Overall |
|-------|---------|----------|----|----|-------------|----------|--------|---------|
| F0011-S0001 | Done | — | — | PASS | PASS | PASS | PASS | Done |
| F0011-S0002 | Done | — | — | PASS | PASS | PASS | — | Done |
| F0011-S0003 | Done | — | — | PASS | PASS | PASS | — | Done |
| F0011-S0004 | Done | — | — | PASS | PASS | PASS | — | Done |
| F0011-S0005 | — | — | — | — | — | — | — | Deferred (not built) |
| F0011-S0006 | Done | — | — | PASS | PASS | PASS | PASS | Done |
| F0011-S0007 | Done | — | — | PASS | PASS | PASS | PASS | Done |
| F0011-S0008 | Done | — | — | PASS | PASS | PASS | PASS | Done |

## Required Role Matrix

Proposed by PM and confirmed by the Architect on 2026-12-25; in effect since Phase B approval. The heading is exact because the feature-evidence validator reads only this one.

| Role | Required | Why Required | Set By | Date |
|------|----------|--------------|--------|------|
| Quality Engineer | Yes | Independent ground truth, source/reference correctness and economics | Architect | 2026-12-25 |
| Code Reviewer | Yes | Retrieval correctness, compatibility and regression | Architect | 2026-12-25 |
| Security Reviewer | Yes | New source-serving, path/permission and telemetry boundaries | Architect | 2026-12-25 |
| DevOps | Yes | Packaging, portability, tool/runtime and consumer rollout contract | Architect | 2026-12-25 |
| Architect | Yes | Applicability, snapshot/evidence contract and ADR-010 compatibility | Architect | 2026-12-25 |

## Story Signoff Provenance

The operator signed all five roles for the seven built stories; see the independence note in the run's `signoff-ledger.md`. S0005 was not built and has no signoff.

| Story | Role | Reviewer | Verdict | Evidence | Date | Notes |
|-------|------|----------|---------|----------|------|-------|
| F0011-S0001 | Quality Engineer | gajakannan | PASS | test-execution-report.md | 2026-12-27 | - |
| F0011-S0001 | Code Reviewer | gajakannan | APPROVED | code-review-report.md | 2026-12-27 | - |
| F0011-S0001 | Security Reviewer | gajakannan | PASS | security-review-report.md | 2026-12-27 | - |
| F0011-S0001 | DevOps | gajakannan | PASS | deployability-check.md | 2026-12-27 | - |
| F0011-S0001 | Architect | gajakannan | PASS | g0-assembly-plan-validation.md | 2026-12-27 | - |
| F0011-S0002 | Quality Engineer | gajakannan | PASS | test-execution-report.md | 2026-12-27 | - |
| F0011-S0002 | Code Reviewer | gajakannan | APPROVED | code-review-report.md | 2026-12-27 | - |
| F0011-S0002 | Security Reviewer | gajakannan | PASS | security-review-report.md | 2026-12-27 | - |
| F0011-S0002 | DevOps | gajakannan | PASS | deployability-check.md | 2026-12-27 | - |
| F0011-S0002 | Architect | gajakannan | PASS | g0-assembly-plan-validation.md | 2026-12-27 | - |
| F0011-S0003 | Quality Engineer | gajakannan | PASS | test-execution-report.md | 2026-12-27 | - |
| F0011-S0003 | Code Reviewer | gajakannan | APPROVED | code-review-report.md | 2026-12-27 | - |
| F0011-S0003 | Security Reviewer | gajakannan | PASS | security-review-report.md | 2026-12-27 | - |
| F0011-S0003 | DevOps | gajakannan | PASS | deployability-check.md | 2026-12-27 | - |
| F0011-S0003 | Architect | gajakannan | PASS | g0-assembly-plan-validation.md | 2026-12-27 | - |
| F0011-S0004 | Quality Engineer | gajakannan | PASS | test-execution-report.md | 2026-12-27 | - |
| F0011-S0004 | Code Reviewer | gajakannan | APPROVED | code-review-report.md | 2026-12-27 | - |
| F0011-S0004 | Security Reviewer | gajakannan | PASS | security-review-report.md | 2026-12-27 | - |
| F0011-S0004 | DevOps | gajakannan | PASS | deployability-check.md | 2026-12-27 | - |
| F0011-S0004 | Architect | gajakannan | PASS | g0-assembly-plan-validation.md | 2026-12-27 | - |
| F0011-S0006 | Quality Engineer | gajakannan | PASS | test-execution-report.md | 2026-12-27 | - |
| F0011-S0006 | Code Reviewer | gajakannan | APPROVED | code-review-report.md | 2026-12-27 | - |
| F0011-S0006 | Security Reviewer | gajakannan | PASS | security-review-report.md | 2026-12-27 | - |
| F0011-S0006 | DevOps | gajakannan | PASS | deployability-check.md | 2026-12-27 | - |
| F0011-S0006 | Architect | gajakannan | PASS | g0-assembly-plan-validation.md | 2026-12-27 | - |
| F0011-S0007 | Quality Engineer | gajakannan | PASS | test-execution-report.md | 2026-12-27 | Economics inconclusive; trials declined |
| F0011-S0007 | Code Reviewer | gajakannan | APPROVED | code-review-report.md | 2026-12-27 | Economics inconclusive; trials declined |
| F0011-S0007 | Security Reviewer | gajakannan | PASS | security-review-report.md | 2026-12-27 | Economics inconclusive; trials declined |
| F0011-S0007 | DevOps | gajakannan | PASS | deployability-check.md | 2026-12-27 | Economics inconclusive; trials declined |
| F0011-S0007 | Architect | gajakannan | PASS | g0-assembly-plan-validation.md | 2026-12-27 | Economics inconclusive; trials declined |
| F0011-S0008 | Quality Engineer | gajakannan | PASS | test-execution-report.md | 2026-12-27 | - |
| F0011-S0008 | Code Reviewer | gajakannan | APPROVED | code-review-report.md | 2026-12-27 | - |
| F0011-S0008 | Security Reviewer | gajakannan | PASS | security-review-report.md | 2026-12-27 | - |
| F0011-S0008 | DevOps | gajakannan | PASS | deployability-check.md | 2026-12-27 | - |
| F0011-S0008 | Architect | gajakannan | PASS | g0-assembly-plan-validation.md | 2026-12-27 | - |

## S0001 baseline and protocol

Built 2026-12-25 in run `2026-12-25-6a332607`; evidence is in that run's `artifacts/s0001/`.

- Protocol v1 is frozen (`protocol-v1.json`, SHA-256 `74919b08…1034`). Recheck it with `python3 scripts/kg/evaluation_protocol.py verify <path>`.
- Six trial tasks, eight offline cases and an answer key are pinned to exact revisions of the three repositories.
- Slowest full index regeneration was 17.5 s (insurance-crm). The 60 s refresh limit and the other assembly-plan limits are confirmed unchanged.
- No recorded retrieval call can be tied to a completed task, so there is no usage-based economics baseline.
- Open: independent review of the answer key, and an amendment pinning model, effort and harness before any trial. Trials are not authorized.

## S0002 governing references

Built 2026-12-25 in `scripts/kg/references.py`.

- All 12 applicable frozen S0001 answers match on pinned exports of nebula-agents and insurance-crm (`artifacts/s0002/reference-scores.json`): 9 complete, 3 correctly incomplete, 0 blocked, 0 none_recorded.
- Resolving every feature and story in the three repositories gives 403 complete, 58 `none_recorded` and 0 blocked. This counts outcomes; it is not an accuracy check.
- A request takes at most 0.45 s (insurance-crm) against the 3 s limit.
- Carried to S0004: follow-up commands (AC07) and the audit receipt (AC09), because both belong to the response packet. Carried to S0003: applying its ignore and secret-file rules to governing documents.

## S0003 verified source and index

- All 17,602 indexed symbols in the three repositories resolved to valid lines in the bytes read (`artifacts/s0003/refresh-all-symbols.jsonl`).
- Slowest cold refresh 18.7 s (insurance-crm) against 60 s; an unchanged index is checked in under 2 s.
- CI now runs `validate.py --check-extraction-inputs`. It needs no node or dotnet, and a planning-only change passes.

## S0004 and S0006 exploration

- Through the real CLI at the pinned revisions, 30 of 30 checks built from the frozen cases and tasks pass (`artifacts/s0004/explore-scores.json`). Slowest warm request 2.6 s; largest packet 12,020 bytes.
- F0010 routing for F0001-S0004 does not list `domain/transitions.py`, which task FF-1 needs, because the story does not affect the concept that owns it. The graph gap predates F0011 and affects both trial arms equally.
- Off by default. Nothing was enabled in this checkout or in a consumer.

## S0007 and S0008 decisions

- **Model trials: declined for now** by the operator on 2026-12-25 (S0007 AC11). No trial ran and no budget was set. The S0007 economics verdict is `inconclusive`; AC01, AC04, AC07 and AC10 are not run, and none is counted as passed. The offline scoring (AC02) and correctness checks pass. The story closes after its reviews.
- **Rollout:** enable, restart, use, disable and rollback were rehearsed in a scratch clone, 12 of 12 steps (`artifacts/s0008/rehearsal.json`). No saving is claimed and the default stays off.

## G3 review

The review supplied by the operator on 2026-12-27 found one High and one Medium defect and no wrong frozen answer. The recheck the same day confirmed both fixes and found one more Medium defect; a second recheck confirmed that fix, so no finding is open. G3 is recorded as passed in `code-review-report.md` and `security-review-report.md`. Evidence is in run `2026-12-25-6a332607`: `g3-review-2026-12-27.md`, `g3-recheck-2026-12-27.md`, `g3-r03-final-recheck-2026-12-27.md` and `g3-remediation-2026-12-27.md`.

- **F0011-R01 (High):** a link inside the private cache could redirect a refresh outside the checkout and delete folders there.
- **F0011-R02 (Medium):** the answer scorer accepted text where numbers are required, and extra fields.
- **F0011-R03 (Medium):** replacing the staging folder during extraction could redirect the extractor's output files.
- insurance-crm and insurance-brain need the same fixes: insurance-crm #84 and insurance-brain #94, both merged 2026-12-27.

## Deferred Scope

| Story | Decision | Why | Follow-up |
|-------|----------|-----|-----------|
| F0011-S0005 | Not built; no capability triggered (operator, 2026-12-25) | Only pilot evidence can trigger it, and model trials were declined | Authorize trials with a budget, or plan a new story if real use shows omitted content is a problem |

## Engineering plan boundaries

Work packages B–D remain future proposals in [engineering-plan.md](engineering-plan.md). Their prerequisites include declaration occurrences separate from logical identity, optional compiler evidence, measured storage need and an authorized federation use case. RWR and adaptive budgets are experiments, not blocking F0011 stories. No future feature IDs are reserved here.

## Known planning context

- The creation shell's ambient product root named insurance-brain; all F0011 operations explicitly target nebula-agents.
- The initial F0010 routing query reported stale extraction. Existing raw implementation/docs were reviewed; no claim of fresh symbol coverage is made. Re-establish freshness under the active workflow before implementation or model trials.
- F0007's rollout HOLD and five outstanding role signoffs were accepted by the operator as a non-blocking risk on 2026-12-25; F0007 itself remains open.
- Dependency evidence audit completed 2026-12-25; see the [assembly plan](feature-assembly-plan.md#dependency-audit).

## Tracker Sync Checklist

- [x] Feature shard compiled into REGISTRY/ROADMAP and feature mappings.
- [x] STORY-INDEX regenerated; all eight stories linked in BLUEPRINT and this file.
- [x] Story, tracker and graph validation results recorded in the planning run.
- [x] Explicit operator approval of Phase A requirements recorded (2026-12-25).
- [x] Phase B review and approval recorded before build readiness (2026-12-25).

## Closeout Summary

| Field | Value |
|---|---|
| Implementation completed | 2026-12-25; review fixes 2026-12-27 |
| Closeout date | 2026-12-27, run `2026-12-25-6a332607` |
| Stories | 7 of 8 Done; S0005 deferred and not built |
| Tests on the final code | Graph 562 passed, 1 skipped; framework 581 passed, 1 skipped |
| Changed-code coverage | 97.83% at G2; not measured again after the review fixes |
| Review findings | 3 found (1 High, 2 Medium), 3 fixed, 0 open |
| Economics | Inconclusive: model trials declined, no saving claimed |
| Residual risks | A secret inside an ordinary bound file would be returned, as any file read would. One reviewer and one signer |
| Follow-ups | See `pm-closeout.md` in the run |
