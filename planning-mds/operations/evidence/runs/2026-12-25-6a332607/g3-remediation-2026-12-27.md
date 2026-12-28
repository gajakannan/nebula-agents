# F0011 G3 remediation — 2026-12-27

Responds to [the G3 review](g3-review-2026-12-27.md) of `a6eff51`. Written by the implementing session. It is not a review: the findings are the reviewer's to close, and G3, G4 and G5 are not decided here.

## F0011-R01 (High) — cache refresh could leave the checkout through a link

Cause: `.kg-state` and `.kg-state/explore` were checked for links, but `generations` below them was not. Publication and cleanup then worked by path.

Fix in `scripts/kg/index_cache.py`:

- Each cache folder is opened as a real folder, without following links, and held open. A link or a file in its place refuses the refresh with `refresh_failed`.
- Creating, renaming and deleting go through those open folders, so replacing a folder's name during a refresh redirects nothing.
- Cleanup deletes only real folders named by a generation key. Anything else is left alone.
- A linked generation is no longer read.

The first version of this fix left one limit, that the extractor worked by path. The recheck reproduced it as F0011-R03, fixed below.

## F0011-R02 (Medium) — scorer accepted answers outside the task contract

Fix in `evaluation_protocol.score`: values are compared as JSON, so `1`, `"1"`, `1.0` and `true` differ, and any field outside the answer key rejects the answer and is listed in `unexpected_fields`. List order and repeats are still ignored, as documented.

The frozen v1 files are unchanged and still verify. The task prompts already say "exactly the fields listed", so this makes the scorer follow v1 rather than change its rules. No trial had been scored. The amendment required before any trial must name the corrected scorer.

## F0011-R03 (Medium) — extractor writes could follow a replaced staging folder

Reported in [the recheck](g3-recheck-2026-12-27.md), which found R01 and R02 fixed.

Fix in `scripts/kg/symbols.py` and `scripts/kg/extraction_contract.py`:

- The extractor opens its staging folder one component at a time without following links, before reading anything. It then reads its input and writes both outputs through that open folder and never uses the path again. Outputs must be new files.
- The Node and .NET helpers no longer get a path in the cache for their receipts. They write to open, unnamed files passed to them as `/dev/fd/N`. This also applies to ordinary index regeneration.
- A helper that writes no call-reference file is now an error. Before, an empty file was read as "no references".

If the staging folder is replaced, the output stays in the original folder or the extractor refuses, so nothing outside the cache is written.

## Checks

| Check | Result |
|-------|--------|
| New regression tests against the old code | Fail for both findings, including links at `generations`, mid-refresh replacement, a linked generation and cleanup of unrelated folders |
| Reviewer's `reproduce.py`, unchanged | R01 not reproduced, nothing deleted; both R02 answers rejected ([output](artifacts/g3-remediation-2026-12-27/review-probes.json); its `reviewed_commit` is the base commit, the fix was in the working tree) |
| Reviewer's `recheck.py`, unchanged | R03 not reproduced: no external file written ([output](artifacts/g3-remediation-2026-12-27/r03/recheck-probes.json), with hashes of the files tested) |
| New staging-swap tests against the old extractor | Fail before and after parsing |
| Real Node and .NET helpers, prebuilt and through `dotnet run` | Symbols, receipt and call references returned |
| Graph tests | 562 passed, 1 skipped |
| Framework tests | 581 passed, 1 skipped |
| Python 3.12: cache, scorer, explore and extraction tests | 211 passed |
| Lifecycle gates | 6 of 6 |
| Frozen S0001 cases through the CLI | [30 of 30](artifacts/g3-remediation-2026-12-27/r03/frozen-cases.json) |
| Security probes | [23 of 23](artifacts/g3-remediation-2026-12-27/r03/dast.json) |
| Rollout rehearsal | [12 of 12](artifacts/g3-remediation-2026-12-27/r03/rollout-rehearsal.json) |

Results are for the final code, except the `reproduce.py` output linked above; `recheck.py` runs that script again and it still passes. The JSON files directly in the remediation folder are from before the R03 fix.

## Consumers

nebula-insurance-crm and nebula-insurance-brain carry copies of the affected files and need these fixes after they merge. `kg_explore` is off by default there too.
