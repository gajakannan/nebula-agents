#!/usr/bin/env python3
"""Recheck F0011 fixes and the disclosed extractor race using temporary data only.

No source, setting, branch or gate is changed. The child uses the real symbol
generator; instrumentation only pauses after parsing, before its output writes.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time


REPO = Path(__file__).resolve().parents[7]
os.environ["NEBULA_PRODUCT_ROOT"] = str(REPO)
sys.path.insert(0, str(REPO / "scripts/kg"))
import index_cache
import references


CHILD = r'''
from pathlib import Path
import sys, time
sys.path.insert(0, sys.argv[1])
import symbols
build = symbols.build_symbol_bundle
ready, resume = Path(sys.argv[3]), Path(sys.argv[4])
def pause_after_build(*args, **kwargs):
    result = build(*args, **kwargs)
    ready.write_text("ready")
    deadline = time.monotonic() + 20
    while not resume.exists():
        if time.monotonic() > deadline:
            raise RuntimeError("review coordination timed out")
        time.sleep(0.01)
    return result
symbols.build_symbol_bundle = pause_after_build
raise SystemExit(symbols._generate_staged(Path(sys.argv[2])))
'''


def staged_write_probe() -> dict:
    with tempfile.TemporaryDirectory(prefix="f0011-staging-recheck-") as temporary:
        base = Path(temporary)
        root, outside = base / "product", base / "outside"
        shutil.copytree(REPO / "scripts/kg/tests/fixtures/explore", root)
        shutil.copytree(REPO / "planning-mds/schemas/kg-source", root / "planning-mds/schemas/kg-source")
        (root / ".gitignore").write_text(".kg-state/\n")
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        outside.mkdir()
        for name in ["symbol-index.json", "receipt.json", "keep.txt"]:
            (outside / name).write_text("REVIEW-SENTINEL")
        before = {path.name: path.read_bytes() for path in outside.iterdir()}
        ready, resume = base / "ready", base / "resume"
        child_exit = None

        def extract_with_race(product: Path, staging: Path, deadline: float) -> None:
            nonlocal child_exit
            process = subprocess.Popen(
                [sys.executable, "-c", CHILD, str(REPO / "scripts/kg"), str(staging), str(ready), str(resume)],
                cwd=root, env={**os.environ, "NEBULA_PRODUCT_ROOT": str(root)},
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            try:
                end = min(deadline, time.monotonic() + 20)
                while not ready.exists():
                    if process.poll() is not None or time.monotonic() > end:
                        raise RuntimeError("extractor did not reach review barrier")
                    time.sleep(0.01)
                # A second same-user actor changes the name after the child's
                # initial path check and input read, but before output writes.
                staging.rename(staging.with_name("staging-held-by-review"))
                staging.symlink_to(outside, target_is_directory=True)
                resume.write_text("continue")
                _out, err = process.communicate(timeout=20)
                child_exit = process.returncode
                if child_exit:
                    raise RuntimeError(f"extractor failed: {err[-500:]}")
            finally:
                if process.poll() is None:
                    process.kill()
                    process.wait()

        original = index_cache._extract
        try:
            index_cache._extract = extract_with_race
            snapshot = references.load_snapshot(root, deadline=time.monotonic() + 10)
            result = index_cache.current_generation(root, snapshot)
        finally:
            index_cache._extract = original
        after = {path.name: path.read_bytes() for path in outside.iterdir()}
        overwritten = sorted(name for name, data in before.items() if after.get(name) != data)
        return {
            "child_exit": child_exit,
            "refresh_status": result.status,
            "diagnostic": result.problem.code if result.problem else None,
            "external_files_overwritten": overwritten,
            "unrelated_file_preserved": after.get("keep.txt") == before["keep.txt"],
            "reproduced": bool(overwritten),
            "scope": "Temporary product and temporary sibling only; no existing user data touched",
        }


def main() -> None:
    source_files = ["scripts/kg/index_cache.py", "scripts/kg/evaluation_protocol.py", "scripts/kg/symbols.py",
                    "scripts/kg/extraction_contract.py", "scripts/kg/explore.py",
                    "scripts/kg/tests/test_index_cache.py", "scripts/kg/tests/test_evaluation_protocol.py"]
    reviewed_hashes = {name: hashlib.sha256((REPO / name).read_bytes()).hexdigest() for name in source_files}
    run = REPO / "planning-mds/operations/evidence/runs/2026-12-25-6a332607"
    done = subprocess.run(
        [sys.executable, str(run / "artifacts/g3-review-2026-12-27/reproduce.py")],
        cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, check=True,
    )
    original = json.loads(done.stdout)
    assert original["F0011-R01"]["reproduced"] is False
    assert original["F0011-R02"]["valid_answer_accepted"] is True
    assert original["F0011-R02"]["string_ADR_numbers_accepted"] is False
    assert original["F0011-R02"]["extra_field_accepted"] is False
    assert original["real_checkout_enabled"] is False
    residual = staged_write_probe()
    assert reviewed_hashes == {name: hashlib.sha256((REPO / name).read_bytes()).hexdigest() for name in source_files}
    print(json.dumps({
        "base_commit": original["reviewed_commit"],
        "branch": subprocess.check_output(["git", "-C", str(REPO), "branch", "--show-current"]).decode().strip(),
        "reviewed_worktree_sha256": reviewed_hashes,
        "original_reproductions": original,
        "F0011-R03": residual,
    }, indent=2))


if __name__ == "__main__":
    main()
