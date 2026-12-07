"""Regressions for the F0010 post-merge review findings."""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

KG = Path(__file__).resolve().parents[1]
PRODUCT = KG.parents[1]
sys.path.insert(0, str(KG))
import extraction_contract as contract
import kg_common as kg
import reconcile
import routing


def test_trailing_globstar_selects_files_on_every_python(tmp_path):
    (tmp_path / "pkg/sub").mkdir(parents=True)
    (tmp_path / "pkg/top.py").write_text("")
    (tmp_path / "pkg/sub/deep.py").write_text("")
    found = {p.relative_to(tmp_path).as_posix() for p in kg.glob_paths(tmp_path, "pkg/**")}
    assert {"pkg/top.py", "pkg/sub/deep.py", "pkg/sub"} <= found
    assert contract.membership(tmp_path, "pkg/**") == ["pkg/sub/deep.py", "pkg/top.py"]


def test_toolchain_version_is_provenance_not_freshness(tmp_path):
    source = tmp_path / "planning-mds/knowledge-graph"
    source.mkdir(parents=True)
    outputs = {tmp_path / rel: b"x\n" for rel in contract.TRACKED}
    manifest = tmp_path / contract.MANIFEST
    contract.publish_generation(outputs, manifest, tmp_path,
                                toolchains={"python3": "Python 3.12.9", "node": "v22.1.0"})
    assert contract.verify_generation(manifest, tmp_path) == []
    data = json.loads(manifest.read_text())
    data["toolchains"]["ruby"] = "3"
    manifest.write_text(json.dumps(data))
    assert contract.verify_generation(manifest, tmp_path) == ["invalid extraction toolchain identity"]


@pytest.fixture
def ranked(tmp_path, monkeypatch):
    monkeypatch.setattr(kg, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(kg, "KG_DIR", tmp_path / "planning-mds/knowledge-graph")
    files = {"src/core.py": "class Core:\n    def a(self):\n        pass\n    def b(self):\n        pass\n",
             "src/zeta.py": "def z():\n    pass\n",
             "tests/test_core.py": "def test_a():\n    pass\n",
             "lib/dep.py": "def d():\n    pass\n"}
    hashes = {}
    for rel, text in files.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(text)
        hashes[rel] = __import__("hashlib").sha256(text.encode()).hexdigest()
    sym = lambda rel, sid, a, b: {"id": sid, "file": rel, "line": a, "end_line": b}
    by_file = {"src/core.py": [sym("src/core.py", "core.b", 4, 5), sym("src/core.py", "core.a", 2, 3),
                               sym("src/core.py", "core.Core", 1, 5)],
               "src/zeta.py": [sym("src/zeta.py", "zeta.z", 1, 2)],
               "tests/test_core.py": [sym("tests/test_core.py", "t.a", 1, 2)],
               "lib/dep.py": [sym("lib/dep.py", "dep.d", 1, 2)]}
    return {"all_nodes": {"feature:F0001": {"id": "feature:F0001", "affects": ["capability:core"],
                                            "depends_on": ["capability:dep"]}},
            "bindings": {"capability:core": {"declared_paths": [{"pattern": "src/*.py"}, {"pattern": "tests/*.py"}]},
                         "capability:dep": {"declared_paths": [{"pattern": "lib/dep.py"}]}},
            "symbols": {"summary": {"file_hashes": hashes}}, "symbols_by_file": by_file}


def test_routes_rank_relevance_not_alphabet(ranked):
    files = [r["file"] for r in routing.build_routes("F0001", ranked, max_items=None)["routes"]]
    assert files == ["src/core.py", "src/zeta.py", "tests/test_core.py", "lib/dep.py"]


def test_budget_keeps_outer_ranges_of_top_routes_before_dropping_files(ranked):
    payload = routing.build_routes("F0001", ranked, max_items=6)
    shown = {r["file"]: [s["id"] for s in r["symbols"]] for r in payload["routes"]}
    assert "tests/test_core.py" not in shown and "lib/dep.py" not in shown
    assert shown["src/core.py"][0] == "core.Core"          # class kept before its methods
    assert not payload["complete"] and payload["omitted"]["routes"] == 2
    final = json.loads(routing.serialize_bounded(payload))
    lines = [s["line"] for s in final["routes"][0]["symbols"]]
    assert lines == sorted(lines)                          # presented in source order


def test_planning_recall_scores_existing_modified_files_only():
    docs = {"feature-mappings.yaml": {"features": [{"id": "feature:F0001", "affects": ["capability:x"]}],
                                      "stories": [{"id": "story:F0001-S0001", "feature": "feature:F0001",
                                                   "affects": ["capability:y"]}]},
            "code-index.yaml": {"node_bindings": [{"id": "capability:x", "paths": {"t": ["src/x/*.py"]}},
                                                  {"id": "capability:y", "paths": {"t": ["src/y.py"]}}]}}
    records = [{"path": "src/x/a.py", "change": "M"}, {"path": "src/y.py", "change": "M"},
               {"path": "src/other.py", "change": "M"}, {"path": "src/x/new.py", "change": "A"},
               {"path": "src/renamed.py", "previous_path": "src/x/old.py", "change": "R"}]
    result = reconcile.planning_recall(docs, "F0001", records)
    assert result["planning_recall"] == 0.75 and result["missed"] == ["src/other.py"]
    assert reconcile.planning_recall(docs, "F0002", records)["planning_recall"] is None


def _run_lookup(cwd: Path, root: Path):
    env = {**os.environ, "NEBULA_PRODUCT_ROOT": str(root)}
    return subprocess.run([sys.executable, str(KG / "lookup.py"), "--help"], cwd=cwd, env=env,
                          capture_output=True, text=True)


def test_ambient_root_for_another_product_is_refused_inside_own_repo(tmp_path):
    other = tmp_path / "other"
    (other / "planning-mds/knowledge-graph").mkdir(parents=True)
    refused = _run_lookup(PRODUCT, other)
    assert refused.returncode != 0 and "Refusing to read or write another product" in refused.stderr
    assert _run_lookup(tmp_path, other).returncode == 0       # explicit cross-product use from outside
    assert _run_lookup(PRODUCT, PRODUCT).returncode == 0  # matching selection


def test_directories_matched_by_globstar_are_not_binding_gaps(ranked):
    ranked["bindings"]["capability:core"]["declared_paths"] = [{"pattern": "src/**"}]
    payload = routing.build_routes("F0001", ranked, max_items=None)
    assert payload["binding_gaps"] == 0
    assert {"src/core.py", "src/zeta.py"} <= {r["file"] for r in payload["routes"]}


def test_stale_prebuilt_csharp_extractor_is_not_used(tmp_path, monkeypatch):
    import symbols
    root = tmp_path / "csharp-symbols"
    dll = root / "bin/Release/net10.0/CSharpSymbols.dll"
    dll.parent.mkdir(parents=True)
    (root / "CSharpSymbols.csproj").write_text("<Project/>")
    (root / "Program.cs").write_text("")
    dll.write_text("")
    monkeypatch.setattr(symbols, "CS_EXTRACTOR_ROOT", root)
    monkeypatch.setattr(symbols.shutil, "which", lambda _: "/usr/bin/dotnet")
    os.utime(dll, (1, 1))                                  # built before its sources
    assert symbols.CsExtractor().command[1] == "run"
    os.utime(dll, None)
    os.utime(root / "Program.cs", (1, 1))
    os.utime(root / "CSharpSymbols.csproj", (1, 1))
    assert symbols.CsExtractor().command == ["/usr/bin/dotnet", str(dll)]


def test_target_specific_node_outranks_one_every_feature_shares(ranked):
    # The shared file wins every other tie-break: exact path and a one-file binding.
    root = routing.kg.REPO_ROOT
    (root / "shared").mkdir()
    (root / "shared/auth.py").write_text("def check():\n    pass\n")
    ranked["all_nodes"]["feature:F0001"]["affects"] = ["capability:core", "capability:authz"]
    ranked["bindings"]["capability:authz"] = {"declared_paths": [{"pattern": "shared/auth.py"}]}
    for n in range(2, 6):          # authz is cross-cutting: every feature references it
        ranked["all_nodes"][f"feature:F000{n}"] = {"id": f"feature:F000{n}", "affects": ["capability:authz"]}
    files = [r["file"] for r in routing.build_routes("F0001", ranked, max_items=None)["routes"]]
    assert files.index("src/core.py") < files.index("shared/auth.py")
    assert files.index("src/zeta.py") < files.index("shared/auth.py")


def test_coverage_hashes_ignore_git_ignored_local_artifacts(tmp_path, monkeypatch):
    import validate
    (tmp_path / "app/__pycache__").mkdir(parents=True)
    (tmp_path / "app/main.py").write_text("x = 1\n")
    (tmp_path / "app/__pycache__/main.cpython-314.pyc").write_bytes(b"\0")
    (tmp_path / "app/local.log").write_text("noise\n")
    (tmp_path / ".gitignore").write_text("*.log\n")
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    monkeypatch.setattr(validate, "REPO_ROOT", tmp_path)
    entry = validate.build_freshness_entry(["app"])
    assert entry["source_paths"] == ["app/main.py"]
    (tmp_path / "app/__pycache__/main.cpython-314.pyc").unlink()
    (tmp_path / "app/local.log").unlink()
    assert validate.build_freshness_entry(["app"])["source_hash"] == entry["source_hash"]
