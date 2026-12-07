from pathlib import Path
import sys
import json
import subprocess
import pytest
import importlib.util
import shutil
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import kg_generation_receipts as receipts


def test_reuse_requires_success_identity_stage_inputs_and_outputs():
    r = {"run_id": "run1", "stage": "G7", "operation": "kg-compile", "ok": True,
         "fingerprint": "abc", "outputs": {"code-index": "sha"}}
    args = ("run1", "G7", "kg-compile", "abc", {"code-index": "sha"})
    assert receipts.eligible_receipt(*args, receipts=[r]) == r
    for patch in [{"run_id": "run2"}, {"stage": "G8"}, {"operation": "validate-final"},
                  {"ok": False}, {"fingerprint": "changed"}, {"outputs": {"code-index": "changed"}}]:
        assert receipts.eligible_receipt(*args, receipts=[{**r, **patch}]) is None


def test_wrapper_reuses_only_exact_compile_and_reexecutes_failure(tmp_path, monkeypatch):
    run = tmp_path / "run"
    run.mkdir()
    state = ["a"]
    monkeypatch.setattr(receipts, "compile_fingerprint", lambda root, argv: (state[0], {"out": state[0]}))
    calls = []
    def execute():
        calls.append(1)
        return {"ok": True, "exit_code": 0}
    argv = ["python3", str(tmp_path / "scripts/kg/compile.py")]
    kwargs = dict(root=tmp_path, run_folder=run, stage="G7", run_id="run1", argv=argv, execute=execute)
    op = {"run": {"id": "kg-compile"}}
    assert receipts.run_compile(op, **kwargs)["ok"]
    assert receipts.run_compile(op, **kwargs)["reused"]
    assert len(calls) == 1
    state[0] = "b"
    receipts.run_compile(op, **kwargs)
    assert len(calls) == 2
    receipts.run_compile({"run": {"id": "kg-validate-closeout"}}, **kwargs)
    receipts.run_compile(op, **{**kwargs, "argv": argv + ["--source", "other"]})
    assert len(calls) == 4
    state[0] = "c"
    failed = lambda: {"ok": False, "exit_code": 1}
    receipts.run_compile(op, **{**kwargs, "execute": failed})
    receipts.run_compile(op, **kwargs)
    assert len(calls) == 5


def test_forged_disk_receipt_cannot_authorize_reuse_or_write_through_symlink(tmp_path, monkeypatch):
    run = tmp_path / "run"
    (run / "artifacts").mkdir(parents=True)
    monkeypatch.setattr(receipts, "compile_fingerprint", lambda root, argv: ("fake", {"out": "stale"}))
    (run / "artifacts/kg-generation-receipts.jsonl").write_text(json.dumps({"run_id": "r", "stage": "G7", "operation": "kg-compile", "ok": True, "fingerprint": "fake", "outputs": {"out": "stale"}}) + "\n")
    calls = []
    kwargs = dict(root=tmp_path, run_folder=run, stage="G7", run_id="r",
                  argv=["python3", str(tmp_path / "scripts/kg/compile.py")], execute=lambda: calls.append(1) or {"ok": True})
    receipts.run_compile({"run": {"id": "kg-compile"}}, **kwargs)
    assert calls == [1]
    (run / "commands.log").unlink()
    victim = tmp_path / "victim"
    victim.write_text("original")
    (run / "commands.log").symlink_to(victim)
    with pytest.raises(ValueError):
        receipts.run_compile({"run": {"id": "kg-compile"}}, **kwargs)
    assert victim.read_text() == "original"


def test_fingerprint_tracks_external_binding_membership_and_schema(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=Fixture", "-c", "user.email=f@example.invalid", "commit", "--allow-empty", "-qm", "fixture"], check=True)
    (tmp_path / ".gitattributes").write_text("")
    for rel in ["planning-mds/kg-source", "planning-mds/schemas/kg-source", "scripts/kg", "planning-mds/features", "planning-mds/knowledge-graph", "engine/src"]:
        (tmp_path / rel).mkdir(parents=True)
    for name in ["canonical-nodes.yaml", "feature-mappings.yaml", "code-index.yaml", "solution-ontology.yaml"]:
        (tmp_path / "planning-mds/knowledge-graph" / name).write_text("{}")
    for name in ["REGISTRY.md", "ROADMAP.md"]:
        (tmp_path / "planning-mds/features" / name).write_text("tracker")
    source = tmp_path / "engine/src/Bound.cs"
    source.write_text("class Bound {}")
    before = receipts.compile_fingerprint(tmp_path, ["python3", "compile.py"])
    assert before is not None
    source.unlink()
    assert receipts.compile_fingerprint(tmp_path, ["python3", "compile.py"])[0] != before[0]
    (tmp_path / "planning-mds/schemas/kg-source/node.schema.json").write_text("{}")
    changed = receipts.compile_fingerprint(tmp_path, ["python3", "compile.py"])
    assert changed[0] != before[0]


def test_typed_runner_repeated_generation_reuses_only_same_process_stage(tmp_path):
    """Exercise real typed subprocess execution, beyond a helper-only PASS fixture."""
    scripts = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location("kg_reuse_driver", scripts / "run-gate.py")
    driver = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(driver)
    specs = tmp_path / "spec"
    shutil.copytree(scripts / "tests/fixtures/action-specs/driver", specs)
    contract = yaml.safe_load((specs / "_contract.yaml").read_text())
    contract["active_version"] = "2026-12-05"
    (specs / "_contract.yaml").write_text(yaml.safe_dump(contract))
    action = yaml.safe_load((specs / "drive.yaml").read_text())
    action["gates"] = [{"id": "G0", "title": "compile", "role": "architect", "operations": [{"run": {
        "id": "kg-compile", "argv": [sys.executable, "{NEBULA_PRODUCT_ROOT}/scripts/kg/compile.py"], "cwd": "product"}}]}]
    (specs / "drive.yaml").write_text(yaml.safe_dump(action))
    root = tmp_path / "product"
    root.mkdir()
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    subprocess.run(["git", "-C", str(root), "-c", "user.name=Fixture", "-c", "user.email=f@example.invalid", "commit", "--allow-empty", "-qm", "before"], check=True)
    (root / ".gitattributes").write_text("")
    for rel in ["scripts/kg", "planning-mds/knowledge-graph", "planning-mds/features"]:
        (root / rel).mkdir(parents=True)
    for name in ["canonical-nodes.yaml", "feature-mappings.yaml", "code-index.yaml", "solution-ontology.yaml"]:
        (root / "planning-mds/knowledge-graph" / name).write_text("{}")
    for name in ["REGISTRY.md", "ROADMAP.md"]:
        (root / "planning-mds/features" / name).write_text("tracker")
    (root / "scripts/kg/compile.py").write_text("from pathlib import Path\np=Path('counter');p.write_text(str(int(p.read_text())+1) if p.exists() else '1')\n")
    run = root / "run"
    run.mkdir()
    kwargs = dict(spec_dir=specs, action="drive", stage="G0", product_root=root, feature_id="F0010", slug="fixture", run_id="2026-12-05-aaaaaaaa", run_folder=run)
    assert driver.run_stage(**kwargs)["status"] == "pass"
    assert driver.run_stage(**kwargs, force=True)["status"] == "pass"
    # The first runner call creates lifecycle log membership after generation;
    # the second correctly invalidates it. Only the stable third request reuses.
    assert (root / "counter").read_text() == "2"
    assert driver.run_stage(**kwargs, force=True)["status"] == "pass"
    assert (root / "counter").read_text() == "2"
    assert "kg-generation-reuse" in (run / "commands.log").read_text()


def test_generation_fingerprint_tolerates_symlinks(tmp_path):
    for rel in ["planning-mds/kg-source", "planning-mds/schemas/kg-source", "scripts/kg",
                "planning-mds/features", "planning-mds/knowledge-graph", "node_modules/.bin"]:
        (tmp_path / rel).mkdir(parents=True)
    for name in ["canonical-nodes.yaml", "feature-mappings.yaml", "code-index.yaml", "solution-ontology.yaml"]:
        (tmp_path / "planning-mds/knowledge-graph" / name).write_text("{}")
    for name in ["REGISTRY.md", "ROADMAP.md"]:
        (tmp_path / "planning-mds/features" / name).write_text("")
    (tmp_path / ".gitattributes").write_text("")
    (tmp_path / "node_modules/.bin/tool").symlink_to("../x")
    (tmp_path / "docs-link").symlink_to("planning-mds")
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=F", "-c", "user.email=f@example.invalid",
                    "commit", "-q", "--allow-empty", "-m", "x"], check=True)
    first = receipts.compile_fingerprint(tmp_path, ["python3", "scripts/kg/compile.py"])
    assert first is not None
    (tmp_path / "docs-link").unlink()
    (tmp_path / "docs-link").symlink_to("scripts")
    assert receipts.compile_fingerprint(tmp_path, ["python3", "scripts/kg/compile.py"])[0] != first[0]
