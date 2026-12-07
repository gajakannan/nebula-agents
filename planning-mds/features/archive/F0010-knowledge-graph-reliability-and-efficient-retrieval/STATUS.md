# F0010 — Knowledge Graph Reliability and Efficient Retrieval — Status

**Overall Status:** Archived
**Archived:** 2026-12-06
**Last Updated:** 2026-12-06

## Planning Status

Phase A and Phase B approved 2026-12-05 (planning run 2026-12-02-d6579dae). Implementation approved by the user with `approve` at G4. Required reviews and 796 regression tests passed. G5 signoff, G6 candidate checks and G7 Architect reconciliation passed; G8 archive/publication is recorded by the run journal.

## Story Checklist

| Story | Title | Status |
|---|---|---|
| F0010-S0001 | Reliable symbol extraction and cache | Done |
| F0010-S0002 | Compact routing and symbol ranges | Done |
| F0010-S0003 | Planning scope and retrieval contract | Done |
| F0010-S0004 | As-built binding reconciliation | Done |
| F0010-S0005 | Attributable usage and cost metrics | Done |
| F0010-S0006 | Snapshot-aware maintenance | Done |
| F0010-S0007 | Accuracy and token economics benchmark | Done |
| F0010-S0008 | Portable contract rollout | Done |

## Story × Role Progress

| Story | Backend | Frontend | AI | QA | Code Review | Security | DevOps | Overall |
|---|---|---|---|---|---|---|---|---|
| F0010-S0001 | done | not-in-scope | not-in-scope | done | PASS | PASS | done | Done |
| F0010-S0002 | done | not-in-scope | not-in-scope | done | PASS | PASS | done | Done |
| F0010-S0003 | done | not-in-scope | not-in-scope | done | PASS | PASS | done | Done |
| F0010-S0004 | done | not-in-scope | not-in-scope | done | PASS | PASS | done | Done |
| F0010-S0005 | done | not-in-scope | not-in-scope | done | PASS | PASS | done | Done |
| F0010-S0006 | done | not-in-scope | not-in-scope | done | PASS | PASS | done | Done |
| F0010-S0007 | done | not-in-scope | not-in-scope | done | PASS | PASS | done | Done |
| F0010-S0008 | done | not-in-scope | not-in-scope | done | PASS | PASS | done | Done |

## Required Role Matrix

Set by Architect during approved planning; all five roles are required.

| Role | Required | Why Required | Set By | Date |
|---|---|---|---|---|
| Quality Engineer | Yes | Approved F0010 architecture and shared framework validation | Architect | 2026-12-02 |
| Code Reviewer | Yes | Approved F0010 architecture and shared framework validation | Architect | 2026-12-02 |
| Security Reviewer | Yes | Approved F0010 architecture and shared framework validation | Architect | 2026-12-02 |
| DevOps | Yes | Approved F0010 architecture and shared framework validation | Architect | 2026-12-02 |
| Architect | Yes | Approved F0010 architecture and shared framework validation | Architect | 2026-12-02 |

## Story Signoff Provenance

| Story | Role | Reviewer | Verdict | Evidence | Date | Notes |
|---|---|---|---|---|---|---|
| F0010-S0001 | Quality Engineer | Codex / Quality Engineer | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/test-execution-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0001 | Code Reviewer | Codex / independent Code Reviewer | APPROVED WITH RECOMMENDATIONS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/code-review-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0001 | Security Reviewer | Codex / independent Security Reviewer | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/security-review-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0001 | DevOps | Codex / DevOps | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/deployability-check.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0001 | Architect | Codex / Architect | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/g0-assembly-plan-validation.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0002 | Quality Engineer | Codex / Quality Engineer | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/test-execution-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0002 | Code Reviewer | Codex / independent Code Reviewer | APPROVED WITH RECOMMENDATIONS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/code-review-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0002 | Security Reviewer | Codex / independent Security Reviewer | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/security-review-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0002 | DevOps | Codex / DevOps | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/deployability-check.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0002 | Architect | Codex / Architect | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/g0-assembly-plan-validation.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0003 | Quality Engineer | Codex / Quality Engineer | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/test-execution-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0003 | Code Reviewer | Codex / independent Code Reviewer | APPROVED WITH RECOMMENDATIONS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/code-review-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0003 | Security Reviewer | Codex / independent Security Reviewer | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/security-review-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0003 | DevOps | Codex / DevOps | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/deployability-check.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0003 | Architect | Codex / Architect | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/g0-assembly-plan-validation.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0004 | Quality Engineer | Codex / Quality Engineer | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/test-execution-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0004 | Code Reviewer | Codex / independent Code Reviewer | APPROVED WITH RECOMMENDATIONS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/code-review-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0004 | Security Reviewer | Codex / independent Security Reviewer | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/security-review-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0004 | DevOps | Codex / DevOps | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/deployability-check.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0004 | Architect | Codex / Architect | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/g0-assembly-plan-validation.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0005 | Quality Engineer | Codex / Quality Engineer | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/test-execution-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0005 | Code Reviewer | Codex / independent Code Reviewer | APPROVED WITH RECOMMENDATIONS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/code-review-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0005 | Security Reviewer | Codex / independent Security Reviewer | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/security-review-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0005 | DevOps | Codex / DevOps | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/deployability-check.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0005 | Architect | Codex / Architect | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/g0-assembly-plan-validation.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0006 | Quality Engineer | Codex / Quality Engineer | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/test-execution-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0006 | Code Reviewer | Codex / independent Code Reviewer | APPROVED WITH RECOMMENDATIONS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/code-review-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0006 | Security Reviewer | Codex / independent Security Reviewer | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/security-review-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0006 | DevOps | Codex / DevOps | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/deployability-check.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0006 | Architect | Codex / Architect | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/g0-assembly-plan-validation.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0007 | Quality Engineer | Codex / Quality Engineer | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/test-execution-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0007 | Code Reviewer | Codex / independent Code Reviewer | APPROVED WITH RECOMMENDATIONS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/code-review-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0007 | Security Reviewer | Codex / independent Security Reviewer | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/security-review-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0007 | DevOps | Codex / DevOps | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/deployability-check.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0007 | Architect | Codex / Architect | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/g0-assembly-plan-validation.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0008 | Quality Engineer | Codex / Quality Engineer | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/test-execution-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0008 | Code Reviewer | Codex / independent Code Reviewer | APPROVED WITH RECOMMENDATIONS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/code-review-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0008 | Security Reviewer | Codex / independent Security Reviewer | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/security-review-report.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0008 | DevOps | Codex / DevOps | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/deployability-check.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |
| F0010-S0008 | Architect | Codex / Architect | PASS | planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/g0-assembly-plan-validation.md | 2026-12-06 | Evidence reviewed; G4 explicitly approved by user |

## Deferred Scope

No in-scope story deferred. Consumer-specific adoption, paid model trials and observed net token economics remain outside this implementation. Economics is inconclusive; process-local reuse does not establish normal separate-CLI savings.

## Closeout Summary

| Field | Value |
|---|---|
| Implementation completed | 2026-12-06; user approved at G4 |
| Closeout review date | 2026-12-06; formal validation recorded in run 2026-12-05-7b3eaa95 |
| Total stories | 8 |
| Stories completed | 8 / 8 |
| Regression results | 796 passed; 2 justified skips |
| Changed-code coverage | 897 / 1111 = 80.74%; every changed production Python module included |
| Residual risks | Explicit partial routing/fallback; mixed response-size overhead; unknown total economics; process-local reuse only |

## Post-merge review corrections

An independent review after the squash merge (#102), dated 2026-12-06, ran the delivered tooling against this repository and both consumer graphs. It found the defects below, which were fixed on branch `fix/f0010-review-findings`. The delivered scope and approvals are unchanged.

| Finding | Effect before the fix | Correction |
|---|---|---|
| The extraction manifest pinned SHA-256 hashes of the `python3`, `node` and `dotnet` binaries. Membership used `glob('**')`, which matches files from Python 3.13 on but only directories before it. Membership and inputs included git-ignored files such as egg-info and the compiled C# DLL. | On any machine other than the one that generated the index (a developer host, a fresh clone, CI), every route was `stale`/`partial`, and the advice to regenerate rewrote the committed manifest. | Toolchain versions are now provenance only. `**` behaves the same on every Python version. Only files Git can see count toward membership and inputs. Verified as fresh on Python 3.14 and in the Python 3.12 validation image. |
| The routing budget dropped every range first, then dropped files alphabetically. | F0010's own route returned 0 of 1,139 ranges and omitted `routing.py` and `symbols.py`. | Files are ordered by relevance: target, `affects`, `governed_by`, `depends_on`. Within each, production comes before tests, code before docs, and exact or narrow bindings before broad ones. Detail is dropped in stages, keeping outer declarations. F0010 now returns 23 files with 68 ranges. |
| `reconcile.py` always recorded `planning_recall: null`. | The planning-accuracy metric that motivated this feature was never produced. | Added `--feature`, which scores existing modified source files against the verified pre-build slice. F0010's own score: 17 of 22 (0.77). |
| `kg_common.REPO_ROOT` followed any ambient `NEBULA_PRODUCT_ROOT`. | A shell-wide export redirected a product's own KG commands, including `compile.py` and `symbols.py`, to another product, and 7 framework tests failed. | A product's own KG command run inside that product now refuses an ambient root that names another product. An explicit `--product-root` still works. Test suites ignore the ambient value. |
| The compile-reuse fingerprint gave up on any symlink and walked dependency directories. | Reuse never happened in brain or CRM. | Dependency and cache directories are skipped, and symlinks are recorded by their target. The benefit stays small: about 0.3 s of fingerprinting saves a compile of about 0.65 s. It saves no model tokens. |
| Under the 2026-12-05 policy, the G7 validator required the product's own `scripts/kg/reconcile.py`. | Bumping a consumer's framework pin before adopting the tooling would block its next G7. | When the product has no reconciler, the validator falls back to the framework's copy and issues a warning. |
| Strict token attribution needed a per-turn run ID that no transcript records. | This run attributed 0 of 326 turns. | When no turn in the window carries an identity and no other run appears there, all turns in the closed run window are counted, labelled `window-estimate`. Economics are never reported as measured. |
| The Architect and Code Reviewer skills ran `diff-impact.py` unbounded. | Impact queries could still return output on the scale of the earlier 144K-token result. | Both skills now use `--view routing`, with explicit export for the full result. CLI and MCP defaults stay `legacy` until the PM promotes the routing view (ADR-010). |

Not changed: the offline benchmark is still a small synthetic fixture, and net token economics remain inconclusive.

## Tracker Sync Checklist

- [x] User implementation approval recorded, independently of planning approvals.
- [x] Required implementation signoffs reference actual run evidence.
- [x] Architect G7 completed; PM archive and tracker transition applied; final G8 validation is recorded in the canonical run.
