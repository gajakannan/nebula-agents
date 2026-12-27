# F0011 R03 second recheck — 2026-12-27

**Reviewer verdict: R03 resolved in the local working tree. R01 and R02 remain resolved. No finding from this review remains open in nebula-agents.**

This is a recheck by the Codex assistant that performed the original G3 review. It covers the uncommitted working tree on branch `fix/F0011-g3-review-findings`, based on commit `a6eff518e438e0f369116a0e389e9b8da092ebd8`. The exact hashes of the reviewed implementation and tests are in [the recheck result](artifacts/g3-recheck-2026-12-27/r03-final-results.json). The branch name and base commit alone do not identify these bytes.

## R03 disposition

**Resolved.** The staged extractor now opens the product, state, cache and staging directories one component at a time with `O_DIRECTORY | O_NOFOLLOW`. It holds the staging descriptor through input reading and output creation. `symbol-index.json` and `receipt.json` are created relative to that descriptor with `O_EXCL | O_NOFOLLOW`. Swapping the staging pathname after it is opened cannot redirect those writes. The parent independently reads the receipt from its own opened staging directory and refuses the refresh if the pathname swap prevents publication there.

The unchanged [reviewer recheck script](artifacts/g3-recheck-2026-12-27/recheck.py) was run again against the final working tree. It pauses the real extractor after parsing, swaps the staging pathname to a symlink to a temporary external directory, then resumes it. The child completed, the parent returned `refresh_failed`, and **no external sentinel file was changed**. That is the expected fail-closed result for this artificial swap. The same run confirms that the original R01 deletion and R02 scorer defects do not reproduce.

The Node and .NET parse helpers now receive already-open temporary files for their receipts and sidecars. Review of `SubprocessExtractor.extract()` shows those files are created without a cache pathname, passed to the helper as file descriptors, read back from the descriptors, and rejected when missing or invalid. The new helper test covers a large sidecar and missing receipts. The full parsing and extraction lanes reported by the implementer cover real helper execution; this reviewer reran the affected test lane and the extraction-input check.

## Verification

| Check | Result |
|-------|--------|
| Unchanged R01/R02/R03 reviewer script | All three defects no longer reproduce; no external sentinel changed |
| Cache, scorer, explore and extraction contract tests | 211 passed on Python 3.14.4 |
| Frozen protocol verification | Passed; hash `74919b08afd4a8c39c8287db3d6520637c935a78ad59500ae9b896b52dea1034` |
| `validate.py --check-extraction-inputs` | Passed |
| `validate.py --check-reproducible` | Passed |

The implementer reports 562 graph tests, 581 framework tests, 211 affected tests on Python 3.12, six lifecycle checks, 30 frozen cases, 23 security probes, 12 rollout rehearsal steps and real Node/.NET helper runs. The wider lanes were not rerun by this reviewer for the second recheck. The code and tests inspected here support closure of R03; no additional finding was identified in this focused recheck.

## Decision boundary

This is a reviewer verdict, not a formal G3 gate transition, G4 operator approval or G5 role signoff. The implementation remains uncommitted and unpushed. CRM and brain still carry their earlier copies and should remain disabled until updated. Any future code change after the recorded hashes needs its own recheck before these conclusions apply to it.

The review files contain details of the three defects. The operator has not instructed publication to the public repository, so no commit, push or PR was made in this recheck.
