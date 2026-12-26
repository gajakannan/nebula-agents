import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import kg_common as kg
import references as R
import source_snippets as S

FIXTURE = Path(__file__).parent / "fixtures/explore"
CASES = json.loads((FIXTURE / "expected.json").read_text())["cases"]
SHARDS = "planning-mds/kg-source"
ADRS = "planning-mds/architecture/decisions"


@pytest.fixture
def product(tmp_path):
    root = tmp_path / "product"
    shutil.copytree(FIXTURE, root)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    return root


def edit(root, rel, old, new):
    path = root / rel
    text = path.read_text()
    assert old in text
    path.write_text(text.replace(old, new, 1))


def ids(items):
    return [item["id"] for item in items]


def codes(result):
    return [d["code"] for d in result.diagnostics]


def mandatory(root, scope):
    _, _, result = R.discover(root, scope)
    return result.verdict, ids(result.mandatory)


@pytest.mark.parametrize("case", CASES, ids=[c["name"] for c in CASES])
def test_independent_answers(product, case):
    _, scope, result = R.discover(product, case.get("scope"), case.get("path"))
    assert scope.resolution == case["resolution"]
    assert (result.verdict, ids(result.mandatory), ids(result.related)) == (
        case["verdict"], case["mandatory"], case["related"])
    assert list(scope.alternatives) == case.get("alternatives", [])
    if "effective" in case:
        assert (scope.effective, scope.basis) == (case["effective"], "inferred")
    assert bool(result.diagnostics) == (case["verdict"] == "incomplete")


def test_every_reason_is_kept_and_mandatory_wins(product):
    _, _, result = R.discover(product, "F0007")
    assert result.mandatory[0]["reasons"] == [{"via": "capability:eta", "field": "rationale"},
                                              {"via": "feature:F0007", "field": "governed_by"}]
    assert result.related[0]["reasons"] == [{"via": "capability:eta", "field": "rationale"}]


def test_superseded_decision_names_its_successor(product):
    _, _, result = R.discover(product, "F0004")
    old, new = result.mandatory
    assert old["superseded_by"] == "adr:006" and new["superseded_by"] is None
    assert new["reasons"] == [{"via": "adr:005", "field": "governed_by"}]


def test_supersession_cycle_terminates_deterministically(product):
    edit(product, f"{SHARDS}/nodes/adrs/adrs.yaml", "ADR-005.md\n", "ADR-005.md\n    supersedes: [adr:006, adr:005]\n")
    first, second = R.discover(product, "F0004")[2], R.discover(product, "F0004")[2]
    assert first == second and ids(first.mandatory) == ["adr:005", "adr:006"]


def test_rule_on_a_concept_applies_to_its_scopes_and_source(product, monkeypatch):
    # No shard may record this yet (ADR-011), so the snapshot is edited after loading.
    snapshot = R.load_snapshot(product, deadline=time.monotonic() + 5)
    snapshot.nodes["capability:zeta"]["governed_by"] = ["adr:002"]
    for scope, path in [("F0006", None), (None, "src/zeta.py")]:
        resolved = R.resolve_scope(snapshot, scope, path)
        result = R.resolve_references(snapshot, resolved, product, deadline=time.monotonic() + 5)
        assert ids(result.mandatory) == ["adr:002", "adr:008"]


# Each authored change below is made without compiling; the next request must see it.

def test_added_removed_and_edited_shards_are_seen_immediately(product):
    before = R.discover(product, "F0002")[0].input_id
    edit(product, f"{SHARDS}/features/F0002.yaml", "[adr:003]", "[adr:003, adr:007]")
    assert mandatory(product, "F0002") == ("complete", ["adr:003", "adr:007"])
    edit(product, f"{SHARDS}/features/F0002.yaml", "[adr:003, adr:007]", "[adr:007]")
    assert mandatory(product, "F0002") == ("complete", ["adr:007"])
    assert R.discover(product, "F0002")[0].input_id != before

    text = (product / f"{SHARDS}/features/F0007.yaml").read_text().replace("F0007", "F0008")
    (product / f"{SHARDS}/features/F0008.yaml").write_text(text)
    assert R.discover(product, None, "src/eta.py")[1].alternatives == ("F0007", "F0008")
    (product / f"{SHARDS}/features/F0007.yaml").unlink()
    assert R.discover(product, None, "src/eta.py")[1].effective == "F0008"
    assert R.discover(product, "F0007")[1].resolution == "not_found"


def test_binding_and_document_changes_are_seen_immediately(product):
    edit(product, f"{SHARDS}/bindings/bindings.yaml", "'src/eta.py'", "'src/unbound.py'")
    assert R.discover(product, None, "src/unbound.py")[1].effective == "F0007"
    assert R.discover(product, None, "src/eta.py")[1].resolution == "unmapped"
    before = R.discover(product, "F0007")[2].mandatory[0]["sha256"]
    edit(product, f"{ADRS}/ADR-001.md", "Fixture", "Changed")
    assert R.discover(product, "F0007")[2].mandatory[0]["sha256"] != before


@pytest.mark.parametrize("target,change", [
    (f"{SHARDS}/features/F0007.yaml", lambda p: p.write_text(p.read_text().replace("[adr:001]", "[adr:002]"))),
    (f"{SHARDS}/features/F0099.yaml", lambda p: p.write_text((FIXTURE / SHARDS / "features/F0007.yaml").read_text().replace("F0007", "F0099"))),
    (f"{SHARDS}/features/F0006.yaml", lambda p: p.unlink()),
    (f"{ADRS}/ADR-001.md", lambda p: p.write_text("changed")),
    (f"{ADRS}/ADR-001.md", lambda p: p.unlink()),
])
@pytest.mark.parametrize("changes", [1, 2])
def test_drift_during_a_request_is_retried_once_then_blocked(product, monkeypatch, target, change, changes):
    resolve, calls = R.resolve_references, []

    def racing(*args, **kwargs):
        result = resolve(*args, **kwargs)
        calls.append(1)
        if len(calls) == 1:
            change(product / target)
        elif changes == 2:
            edit(product, f"{SHARDS}/projections-meta.yaml", "version: ", "version: 1")
        return result
    monkeypatch.setattr(R, "resolve_references", racing)
    _, _, result = R.discover(product, "F0007")
    assert len(calls) == 2
    if changes == 2:
        assert (result.verdict, result.freshness, codes(result)) == ("blocked", "unverified", ["reference_drift"])
        assert not result.mandatory
    elif target.endswith("ADR-001.md") and not (product / target).exists():
        assert result.verdict == "blocked" and codes(result) == ["reference_missing"]
    else:
        monkeypatch.undo()
        assert result == R.discover(product, "F0007")[2] and result.verdict == "complete"


def test_missing_mandatory_evidence_blocks(product):
    (product / f"{ADRS}/ADR-005.md").unlink()
    _, _, result = R.discover(product, "F0004")
    assert result.verdict == "blocked" and codes(result) == ["reference_missing"]
    edit(product, f"{SHARDS}/features/F0007.yaml", "[adr:001]", "[adr:404]")
    assert mandatory(product, "F0007") == ("blocked", [])


def test_missing_related_decision_is_reported_without_changing_the_verdict(product):
    (product / f"{ADRS}/ADR-004.md").unlink()
    _, _, result = R.discover(product, "F0007")
    assert result.verdict == "complete" and codes(result) == ["reference_missing"] and not result.related


def test_unknown_concept_blocks_because_it_could_carry_a_rule(product):
    (product / f"{SHARDS}/nodes/capabilities/eta.yaml").unlink()
    assert mandatory(product, "F0007")[0] == "blocked"


@pytest.mark.parametrize("damage", ["id: [", "id: capability:eta\nlabel: Eta\nsurprise: 1\n", "\xff", "id: capability:zeta\nlabel: Z\n"])
def test_invalid_shards_block_without_quoting_their_content(product, damage):
    (product / f"{SHARDS}/nodes/capabilities/eta.yaml").write_bytes(damage.encode("latin-1"))
    _, _, result = R.discover(product, "F0001")
    assert (result.verdict, codes(result)) == ("blocked", ["authored_invalid"])
    assert "surprise" not in result.diagnostics[0]["message"]


def test_time_limit_blocks(product):
    _, _, result = R.discover(product, "F0001", seconds=-1)
    assert (result.verdict, result.freshness, codes(result)) == ("blocked", "unverified", ["reference_timeout"])


def test_missing_and_symlinked_shard_folders_block(product, tmp_path):
    outside = tmp_path / "outside.yaml"
    outside.write_text("id: capability:eta\nlabel: SECRET\n")
    shard = product / f"{SHARDS}/nodes/capabilities/eta.yaml"
    shard.unlink()
    shard.symlink_to(outside)
    assert codes(R.discover(product, "F0001")[2]) == ["authored_invalid"]
    shutil.rmtree(product / SHARDS)
    assert codes(R.discover(product, "F0001")[2]) == ["authored_invalid"]


@pytest.mark.parametrize("path", ["/etc/hostname", "../outside.md", "planning-mds/architecture/link.md",
                                  "planning-mds/linked/outside.md", "planning-mds/architecture", "a\0b"])
def test_documents_outside_the_product_are_never_read(product, tmp_path, path):
    (tmp_path / "outside.md").write_text("SECRET")
    (product / "planning-mds/architecture/link.md").symlink_to(tmp_path / "outside.md")
    (product / "planning-mds/linked").symlink_to(tmp_path)
    with pytest.raises(PermissionError):
        S.read_contained(product, path)
    snapshot = R.load_snapshot(product, deadline=time.monotonic() + 5)
    snapshot.nodes["adr:001"]["path"] = path
    result = R.resolve_references(snapshot, R.resolve_scope(snapshot, "F0007", None), product, deadline=time.monotonic() + 5)
    assert result.verdict == "blocked" and not result.mandatory and path not in result.documents


def test_oversized_documents_are_refused(product):
    with pytest.raises(S.FileTooLarge):
        S.read_contained(product, "src/eta.py", limit=3)


def test_results_carry_no_document_bodies_and_nothing_is_written(product):
    before = {p: p.stat().st_mtime_ns for p in product.rglob("*")}
    outputs = [R.discover(product, c.get("scope"), c.get("path")) for c in CASES]
    assert "BODY-SENTINEL" not in repr([o[1:] for o in outputs])
    assert {p: p.stat().st_mtime_ns for p in product.rglob("*")} == before


def test_source_matching_agrees_with_index_extraction(tmp_path):
    files = ["a/x.py", "a/b/x.py", "a/b/c/x.py", "a/b/.hidden.py", "a/b/y.ts", "x.py"]
    for rel in files:
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text("")
    for pattern in ["a/*.py", "a/**", "a/**/*.py", "**/x.py", "a/*/x.py", "a/**/c/*.py", "a/b/[xy].*", "*.py", "**", "a/x.py"]:
        expected = {p.relative_to(tmp_path).as_posix() for p in kg.glob_paths(tmp_path, pattern) if p.is_file()}
        actual = {f for f in files if kg.pattern_selects(pattern, f)}
        assert actual == expected, pattern


def test_f0011_reaches_its_decisions_in_this_repository():
    root = Path(__file__).resolve().parents[3]
    if not (root / "planning-mds/kg-source/nodes/capabilities/governed-context-exploration.yaml").is_file():
        pytest.skip("F0011 is another feature in a product repository")
    _, scope, result = R.discover(root, "F0011")
    assert "adr:010-kg-reliability-and-bounded-retrieval" in ids(result.mandatory) and result.verdict == "complete"
    _, scope, result = R.discover(root, None, "scripts/kg/routing.py")
    assert scope.resolution == "ambiguous" and result.verdict == "incomplete"


def test_scope_or_source_is_required(product):
    with pytest.raises(ValueError):
        R.discover(product)


@pytest.mark.parametrize("ignore", [".agentignore", ".gitignore"])
def test_ignored_governing_documents_are_not_read(product, ignore):
    (product / ignore).write_text("ADR-001.md\n")
    _, _, result = R.discover(product, "F0007")
    assert result.verdict == "blocked" and codes(result) == ["reference_missing"]
