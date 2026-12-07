import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import kg_common as kg
import routing
import mcp_server


@pytest.fixture
def bundle(tmp_path, monkeypatch):
    (tmp_path / "src").mkdir()
    (tmp_path / "src/widget.py").write_text("def existing():\n    return 1\n")
    monkeypatch.setattr(kg, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(kg, "KG_DIR", tmp_path / "planning-mds/knowledge-graph")
    return {"all_nodes": {"feature:F0001": {"id": "feature:F0001", "affects": ["entity:widget"]},
                           "entity:widget": {"id": "entity:widget", "source_docs": ["design.md"]}},
            "bindings": {"entity:widget": {"id": "entity:widget", "declared_paths":
                         [{"pattern": "src/widget.py"}, {"pattern": "src/*.py"}]}},
            "symbols": {}, "symbols_by_file": {}}


def test_routes_at_initial_tier_expose_files_and_explicit_unknown_coverage(bundle):
    result = routing.build_routes("F0001", bundle)
    assert result["routes"][0]["file"] == "src/widget.py"
    assert result["routes"][0]["node_ids"] == ["entity:widget"]
    assert not result["complete"]
    assert result["index_completeness"] == "unavailable"


def test_mcp_cli_builder_parity(bundle):
    expected = json.loads(routing.serialize_bounded(routing.build_routes("F0001", bundle)))
    assert mcp_server.build_context({"target": "F0001", "view": "routing", "tier": 1}, bundle) == expected


def test_unknown_target_is_unmapped(bundle):
    result = routing.build_routes("F0999", bundle)
    assert result["status"] == "unmapped" and not result["complete"]


def test_budget_is_actual_utf8_and_omissions_cannot_be_complete(bundle):
    data = routing.build_routes("F0001", bundle)
    for i in range(200):
        data["routes"].append({"file": "src/" + "語" * 40 + str(i), "node_ids": ["entity:widget"], "symbols": []})
    encoded = routing.serialize_bounded(data, max_output_bytes=1024)
    decoded = json.loads(encoded)
    assert len(encoded) <= 1024 and decoded["omitted"]["routes"] > 0
    assert not decoded["complete"] and "lookup.py" in decoded["continuation"]
    with pytest.raises(ValueError):
        routing.serialize_bounded(data, max_output_bytes=128)


def test_item_cap_and_no_source_bodies(bundle):
    result = routing.build_routes("F0001", bundle, max_items=1)
    assert len(result["routes"]) + len(result["source_refs"]) <= 1
    assert "return 1" not in json.dumps(result)


def test_export_cannot_overwrite_source_through_symlink(bundle, tmp_path):
    (tmp_path / ".kg-state").mkdir()
    (tmp_path / ".kg-state/exports").symlink_to(tmp_path / "src", target_is_directory=True)
    with pytest.raises(ValueError):
        routing.export(Path(".kg-state/exports/widget.py"), {"injected": True})
    assert "def existing" in (tmp_path / "src/widget.py").read_text()


def test_export_is_explicit_and_confined(bundle, tmp_path):
    result = routing.export(Path(".kg-state/exports/result.json"), {"complete": False})
    assert result["artifact"] == ".kg-state/exports/result.json"
    assert json.loads((tmp_path / result["artifact"]).read_text()) == {"complete": False}
    with pytest.raises(ValueError):
        routing.export(Path("src/widget.py"), {})


def test_impact_budget_total_items_and_cli_export_error(bundle, tmp_path, capsys):
    from types import SimpleNamespace
    result = routing.summarize({"errors": ["failure"] * 20, "files": ["x"] * 20, "details": {"a": 1}}, max_items=3)
    assert sum(len(x.get("items", [])) for x in result["summary"].values() if isinstance(x, dict)) == 3
    args = SimpleNamespace(view="routing", output=None, max_items=3, max_output_bytes=1024,
        telemetry_file=tmp_path / "telemetry.jsonl", run_id="r")
    assert routing.emit_cli({"errors": ["failure"] * 20}, args, tool="blast")
    assert len(capsys.readouterr().out.encode()) <= 1025
    args.output = Path("src/widget.py")
    with pytest.raises(SystemExit):
        routing.emit_cli({"anything": True}, args)


def test_default_telemetry_does_not_follow_external_symlink(bundle, tmp_path, monkeypatch):
    outside = tmp_path / "outside"
    outside.mkdir()
    (tmp_path / ".kg-state").mkdir(exist_ok=True)
    target = outside / "victim"
    target.write_text("original")
    leaf = tmp_path / ".kg-state/telemetry.jsonl"
    leaf.symlink_to(target)
    monkeypatch.setattr(kg, "DEFAULT_TELEMETRY_PATH", leaf)
    kg.emit_telemetry(None, None, "lookup", {"empty_scope": True})
    assert target.read_text() == "original"


def test_telemetry_explicit_identity_and_context_metadata(bundle, tmp_path, monkeypatch):
    target = tmp_path / "events.jsonl"
    monkeypatch.setenv("NEBULA_RUN_ID", "environment-run")
    monkeypatch.setenv("NEBULA_MODE", "clean")
    monkeypatch.delenv("NEBULA_SOURCE", raising=False)
    kg.emit_telemetry(target, "explicit-run", "lookup", {"target": "F0001", "query_kind": "defines", "empty_scope": True})
    event = json.loads(target.read_text())
    assert event["run_id"] == "explicit-run" and event["run_identity_source"] == "explicit"
    assert event["source"] == "cli" and event["mode"] == "clean" and event["mode_status"] == "known"
    assert event["payload"]["outcome"] == "negative-result"
