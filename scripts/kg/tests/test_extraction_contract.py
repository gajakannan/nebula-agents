import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import extraction_contract as contract
import symbols
import yaml


def test_complete_generation_empty_sidecar_warm_cache_and_failed_repair(tmp_path, monkeypatch, capsys):
    graph_dir = tmp_path / "planning-mds/knowledge-graph"
    state = tmp_path / ".kg-state"
    graph_dir.mkdir(parents=True)
    (graph_dir / "code-index.yaml").write_text("node_bindings: []\n")
    (tmp_path / "src").mkdir()
    source = tmp_path / "src/bound.py"
    source.write_text("def live():\n    return 1\n")
    (tmp_path / "src/empty.py").write_text("# valid empty\n")
    monkeypatch.setattr(symbols, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(symbols, "KG_DIR", graph_dir)
    monkeypatch.setattr(symbols, "CACHE_DIR", state)
    for name, path in {"SYMBOL_INDEX_PATH": graph_dir / "symbol-index.yaml", "UNBOUND_REFS_PATH": graph_dir / "unbound-but-referenced.yaml",
                       "CACHE_PATH": state / "symbols-cache.json", "COMPILATION_ROOTS_PATH": state / "compilation-roots.json"}.items():
        monkeypatch.setattr(symbols, name, path)
    monkeypatch.setattr(symbols, "expand_declared_pattern", lambda pattern: [p.relative_to(tmp_path).as_posix() for p in tmp_path.glob(pattern)])
    monkeypatch.setattr(symbols, "load_bundle", lambda: {"bindings": {"entity:test": {"id": "entity:test", "declared_paths": [{"pattern": "src/*.py"}]}}, "all_nodes": {}, "code_index": {}})
    telemetry = tmp_path / "events.jsonl"
    monkeypatch.setattr(sys, "argv", ["symbols.py", "--force", "--telemetry-file", str(telemetry)])
    assert symbols.main() == 0
    assert yaml.safe_load(symbols.UNBOUND_REFS_PATH.read_text())["invocations"] == []
    assert contract.verify_generation(graph_dir / "extraction-manifest.json", tmp_path) == []
    assert "src/empty.py" in yaml.safe_load(symbols.SYMBOL_INDEX_PATH.read_text())["summary"]["file_hashes"]
    monkeypatch.setattr(sys, "argv", ["symbols.py", "--telemetry-file", str(telemetry)])
    assert symbols.main() == 0
    assert "2 cached" in capsys.readouterr().out
    previous = symbols.SYMBOL_INDEX_PATH.read_bytes()
    source.write_text("def broken(\n")
    assert symbols.main() == 1
    assert symbols.SYMBOL_INDEX_PATH.read_bytes() == previous
    assert contract.verify_generation(graph_dir / "extraction-manifest.json", tmp_path)
    events = [json.loads(line) for line in telemetry.read_text().splitlines()]
    assert events[-1]["payload"]["outcome"] == "failed" and "broken" not in json.dumps(events[-1])
    source.write_text("# repaired valid empty\n")
    assert symbols.main() == 0
    assert json.loads(telemetry.read_text().splitlines()[-1])["payload"]["outcome"] == "success-empty"


def test_python_sidecar_uses_import_identity_not_dictionary_method_names(tmp_path, monkeypatch):
    monkeypatch.setattr(symbols, "REPO_ROOT", tmp_path)
    (tmp_path / "bound.py").write_text("def get():\n    return 1\n")
    (tmp_path / "caller.py").write_text("from bound import get as imported\nimport bound as module\nimported()\nmodule.get()\n{}.get('x')\n")
    extractor = symbols.PythonAstExtractor()
    extractor.compilation_roots = ["."]
    extractor._collect_sidecar({"bound.py"}, {"get"})
    assert [r["source_line"] for r in extractor.last_sidecar] == [3, 4]
    assert all(r["target"]["file"] == "bound.py" for r in extractor.last_sidecar)


def test_membership_change_invalidates_valid_empty_source(tmp_path):
    outputs, manifest = fixture_outputs(tmp_path)
    (tmp_path / "src").mkdir()
    (tmp_path / "src/empty.py").write_text("# empty\n")
    contract.publish_generation(outputs, manifest, tmp_path, memberships={"src/*.py": ["src/empty.py"]})
    assert contract.verify_generation(manifest, tmp_path) == []
    (tmp_path / "src/new.py").write_text("# added\n")
    assert contract.verify_generation(manifest, tmp_path)


def test_source_symlink_cannot_escape_product_root(tmp_path, monkeypatch):
    root = tmp_path / "product"
    root.mkdir()
    external = tmp_path / "private.py"
    external.write_text("secret = 'never indexed'\n")
    (root / "linked.py").symlink_to(external)
    monkeypatch.setattr(symbols, "REPO_ROOT", root)
    monkeypatch.setattr(symbols, "expand_declared_pattern", lambda pattern: ["linked.py"])
    with pytest.raises(contract.ExtractionError):
        symbols.resolve_files_for_binding({"declared_paths": [{"pattern": "*.py"}]})


def test_parse_failure_and_valid_empty_are_distinct(tmp_path, monkeypatch):
    monkeypatch.setattr(symbols, "REPO_ROOT", tmp_path)
    source = tmp_path / "empty.py"
    source.write_text("# successful empty module\n")
    extractor = symbols.PythonAstExtractor()
    assert extractor.extract([source], {"empty.py": "entity:x"}) == []
    assert extractor.parsed_files == ["empty.py"]
    source.write_text("def broken(\n")
    with pytest.raises(contract.ExtractionError):
        extractor.extract([source], {"empty.py": "entity:x"})


def test_helper_receipts_use_open_files_and_missing_ones_are_errors(tmp_path, monkeypatch):
    (tmp_path / "a.ts").write_text("export const a = 1;\n")
    monkeypatch.setattr(symbols, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(symbols, "CACHE_DIR", tmp_path / "state")
    helper = ("import json, sys\nfiles, options = json.load(sys.stdin), dict(zip(sys.argv[2::2], sys.argv[3::2]))\n"
              "if 'receipt' in sys.argv[1]: open(options['--receipt'], 'w').write(json.dumps({'contract_version': 1, 'parsed_files': files}))\n"
              "if 'sidecar' in sys.argv[1]: open(options['--sidecar'], 'w').write('[]' + ' ' * 200_000)\nprint('[]')\n")

    def extract(written):
        extractor = symbols.SubprocessExtractor()
        extractor.language, extractor.supports_sidecar = "typescript", True
        extractor.command = [sys.executable, "-c", helper, written]
        return extractor.extract([tmp_path / "a.ts"], {"a.ts": "entity:x"}), extractor
    records, extractor = extract("receipt sidecar")
    assert records == [] and extractor.parsed_files == ["a.ts"] and extractor.last_sidecar == []
    for written, missing in [("sidecar", "receipt"), ("receipt", "sidecar")]:
        with pytest.raises(contract.ExtractionError, match=missing):
            extract(written)
    assert [p.name for p in tmp_path.iterdir()] == ["a.ts"]


def test_missing_toolchain_is_checked_before_warm_cache(tmp_path, monkeypatch):
    source = tmp_path / "bound.ts"
    source.write_text("export function f() {}")
    monkeypatch.setattr(symbols, "REPO_ROOT", tmp_path)
    extractor = symbols.SubprocessExtractor()
    extractor.language = "typescript"
    with pytest.raises(contract.ExtractionError, match="unavailable"):
        symbols.run_extractor(extractor, [source], {"bound.ts": "entity:x"}, {}, {}, False,
                              {"files": 0, "parsed": 0, "cached": 0})


def test_binding_move_and_legacy_empty_cache_are_reparsed(tmp_path, monkeypatch):
    source = tmp_path / "bound.py"
    source.write_text("def existing():\n    return 1\n")
    monkeypatch.setattr(symbols, "REPO_ROOT", tmp_path)
    extractor = symbols.PythonAstExtractor()
    stats = lambda: {"files": 0, "parsed": 0, "cached": 0}
    old = {"bound.py": symbols.FileCacheEntry(symbols.hash_file(source), 0, [])}
    first = {}
    records = symbols.run_extractor(extractor, [source], {"bound.py": "entity:old"}, old, first, False, stats())
    assert records[0].node == "entity:old"
    second = {}
    records = symbols.run_extractor(extractor, [source], {"bound.py": "entity:new"}, first, second, False, stats())
    assert records[0].node == "entity:new"
    warm_stats = stats()
    warm = symbols.run_extractor(extractor, [source], {"bound.py": "entity:new"}, second, {}, False, warm_stats)
    assert warm == records
    assert warm_stats["cached"] == 1


def fixture_outputs(tmp_path):
    outputs = {tmp_path / rel: b"original" for rel in contract.TRACKED}
    manifest = tmp_path / contract.MANIFEST
    return outputs, manifest


def test_publication_current_partial_and_source_change(tmp_path):
    outputs, manifest = fixture_outputs(tmp_path)
    source = tmp_path / "source.py"
    source.write_text("old")
    expected = contract.hashlib.sha256(source.read_bytes()).hexdigest()
    contract.publish_generation(outputs, manifest, tmp_path, inputs={"source.py": expected})
    assert contract.verify_generation(manifest, tmp_path) == []
    source.write_text("new")
    assert contract.verify_generation(manifest, tmp_path)
    contract.publish_generation(outputs, manifest, tmp_path, scope="partial")
    assert contract.verify_generation(manifest, tmp_path)


def test_publication_rollback_preserves_prior_generation(tmp_path, monkeypatch):
    outputs, manifest = fixture_outputs(tmp_path)
    contract.publish_generation(outputs, manifest, tmp_path)
    original = contract.atomic_write
    failed = False

    def fail_once(path, data):
        nonlocal failed
        if path.name == "unbound-but-referenced.yaml" and not failed:
            failed = True
            raise OSError("simulated disk failure")
        original(path, data)

    monkeypatch.setattr(contract, "atomic_write", fail_once)
    with pytest.raises(OSError):
        contract.publish_generation({p: b"new" for p in outputs}, manifest, tmp_path)
    assert all(p.read_bytes() == b"original" for p in outputs)
    assert contract.verify_generation(manifest, tmp_path) == []


def test_recovery_validates_all_paths_before_writing(tmp_path):
    outputs, manifest = fixture_outputs(tmp_path)
    contract.publish_generation(outputs, manifest, tmp_path)
    source = tmp_path / "approve.py"
    source.write_text("untouched")
    marker = tmp_path / ".kg-state/extraction-pending.json"
    marker.parent.mkdir(exist_ok=True)
    marker.write_text(json.dumps({next(iter(contract.TRACKED)): b"changed".hex(), "approve.py": b"injected".hex()}))
    with pytest.raises(contract.ExtractionError):
        contract.recover_generation(manifest, tmp_path)
    assert source.read_text() == "untouched"
    assert all(p.read_bytes() == b"original" for p in outputs)


def test_generation_requires_expected_artifacts(tmp_path):
    manifest = tmp_path / contract.MANIFEST
    manifest.parent.mkdir(parents=True)
    manifest.write_text(json.dumps({"contract_version": 1, "status": "complete", "outputs": {"README.md": "fake"}}))
    assert contract.verify_generation(manifest, tmp_path)


def test_publication_rejects_symlinked_cache(tmp_path):
    root = tmp_path / "repo"
    outside = tmp_path / "outside"
    root.mkdir()
    outside.mkdir()
    (root / ".kg-state").symlink_to(outside, target_is_directory=True)
    outputs, manifest = fixture_outputs(root)
    outputs[root / ".kg-state/symbols-cache.json"] = b"{}"
    with pytest.raises(contract.ExtractionError):
        contract.publish_generation(outputs, manifest, root)
    assert not list(outside.iterdir())
