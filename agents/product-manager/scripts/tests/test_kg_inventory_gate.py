"""Exercise the real dated validator boundary with current Git/graph evidence."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import date

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts/kg"))
import kg_common as kg
import reconcile

spec = importlib.util.spec_from_file_location("kg_inventory_validator", ROOT / "agents/product-manager/scripts/validate-feature-evidence.py")
validator = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = validator
spec.loader.exec_module(validator)


def test_dated_inventory_gate_uses_explicit_root_and_rejects_forged_or_excluded_scope(tmp_path):
    tool = tmp_path / "scripts/kg/reconcile.py"
    tool.parent.mkdir(parents=True)
    shutil.copy(ROOT / "scripts/kg/reconcile.py", tool)
    graph_dir = tmp_path / "planning-mds/knowledge-graph"
    graph_dir.mkdir(parents=True)
    docs = {"canonical-nodes.yaml": {"capabilities": [{"id": "capability:x"}]},
        "feature-mappings.yaml": {"features": [{"id": "feature:F0001", "affects": ["capability:x"]}]},
        "code-index.yaml": {"node_bindings": [{"id": "capability:x", "paths": {"tooling": ["scripts/*.py"]}}]},
        "solution-ontology.yaml": {}}
    for name, data in docs.items():
        (graph_dir / name).write_text(json.dumps(data))
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "add", "."], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=Fixture", "-c", "user.email=f@example.invalid", "commit", "-qm", "before"], check=True)
    base = subprocess.check_output(["git", "-C", str(tmp_path), "rev-parse", "HEAD"], text=True).strip()
    (tmp_path / "scripts/new.py").write_text("# mapped source\n")
    run = tmp_path / "planning-mds/operations/evidence/runs/fixture"
    (run / "artifacts").mkdir(parents=True)
    with kg.selected_root(tmp_path):
        inventory = reconcile.build_inventory(base, "WORKTREE", kg.load_bundle(), plan_snapshot=None)
    path = run / "artifacts/kg-reconciliation.json"
    path.write_text(json.dumps(inventory))
    row = validator.RegistryRow("Active", "F0001", {})
    manifest = {"contract_effective_date": "2026-12-05", "scm": {"base_ref": base}, "run_id": "fixture"}
    def check(data=manifest):
        result = validator.Result("G7", tmp_path, date(2026, 12, 5))
        validator.validate_kg_inventory(row, data, run, "G7", result)
        return result
    # Ambient kg root is the framework, deliberately unlike explicit product.
    assert kg.REPO_ROOT != tmp_path
    assert not check().errors
    path.write_text(json.dumps({**inventory, "head": "HEAD", "paths": []}))
    assert check().errors[0].rule_id == "kg_changed_path_inventory_fails"
    assert not check({**manifest, "contract_effective_date": "2026-07-11"}).errors
    path.write_text(json.dumps(inventory))
    assert check({**manifest, "scm": {"base_ref": "not-a-revision"}}).errors
    # A consumer that bumped its framework pin before adopting the KG tooling is
    # verified with the framework reconciler rather than blocked at G7.
    tool.unlink()
    with kg.selected_root(tmp_path):
        path.write_text(json.dumps(reconcile.build_inventory(base, "WORKTREE", kg.load_bundle(), plan_snapshot=None)))
    fallback = check()
    assert not fallback.errors
    assert [w.rule_id for w in fallback.warnings] == ["kg_inventory_framework_reconciler"]
    shutil.copy(ROOT / "scripts/kg/reconcile.py", tool)
    path.write_text(json.dumps(inventory))
    docs["feature-mappings.yaml"] = {"features": [], "coverage": {"excluded_features": [{"id": "feature:F0001"}]}}
    (graph_dir / "feature-mappings.yaml").write_text(json.dumps(docs["feature-mappings.yaml"]))
    with kg.selected_root(tmp_path):
        inventory = reconcile.build_inventory(base, "WORKTREE", kg.load_bundle(), plan_snapshot=None)
    path.write_text(json.dumps(inventory))
    assert "not discoverable" in check().errors[0].message
