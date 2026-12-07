import copy
import json
from pathlib import Path
import subprocess
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import kg_common as kg
import reconcile


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.setattr(kg, "REPO_ROOT", tmp_path)
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=tmp_path, text=True).strip()
    git("init", "-q")
    git("config", "user.email", "fixture@example.invalid")
    git("config", "user.name", "Fixture")
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts/old.py").write_text("# original\n")
    git("add", ".")
    git("commit", "-qm", "before")
    return tmp_path, git("rev-parse", "HEAD"), git


def bundle(patterns):
    return {"bindings": {"capability:test": {"id": "capability:test", "declared_paths": [{"pattern": p} for p in patterns]}}, "all_nodes": {}}


def test_reconcile_actual_worktree_paths_and_reject_forged_coverage(repo):
    root, base, git = repo
    (root / "scripts/new.py").write_text("# actual source\n")
    graph = bundle(["scripts/*.py"])
    result = reconcile.build_inventory(base, "WORKTREE", graph, plan_snapshot=None)
    assert result["complete"] and result["paths"][0]["path"] == "scripts/new.py"
    assert result["plan_snapshot"]["confidence"] == "unknown"
    assert reconcile.verify_inventory(result, graph) == []
    forged = {**result, "head": "HEAD", "paths": []}
    assert reconcile.verify_inventory(forged, graph, expected_base=base)
    with pytest.raises(ValueError, match="WORKTREE"):
        reconcile.build_inventory("HEAD", "HEAD", graph, plan_snapshot=None)
    tampered = copy.deepcopy(result)
    tampered["paths"] = []
    assert reconcile.verify_inventory(tampered, graph)
    (root / "scripts/another.py").write_text("# later\n")
    assert reconcile.verify_inventory(result, graph)


def test_unmapped_exemption_needs_resolving_evidence(repo):
    root, base, git = repo
    (root / "scripts/new.py").write_text("# helper\n")
    assert not reconcile.build_inventory(base, "WORKTREE", bundle([]), plan_snapshot=None)["complete"]
    (root / "approval.md").write_text("Fixture approver accepts generated helper exclusion")
    disposition = {"scripts/new.py": {"disposition": "exempt", "rationale": "generated fixture", "owner": "QE", "approver": "PM", "evidence": "approval.md"}}
    result = reconcile.build_inventory(base, "WORKTREE", bundle([]), plan_snapshot=None, dispositions=disposition)
    assert result["complete"]
    (root / "approval.md").unlink()
    assert reconcile.verify_inventory(result, bundle([]))


def test_deletion_removes_exact_binding_but_does_not_ban_wildcard(repo):
    root, base, git = repo
    (root / "scripts/old.py").unlink()
    assert not reconcile.build_inventory(base, "WORKTREE", bundle(["scripts/old.py"]), plan_snapshot=None)["complete"]
    assert reconcile.build_inventory(base, "WORKTREE", bundle(["scripts/*.py"]), plan_snapshot=None)["complete"]


def test_rename_detects_stale_exact_path(repo):
    root, base, git = repo
    git("mv", "scripts/old.py", "scripts/renamed.py")
    result = reconcile.build_inventory(base, "WORKTREE", bundle(["scripts/old.py", "scripts/renamed.py"]), plan_snapshot=None)
    assert not result["complete"] and result["paths"][0]["previous_path"] == "scripts/old.py"


def test_observed_prebuild_capture_and_cli_inventory(repo, monkeypatch, capsys):
    root, base, git = repo
    graph_dir = root / "planning-mds/knowledge-graph"
    graph_dir.mkdir(parents=True)
    for name in ["canonical-nodes.yaml", "feature-mappings.yaml", "code-index.yaml"]:
        (graph_dir / name).write_text("version: 1\n")
    monkeypatch.setattr(kg, "KG_DIR", graph_dir)
    monkeypatch.setattr(kg, "load_bundle", lambda: bundle(["scripts/*.py"]))
    output = root / "planning-mds/operations/evidence/runs/fixture/artifacts/prebuild.json"
    monkeypatch.setattr(sys, "argv", ["reconcile.py", "--capture-prebuild", str(output)])
    assert reconcile.main() == 0
    receipt = json.loads(output.read_text())
    assert receipt["base_commit"] == base and len(receipt["files"]) == 3
    (root / "scripts/new.py").write_text("# change\n")
    inventory = reconcile.build_inventory(base, "WORKTREE", bundle(["scripts/*.py"]), plan_snapshot=str(output.relative_to(root)))
    assert inventory["plan_snapshot"]["confidence"] == "recorded-pre-build"
    dest = output.with_name("inventory.json")
    monkeypatch.setattr(sys, "argv", ["reconcile.py", "--base", base, "--head", "WORKTREE", "--output", str(dest)])
    assert reconcile.main() == 0 and json.loads(dest.read_text())["complete"]
    monkeypatch.setattr(sys, "argv", ["reconcile.py", "--base", "no-such-revision", "--head", "WORKTREE"])
    assert reconcile.main() == 2


def test_completed_feature_needs_discoverable_mapping_or_migration_approval(repo):
    root, base, git = repo
    graph = bundle(["scripts/*.py"])
    graph["mappings"] = {"features": [], "coverage": {"excluded_features": [{"id": "feature:F0001"}]}}
    assert reconcile.verify_feature_discoverability("F0001", graph)
    graph["mappings"]["features"] = [{"id": "feature:F0001", "affects": ["capability:test"]}]
    assert reconcile.verify_feature_discoverability("F0001", graph) == []
    graph["mappings"]["features"] = []
    (root / "approval.md").write_text("PM approves fixture migration; QE owns follow-up")
    waiver = {"rationale": "migration", "owner": "QE", "follow_up": "fixture-1", "approver": "PM", "evidence": "approval.md"}
    assert reconcile.verify_feature_discoverability("F0001", graph, waiver) == []
    del waiver["follow_up"]
    assert reconcile.verify_feature_discoverability("F0001", graph, waiver)
