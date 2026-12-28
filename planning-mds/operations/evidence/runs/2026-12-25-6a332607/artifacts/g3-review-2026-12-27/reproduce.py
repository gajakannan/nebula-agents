#!/usr/bin/env python3
"""Offline F0011 review probes. All mutations are confined to temporary fixtures.

Run from nebula-agents:
  python3 planning-mds/operations/evidence/runs/2026-12-25-6a332607/artifacts/g3-review-2026-12-27/reproduce.py
"""
from __future__ import annotations

import ast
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
import evaluation_protocol as evaluation
import explore
import index_cache
import references
import source_snippets


def main() -> None:
    frozen = REPO / "planning-mds/operations/evidence/runs/2026-12-25-6a332607/artifacts/s0001"
    tasks = json.loads((frozen / "tasks.json").read_text())
    key = json.loads((frozen / "answer-key.json").read_text())
    anchors = []
    for label, entry in {**key["tasks"], **key["cases"]}.items():
        for anchor in entry["sources"]:
            repo = REPO if anchor["repository"] == "nebula-agents" else REPO.parent / anchor["repository"]
            revision = tasks["snapshots"][anchor["repository"]]
            data = subprocess.check_output(["git", "-C", str(repo), "show", f"{revision}:{anchor['path']}"])
            hash_matches = hashlib.sha256(data).hexdigest() == anchor["file_sha256"]
            line_matches = anchor["symbol"] in data.decode().splitlines()[anchor["line"] - 1]
            ast_matches = None
            if anchor["path"].endswith(".py"):
                ast_matches = any(
                    isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                    and node.name == anchor["symbol"]
                    and (node.lineno, node.end_lineno) == (anchor["line"], anchor["end_line"])
                    for node in ast.walk(ast.parse(data))
                )
            assert hash_matches and line_matches and ast_matches is not False
            anchors.append({"case": label, **anchor, "hash_matches": hash_matches,
                            "declaration_line_matches": line_matches, "python_ast_range_matches": ast_matches})

    entry = key["tasks"]["FF-1"]
    valid = {check["field"]: check["expected"] for check in entry["checks"]}
    wrong_types = {**valid, "governing_decisions": ["1", "2", "3", "4"]}
    extra_field = {**valid, "unexpected_field": "not allowed by the task prompt"}
    results = {
        "reviewed_commit": subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"]).decode().strip(),
        "frozen_protocol": evaluation.verify(frozen / "protocol-v1.json"),
        "source_anchors": anchors,
        "F0011-R02": {
            "valid_answer_accepted": evaluation.score(entry, valid)["accepted"],
            "string_ADR_numbers_accepted": evaluation.score(entry, wrong_types)["accepted"],
            "extra_field_accepted": evaluation.score(entry, extra_field)["accepted"],
        },
    }
    with tempfile.TemporaryDirectory(prefix="f0011-g3-review-") as scratch:
        base = Path(scratch)
        root = base / "product"
        shutil.copytree(REPO / "scripts/kg/tests/fixtures/explore", root)
        shutil.copytree(REPO / "planning-mds/schemas/kg-source", root / "planning-mds/schemas/kg-source")
        (root / ".gitignore").write_text(".kg-state/\nhidden.txt\n")
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        (root / "hidden.txt").write_text("IGNORED-SENTINEL")
        (root / ".env.review").write_text("DENIED-SENTINEL")
        (root / "excluded.txt").write_text("AGENTIGNORE-SENTINEL")
        (root / ".agentignore").write_text("/excluded.txt\n")
        outside_source = base / "outside.py"
        outside_source.write_text("OUTSIDE-SENTINEL")
        (root / "linked.py").symlink_to(outside_source)
        refused = {}
        for rel in ["hidden.txt", ".env.review", "excluded.txt", "linked.py", "../outside.py"]:
            try:
                source_snippets.load_source(root, rel)
                refused[rel] = "UNEXPECTEDLY_READABLE"
            except source_snippets.SourceProblem as problem:
                refused[rel] = problem.code
        assert set(refused.values()) == {"path_forbidden"}
        results["source_refusal_controls"] = refused
        assert not explore.enabled(root)
        results["fresh_fixture_default_enabled"] = explore.enabled(root)
        results["real_checkout_enabled"] = explore.enabled(REPO)

        outside = base / "outside-cache"
        outside.mkdir()
        for i in range(3):
            folder = outside / f"unrelated-{i}"
            folder.mkdir()
            (folder / "keep.txt").write_text("review-only sentinel")
        state = index_cache.state_folder(root)
        (state / "generations").symlink_to(outside, target_is_directory=True)
        snapshot = references.load_snapshot(root, deadline=time.monotonic() + 10)
        before = sorted(path.name for path in outside.iterdir())
        generation = index_cache.current_generation(root, snapshot)
        after = sorted(path.name for path in outside.iterdir())
        deleted = [name for name in before if not (outside / name / "keep.txt").exists()]
        results["F0011-R01"] = {
            "refresh_status": generation.status,
            "external_directory_before": before,
            "external_directory_after": after,
            "unrelated_external_directories_deleted": deleted,
            "reproduced": generation.status == "current" and bool(deleted),
            "scope": "Temporary fixture and temporary sibling only; real checkout configuration unchanged",
        }
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
