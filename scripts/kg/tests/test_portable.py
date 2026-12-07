import json
import os
from pathlib import Path
import subprocess
import sys

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import portable
import kg_common as kg


def fixture(tmp_path, suffixes):
    index = tmp_path / "planning-mds/knowledge-graph/code-index.yaml"
    index.parent.mkdir(parents=True)
    for suffix in suffixes:
        (tmp_path / ("bound" + suffix)).write_text("// fixture\n" if suffix != ".py" else "# fixture\n")
    index.write_text(yaml.safe_dump({"node_bindings": [{"id": "capability:x", "paths": {"tooling": {"extractors": ["bound" + s for s in suffixes]}}}]}))
    return index


def test_nested_mixed_bindings_require_real_tools_and_mcp_cli_fallback(tmp_path, monkeypatch):
    fixture(tmp_path, [".py", ".ts", ".cs"])
    monkeypatch.setattr(portable.shutil, "which", lambda name: "/usr/bin/python3" if name == "python3" else None)
    result = portable.check(tmp_path, mcp_available=False)
    assert result["required_languages"] == ["csharp", "python", "typescript"]
    assert not result["ready"] and not result["global_configuration_changed"]
    assert "--view routing" in result["cli_fallback"]
    assert result["extraction_completeness"] == "unknown-or-stale"


def test_python_only_root_and_current_process_selection(tmp_path):
    fixture(tmp_path, [".py"])
    assert portable.check(tmp_path)["ready"]
    previous = kg.REPO_ROOT
    with kg.selected_root(tmp_path):
        assert kg.REPO_ROOT == tmp_path and kg.KG_DIR == tmp_path / "planning-mds/knowledge-graph"
    assert kg.REPO_ROOT == previous


def test_cold_cli_all_launch_contexts_and_malformed_binding_privacy(tmp_path):
    index = fixture(tmp_path, [".py"])
    script = Path(portable.__file__).resolve()
    contexts = [tmp_path, tmp_path.parent, script.parents[2]]
    for cwd in contexts:
        result = subprocess.run([sys.executable, str(script), "--product-root", str(tmp_path), "--mcp-unavailable"], cwd=cwd,
            env={**os.environ, "NEBULA_PRODUCT_ROOT": str(tmp_path)}, capture_output=True, text=True)
        assert result.returncode == 0 and json.loads(result.stdout)["product_root"] == str(tmp_path)
    index.write_text("node_bindings: [\n PRIVATE_BODY_MARKER: @\n")
    result = subprocess.run([sys.executable, str(script), "--product-root", str(tmp_path)], capture_output=True, text=True)
    assert result.returncode == 2 and len(result.stderr.encode()) < 150
    assert "PRIVATE_BODY_MARKER" not in result.stderr and "Traceback" not in result.stderr
