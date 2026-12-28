# Code Review Report — F0011-engineering-intelligence-and-context-retrieval run 2026-12-25-6a332607

Gate: G3. Date: 2026-12-27.

**Provenance.** The review was done by one Codex assistant session at the operator's request, in three passes. The implementing Claude Code session transcribed its conclusions into this required format and added no verdict of its own. It is not a human audit or a G5 signoff.

- [Review of the merged commit](g3-review-2026-12-27.md): changes required
- [First recheck](g3-recheck-2026-12-27.md): R01 and R02 resolved, R03 found
- [Second recheck](g3-r03-final-recheck-2026-12-27.md): R03 resolved, nothing open

## Reviewed Files

The first pass covered `a6eff51` (nebula-agents PR #111) against `c7f876b`; the file list is `artifacts/diffs/changed-files.txt`. The rechecks covered the fixes to `scripts/kg/index_cache.py`, `scripts/kg/symbols.py`, `scripts/kg/extraction_contract.py` and `scripts/kg/evaluation_protocol.py`, and their tests. The file hashes recorded by the second recheck match merge commit `0fb6a97` (PR #112).

## Validation Artifacts

Rerun by the reviewer: 551 graph tests and 581 framework tests, lifecycle gates and rollout rehearsal on `a6eff51`; 211 affected tests, the reproduction scripts and extraction checks on the final fixes. The implementer ran the wider suites on the final fixes ([record](g3-remediation-2026-12-27.md)).

## Severity-Ranked Findings

| ID | Severity | Finding | State |
|----|----------|---------|-------|
| F0011-R01 | High | A linked cache folder could redirect a refresh outside the checkout and delete folders there | Fixed, confirmed by the reviewer |
| F0011-R02 | Medium | The scorer accepted wrong value types and extra fields | Fixed, confirmed by the reviewer |
| F0011-R03 | Medium | Replacing the staging folder could redirect the extractor's output files | Fixed, confirmed by the reviewer |

Open: critical 0, high 0, medium 0.

## Non-Blocking Recommendations With Owner/Follow-up

None from the reviewer.

## Vertical-Slice Completeness

Index, references, snippets, CLI and MCP are covered end to end. There is no UI. S0005 was not built, by operator decision.

## AC / Test Adequacy

The reviewer checked the frozen answers against pinned source and found none wrong. All three findings have regression tests. S0007 AC01, AC04, AC07 and AC10 need model trials, which the operator declined, so they are not run and not counted as passed.

## Architecture Compliance

The reviewer found that reference authority, separate trust labels and the opt-in design follow ADR-011. The cache-isolation guarantee that R01 and R03 broke is restored.

## Coverage Verification

`coverage-report.md` records 97.83% of changed statements at G2, before the fixes. The reviewer did not verify it, and it was not remeasured afterwards.

## Result

**Result:** APPROVED
