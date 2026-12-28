# Security Review Report — F0011-engineering-intelligence-and-context-retrieval run 2026-12-25-6a332607

## Scope

- Feature ID: F0011
- Run ID: 2026-12-25-6a332607
- Date: 2026-12-27
- Reviewer: one Codex assistant session, at the operator's request

**Provenance.** The implementing Claude Code session transcribed the reviewer's security conclusions into this format. Statements that rest only on the implementer's evidence say so. It is not a human audit or a G5 signoff. Sources: [review](g3-review-2026-12-27.md), [first recheck](g3-recheck-2026-12-27.md), [second recheck](g3-r03-final-recheck-2026-12-27.md).

## Reviewed Surfaces

Serving source text, path refusal, the private index cache, extractor output files and the opt-in setting.

## Threat Boundary

One local user and one checkout, with no network listener. A request may read visible source and may write only inside `.kg-state/`. The findings concerned links or folders replaced by someone with the same user's file access.

## Auth / Authz

None added. The tool is off unless enabled per checkout with a setting that is never committed.

## Validation

The reviewer's probes for Git-ignored, `.agentignore`, denylisted, symlinked and traversal paths were all refused with `path_forbidden`.

## Audit / Logging

The reviewer's rollout rehearsal confirmed that setting changes are recorded. Telemetry content was checked by the implementer only.

## Secrets / Config

No credential is added. Denylisted secret files are refused.

## Scan Disposition

Run by the implementer at G2, and again on the final fixes except for dependencies, which did not change. The reviewer did not rerun them.

| Class | Ran | Result / Finding summary | Artifact or waiver reason |
|-------|-----|--------------------------|---------------------------|
| dependency | Yes | No advisory at G2; no new dependency | `artifacts/security/dependency-python.json` |
| secrets | Yes | Hashes and false positives only | `artifacts/security/secrets.json`, `artifacts/security/g3-final/secrets.json` |
| sast | Yes | Low items and two false positives; the fixes add none | `artifacts/security/sast.json`, `artifacts/security/g3-final/sast.json` |
| dast | Yes | 23 of 23 probes pass, also on the final fixes | `artifacts/security/dast.json` |

## Findings

| ID | Severity | Finding | State |
|----|----------|---------|-------|
| F0011-R01 | High | A linked cache folder let a refresh write and delete outside the checkout | Fixed, confirmed by the reviewer |
| F0011-R03 | Medium | Replacing the staging folder redirected the extractor's output files | Fixed, confirmed by the reviewer |

Open: critical 0, high 0, medium 0. No remote attack was demonstrated for either.

## Recommendation Disposition

No open recommendation.

## Result

**Result:** PASS
