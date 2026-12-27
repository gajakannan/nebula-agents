import json
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import threading
import time

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import extraction_contract as contract
import index_cache as I
import kg_common as kg
import references as R
import source_snippets as S

FIXTURE = Path(__file__).parent / "fixtures/explore"
KG_SOURCE = "planning-mds/kg-source"


@pytest.fixture
def product(tmp_path):
    root = tmp_path / "product"
    shutil.copytree(FIXTURE, root)
    (root / ".gitignore").write_text(".kg-state/\n")
    (root / "src/shared/two.py").write_text("class Two:\n    def run(self):\n        return 2\n")
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    return root


def snap(root):
    return R.load_snapshot(root, deadline=time.monotonic() + 10)


def current(root, **options):
    return I.current_generation(root, snap(root), **options)


def commit_index(root):
    """Publish a committed index for the fixture through the ordinary generator."""
    folder = root / "planning-mds/knowledge-graph"
    folder.mkdir(exist_ok=True)
    s = snap(root)
    records = [{"id": n, "paths": s.bindings[n]["paths"]} for n in sorted(s.bindings)]
    (folder / "code-index.yaml").write_text(json.dumps({"node_bindings": records}))
    for name in ("canonical-nodes", "feature-mappings", "solution-ontology"):
        (folder / f"{name}.yaml").write_text("version: 1\n")
    tool = Path(I.__file__).with_name("symbols.py")
    subprocess.run([sys.executable, str(tool)], cwd=root, check=True, capture_output=True,
                   env={**__import__("os").environ, "NEBULA_PRODUCT_ROOT": str(root)})
    return folder / "extraction-manifest.json"


def outside_cache(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*")
            if p.is_file() and not {".git", "explore"} & set(p.relative_to(root).parts)}


def symbol(generation, name):
    return next(s for s in generation.symbols.values() if s["name"] == name)


def break_refresh(monkeypatch, code="refresh_failed"):
    def fail(*args):
        raise I.SourceProblem(code, "forced")
    monkeypatch.setattr(I, "_extract", fail)


# --------------------------------------------------------------------------- selection and refresh

def test_refresh_serves_current_ranges_and_leaves_committed_files_alone(product):
    before = outside_cache(product)
    result = current(product)
    assert result.status == "current" and result.problem is None
    source = S.load_source(product, "src/shared/two.py")
    found = I.symbol_range(result, snap(product), symbol(result.generation, "run"), source, product)
    assert (found.start, found.end, found.origin, found.trust) == (2, 3, "current_extraction", "current")
    assert source.slice(found.start, found.end).text == "    def run(self):\n        return 2\n"
    assert outside_cache(product) == before
    assert not list((product / I.STATE).glob("staging-*"))


def test_an_unchanged_product_is_not_extracted_twice(product, monkeypatch):
    first = current(product)
    break_refresh(monkeypatch)
    assert current(product).generation == first.generation


def test_a_current_committed_index_is_used_without_writing(product):
    manifest = commit_index(product)
    assert contract.verify_extraction_inputs(manifest, product) == []
    result = current(product)
    assert result.status == "current" and not (product / I.STATE).exists()
    assert result.generation.id == contract.digest(json.loads(manifest.read_text()))


@pytest.mark.parametrize("change", [
    lambda p: (p / "src/eta.py").write_text("\n\ndef eta():\n    return 2\n"),
    lambda p: (p / "src/shared/three.py").write_text("def three(): pass\n"),
    lambda p: (p / "src/zeta.py").unlink(),
    lambda p: (p / "src/zeta.py").rename(p / "src/shared/moved.py"),
    lambda p: (p / KG_SOURCE / "bindings/bindings.yaml").write_text(
        (p / KG_SOURCE / "bindings/bindings.yaml").read_text().replace("src/eta.py", "src/unbound.py")),
])
def test_each_kind_of_change_refreshes(product, change):
    commit_index(product)
    committed = current(product)
    change(product)
    result = current(product)
    assert result.status == "current" and result.generation.id != committed.generation.id
    assert (product / I.STATE / "current.json").exists()
    # The fresh index equals one generated from scratch in the ordinary way.
    commit_index(product)
    assert result.generation.symbols == current(product).generation.symbols


def test_an_uncompiled_binding_makes_the_committed_index_stale(product):
    commit_index(product)
    path = product / KG_SOURCE / "bindings/bindings.yaml"
    path.write_text(path.read_text() + "  - id: workflow:order\n    paths:\n      code: ['src/unbound.py']\n")
    result = current(product)
    assert symbol(result.generation, "unbound")["node"] == "workflow:order"


def test_concurrent_callers_share_one_refresh(product, monkeypatch):
    extract, runs, results = I._extract, [], []
    monkeypatch.setattr(I, "_extract", lambda *a: (runs.append(1), extract(*a)))
    threads = [threading.Thread(target=lambda: results.append(current(product))) for _ in range(4)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert len(runs) == 1 and [r.status for r in results] == ["current"] * 4
    assert len({r.generation.id for r in results}) == 1


def test_waiting_for_the_lock_counts_toward_the_limit(product):
    with I._cache(product) as cache, I._locked(cache, time.monotonic() + 1):
        started = time.monotonic()
        result = current(product, seconds=0.2)
    assert (result.status, result.problem.code) == ("unavailable", "refresh_timeout")
    assert time.monotonic() - started < 3


def test_a_timeout_kills_the_extractor_and_its_children(product, tmp_path, monkeypatch):
    tool = tmp_path / "tool"
    tool.mkdir()
    pids = tmp_path / "pids"
    (tool / "symbols.py").write_text(
        "import os, subprocess, sys, time\n"
        "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])\n"
        f"open({str(pids)!r}, 'w').write(f'{{os.getpid()}} {{child.pid}}')\ntime.sleep(60)\n")
    monkeypatch.setattr(I, "__file__", str(tool / "index_cache.py"))
    result = current(product, seconds=1.5)
    assert result.problem.code == "refresh_timeout"
    time.sleep(0.2)
    for pid in pids.read_text().split():
        status = Path(f"/proc/{pid}/stat")
        assert not status.exists() or status.read_text().rsplit(")", 1)[1].split()[0] == "Z"
    assert not list((product / I.STATE).glob("staging-*")) and not (product / I.STATE / "current.json").exists()


def test_source_that_does_not_parse_fails_without_marking_anything_stale(product):
    commit_index(product)
    (product / "src/eta.py").write_text("def broken(\n")
    before = outside_cache(product)
    result = current(product)
    assert (result.status, result.problem.code, len(result.candidates)) == ("stale", "refresh_failed", 1)
    assert outside_cache(product) == before


def test_a_missing_extractor_is_named(product):
    path = product / KG_SOURCE / "bindings/bindings.yaml"
    path.write_text(path.read_text().replace("'src/eta.py'", "'src/eta.ts'"))
    (product / "src/eta.ts").write_text("export const eta = 1;\n")  # The fixture product ships no extractor.
    result = current(product)
    assert (result.status, result.problem.code) == ("unavailable", "extractor_unavailable")


def test_a_crash_before_publication_keeps_the_previous_generation(product, monkeypatch):
    first = current(product)
    pointer = (product / I.STATE / "current.json").read_bytes()
    (product / "src/eta.py").write_text("def eta():\n    return 5\n")
    with monkeypatch.context() as patch:
        def crash(*args, **options):
            raise KeyboardInterrupt
        patch.setattr(I.os, "rename", crash)
        with pytest.raises(KeyboardInterrupt):
            current(product)
    assert (product / I.STATE / "current.json").read_bytes() == pointer
    (product / I.STATE / "staging-left").mkdir()  # As if the process had been killed outright.
    assert current(product).status == "current"
    assert not (product / I.STATE / "staging-left").exists()
    assert first.generation.id != current(product).generation.id


def test_source_edited_during_a_refresh_is_never_published(product, monkeypatch):
    extract = I._extract

    def racing(*args):
        extract(*args)
        (product / "src/eta.py").write_text("\ndef eta():\n    return 9\n")
    monkeypatch.setattr(I, "_extract", racing)
    result = current(product)
    assert (result.status, result.problem.code) == ("unavailable", "refresh_failed")
    assert not (product / I.STATE / "current.json").exists()


def test_only_the_two_newest_generations_are_kept(product):
    for value in range(4):
        (product / "src/eta.py").write_text(f"def eta():\n    return {value}\n")
        assert current(product).status == "current"
    assert len(list((product / I.STATE / "generations").iterdir())) == 2


@pytest.mark.parametrize("damage", ["output", "receipt", "pointer", "traversal"])
def test_damaged_cache_files_are_rebuilt_not_trusted(product, damage):
    first = current(product)
    folder = next((product / I.STATE / "generations").iterdir())
    if damage == "output":
        path = folder / "symbol-index.json"
        path.write_text(path.read_text().replace('"line": 1', '"line": 2', 1))
    elif damage == "receipt":
        path = folder / "receipt.json"
        path.write_text(path.read_text().replace('"memberships": {', '"memberships": {"src/x.py": [], ', 1))
    else:
        text = "{" if damage == "pointer" else json.dumps({"contract_version": 1, "generation": "../../../src"})
        (product / I.STATE / "current.json").write_text(text)
    assert I.local_generation(product) is None
    assert current(product).generation == first.generation


def test_a_symlinked_state_folder_is_refused(product, tmp_path):
    (tmp_path / "elsewhere").mkdir()
    (product / ".kg-state").symlink_to(tmp_path / "elsewhere")
    assert current(product).problem.code == "refresh_failed"
    assert not (tmp_path / "elsewhere/explore/generations").exists()


@pytest.fixture
def outside(tmp_path):
    """A folder beside the product whose contents no refresh may touch, some named like generations."""
    folder = tmp_path / "outside"
    for name in ["unrelated-0", "unrelated-1", "unrelated-2", "a" * 64, "b" * 64, "c" * 64]:
        (folder / name).mkdir(parents=True)
        (folder / name / "keep.txt").write_text(name)
    return folder


def contents(folder):
    return {p.relative_to(folder).as_posix(): p.read_bytes() if p.is_file() else None for p in folder.rglob("*")}


@pytest.mark.parametrize("link", [".kg-state", ".kg-state/explore", ".kg-state/explore/generations"])
def test_a_linked_cache_folder_is_refused_and_its_target_untouched(product, outside, link):
    before = contents(outside)
    (product / link).parent.mkdir(parents=True, exist_ok=True)
    (product / link).symlink_to(outside, target_is_directory=True)
    result = current(product)
    assert (result.status, result.problem.code) == ("unavailable", "refresh_failed")
    assert contents(outside) == before


def test_a_cache_folder_that_is_a_file_is_refused(product):
    I.state_folder(product)
    (product / I.STATE / "generations").write_text("not a folder")
    assert current(product).problem.code == "refresh_failed"
    assert (product / I.STATE / "generations").read_text() == "not a folder"


@pytest.mark.parametrize("name", ["generations", "explore"])
def test_swapping_a_cache_folder_for_a_link_mid_refresh_redirects_nothing(product, outside, monkeypatch, name):
    before, extract = contents(outside), I._extract
    folder = product / ".kg-state/explore"
    folder = folder / name if name == "generations" else folder

    def swapping(*args):
        extract(*args)
        folder.rename(product / ".kg-state/moved")
        folder.symlink_to(outside, target_is_directory=True)
    monkeypatch.setattr(I, "_extract", swapping)
    assert current(product).status == "unavailable"
    assert contents(outside) == before


@pytest.mark.parametrize("moment", ["before parsing", "after parsing"])
def test_swapping_staging_while_the_extractor_runs_redirects_none_of_its_writes(product, outside, monkeypatch, moment):
    """F0011-R03: the real extractor, whose staging folder is replaced after it has checked it."""
    for name in ["symbol-index.json", "receipt.json", "code-index.json"]:
        (outside / name).write_text("SENTINEL")
    before, exits = contents(outside), []
    child = ("import os, sys\nfrom pathlib import Path\nsys.path.insert(0, sys.argv[1])\nimport symbols\n"
             "staging, build = Path(sys.argv[2]), symbols.build_symbol_bundle\n"
             "def swap():\n    staging.rename(staging.with_name('held'))\n    staging.symlink_to(sys.argv[3])\n"
             "def swapping(*args, **options):\n"
             "    if sys.argv[4] == 'before parsing': swap()\n"
             "    built = build(*args, **options)\n"
             "    if sys.argv[4] == 'after parsing': swap()\n"
             "    return built\n"
             "symbols.build_symbol_bundle = swapping\nsys.exit(symbols._generate_staged(staging))\n")

    def extract(root, staging, deadline):
        exits.append(subprocess.run([sys.executable, "-c", child, str(Path(I.__file__).parent), str(staging), str(outside),
                                     moment], cwd=root, env={**__import__("os").environ, "NEBULA_PRODUCT_ROOT": str(root)}).returncode)
    monkeypatch.setattr(I, "_extract", extract)
    result = current(product)
    assert exits == [0] and contents(outside) == before
    assert (product / I.STATE / "generations").is_dir() and result.status != "current"


def test_a_linked_generation_is_neither_read_nor_followed_when_replaced(product, tmp_path):
    current(product)
    key = json.loads((product / I.STATE / "current.json").read_text())["generation"]
    moved = tmp_path / "moved"
    (product / I.STATE / "generations" / key).rename(moved)
    (product / I.STATE / "generations" / key).symlink_to(moved, target_is_directory=True)
    before = contents(moved)
    assert I.local_generation(product) is None
    assert current(product).problem.code == "refresh_failed"
    assert contents(moved) == before


def test_cleanup_leaves_anything_that_is_not_a_generation(product, outside):
    current(product)
    generations = product / I.STATE / "generations"
    (generations / "notes").mkdir()
    (generations / ("d" * 64)).symlink_to(outside, target_is_directory=True)
    (product / I.STATE / "staging-link").symlink_to(outside, target_is_directory=True)
    before = contents(outside)
    for value in range(5, 8):
        (product / "src/eta.py").write_text(f"def eta():\n    return {value}\n")
        assert current(product).status == "current"
    assert (generations / "notes").is_dir() and contents(outside) == before
    assert sum(p.is_dir() and not p.is_symlink() and p.name != "notes" for p in generations.iterdir()) == 2


def test_staging_outside_the_cache_is_refused(product, tmp_path):
    tool = Path(I.__file__).with_name("symbols.py")
    for target in [tmp_path / "out", product / "src", product / I.STATE]:
        target.mkdir(parents=True, exist_ok=True)
        done = subprocess.run([sys.executable, str(tool), "--staging-dir", str(target)], capture_output=True, cwd=product,
                              env={**__import__("os").environ, "NEBULA_PRODUCT_ROOT": str(product)})
        assert done.returncode == 2 and not (target / "receipt.json").exists()
    link = product / I.STATE / "staging-link"
    link.symlink_to(tmp_path / "out", target_is_directory=True)
    done = subprocess.run([sys.executable, str(tool), "--staging-dir", str(link)], capture_output=True, cwd=product,
                          env={**__import__("os").environ, "NEBULA_PRODUCT_ROOT": str(product)})
    assert done.returncode == 2 and not list((tmp_path / "out").iterdir())


# --------------------------------------------------------------------------- reuse of a stale range

def reuse(root, name, path):
    result = current(root)
    assert result.status == "stale"
    found = next(s for g in result.candidates for s in g.symbols.values() if s["name"] == name)
    return I.symbol_range(result, snap(root), found, S.load_source(root, path), root)


@pytest.fixture
def stale(product, monkeypatch):
    """A generated index whose refresh now fails; each test then changes one thing."""
    current(product)
    break_refresh(monkeypatch)
    return product


def refused(root, name, path):
    with pytest.raises(S.SourceProblem) as caught:
        reuse(root, name, path)
    assert caught.value.code == "range_untrusted"
    return caught.value.message


def test_an_unrelated_edit_permits_reuse(stale):
    (stale / "src/eta.py").write_text("def broken(\n")
    found = reuse(stale, "run", "src/shared/two.py")
    assert (found.start, found.end, found.origin, found.trust) == (2, 3, "validated_reuse", "reused_proven")


def test_an_edited_file_is_never_sliced_with_old_lines(stale):
    (stale / "src/eta.py").write_text("\n\ndef eta():\n    return 1\n")
    assert "the file changed" in refused(stale, "eta", "src/eta.py")


@pytest.mark.parametrize("change", [
    lambda p: (p / "src/shared/top.py").write_text("def top():\n    return 3\n"),
    lambda p: (p / "src/shared/new.py").write_text("def new(): pass\n"),
    lambda p: (p / "src/shared/top.py").unlink(),
])
def test_a_change_beside_the_symbol_in_its_concept_blocks_reuse(stale, change):
    change(stale)
    assert "same concept" in refused(stale, "run", "src/shared/two.py")


def test_a_changed_binding_blocks_reuse(stale):
    path = stale / KG_SOURCE / "bindings/bindings.yaml"
    path.write_text(path.read_text().replace("src/alpha.py", "src/shared/two.py"))
    assert "bindings changed" in refused(stale, "run", "src/shared/two.py")


def test_a_file_newly_bound_to_the_concept_blocks_reuse(stale):
    path = stale / KG_SOURCE / "bindings/bindings.yaml"
    path.write_text(path.read_text().replace("['src/shared/**/*.py']", "['src/shared/**/*.py', 'src/unbound.py']"))
    assert "same concept" in refused(stale, "run", "src/shared/two.py")


def test_a_changed_extractor_blocks_reuse(stale, monkeypatch):
    monkeypatch.setattr(contract, "implementation_identity", lambda: "0" * 64)
    assert "extractor changed" in refused(stale, "run", "src/shared/two.py")


def test_a_collision_suffix_blocks_reuse(product, monkeypatch):
    (product / "src/shared/two.py").write_text("def run(): pass\ndef run(): return 2\n")
    generation = current(product).generation
    break_refresh(monkeypatch)
    (product / "src/eta.py").write_text("x = 1\n")
    second = next(s for s in generation.symbols.values() if s["id"].endswith("-2"))
    source = S.load_source(product, "src/shared/two.py")
    with pytest.raises(S.SourceProblem, match="order"):
        I.symbol_range(current(product), snap(product), second, source, product)


@pytest.mark.parametrize("path,blocks", [("web/src/other.ts", True), ("web/src/tsconfig.json", True), ("src/eta.py", False)])
def test_compiled_languages_also_need_their_compilation_inputs(product, monkeypatch, path, blocks):
    path_bindings = product / KG_SOURCE / "bindings/bindings.yaml"
    path_bindings.write_text(path_bindings.read_text().replace("'src/beta.py'", "'web/bound.ts'"))
    for rel in ["web/bound.ts", "web/src/other.ts", "web/src/tsconfig.json"]:
        (product / rel).parent.mkdir(parents=True, exist_ok=True)
        (product / rel).write_text("{}\n")
    s = snap(product)
    names = ["web/bound.ts", "web/src/other.ts", "web/src/tsconfig.json", "src/eta.py"]
    receipt = {"implementation": contract.implementation_identity(),
               "inputs": {rel: contract.hashlib.sha256((product / rel).read_bytes()).hexdigest() for rel in names},
               "memberships": {"web/src/**/*": names[1:3]}}
    # Every other bound file is recorded too, so only the edit below differs.
    for rel in contract.git_visible_files(product):
        if rel.endswith(".py"):
            receipt["inputs"][rel] = contract.hashlib.sha256((product / rel).read_bytes()).hexdigest()
    bound = {"id": "symbol:x", "file": "web/bound.ts", "node": "capability:beta", "language": "typescript", "line": 1, "end_line": 1}
    generation = I.Generation("0" * 64, receipt, s.bindings, {"symbol:x": bound}, {"typescript": ["web/src"]})
    source = S.load_source(product, "web/bound.ts")
    assert I.prove_range(generation, s, bound, source, product).trust == "reused_proven"
    (product / path).write_text("changed\n")
    if blocks:
        with pytest.raises(S.SourceProblem, match="compilation input"):
            I.prove_range(generation, s, bound, source, product)
    else:
        assert I.prove_range(generation, s, bound, source, product)


def test_a_corrupt_index_offers_no_range(stale):
    path = next((stale / I.STATE / "generations").iterdir()) / "symbol-index.json"
    path.write_text(path.read_text() + " ")
    result = current(stale)
    assert (result.status, result.candidates) == ("unavailable", ())
    with pytest.raises(S.SourceProblem, match="no intact index"):
        I.symbol_range(result, snap(stale), {"id": "symbol:x"}, S.load_source(stale, "src/eta.py"), stale)


def test_source_edited_after_the_index_was_read_is_drift(product):
    result, s = current(product), snap(product)
    (product / "src/eta.py").write_text("\ndef eta():\n    return 1\n")
    with pytest.raises(S.SourceProblem) as caught:
        I.symbol_range(result, s, symbol(result.generation, "eta"), S.load_source(product, "src/eta.py"), product)
    assert caught.value.code == "source_drift"


# --------------------------------------------------------------------------- committed-index check

@pytest.fixture
def committed(product):
    return product, commit_index(product)


def test_a_bound_edit_or_membership_change_fails_the_check_and_names_the_file(committed):
    root, manifest = committed
    (root / "src/eta.py").write_text("x = 1\n")
    (root / "src/shared/new.py").write_text("x = 1\n")
    (root / "src/zeta.py").unlink()
    text = "\n".join(contract.verify_extraction_inputs(manifest, root))
    assert all(name in text for name in ["src/eta.py", "src/shared/new.py", "src/zeta.py"]) and "alpha" not in text


def test_a_binding_change_fails_the_check(committed):
    root, manifest = committed
    index = root / "planning-mds/knowledge-graph/code-index.yaml"
    index.write_text(index.read_text().replace("src/eta.py", "src/unbound.py"))
    assert "code-index.yaml" in contract.verify_extraction_inputs(manifest, root)[0]


def test_planning_only_changes_pass_the_check_without_extraction_tools(committed, monkeypatch):
    root, manifest = committed
    shard = (root / KG_SOURCE / "features/F0007.yaml").read_text().replace("F0007", "F0050")
    (root / KG_SOURCE / "features/F0050.yaml").write_text(shard)
    (root / "planning-mds/architecture/decisions/ADR-001.md").write_text("changed\n")
    monkeypatch.setattr(shutil, "which", lambda name: None)
    assert contract.verify_extraction_inputs(manifest, root) == []


def test_other_damage_fails_the_check(committed, monkeypatch):
    root, manifest = committed
    original = manifest.read_text()
    with monkeypatch.context() as patch:
        patch.setattr(contract, "implementation_identity", lambda: "0" * 64)
        assert contract.verify_extraction_inputs(manifest, root) == ["extraction implementation changed"]
    index = root / "planning-mds/knowledge-graph/symbol-index.yaml"
    index.write_text(index.read_text() + "\n")
    assert "symbol-index.yaml" in contract.verify_extraction_inputs(manifest, root)[0]
    for text in ["{", "[]", "{}", original.replace('"complete"', '"stale"'), original.replace('"src/eta.py": ', '"../x.py": ', 1)]:
        manifest.write_text(text)
        assert contract.verify_extraction_inputs(manifest, root)
    manifest.unlink()
    assert contract.verify_extraction_inputs(manifest, root)
    (root / ".kg-state/extraction-pending.json").write_text("{}")
    assert "interrupted" in contract.verify_extraction_inputs(manifest, root)[0]
    assert I.committed_generation(root) is None


def test_the_file_list_selects_what_globbing_selects():
    root = Path(__file__).resolve().parents[3]
    receipt = json.loads((root / contract.MANIFEST).read_text())
    visible = contract.git_visible_files(root)
    for pattern in receipt["memberships"]:
        expected = contract.membership(root, pattern, visible)
        assert sorted(p for p in visible if contract.is_visible(p, visible) and (root / p).is_file()
                      and kg.pattern_selects(pattern, p)) == expected, pattern


def validate(root, *arguments):
    tool = Path(I.__file__).with_name("validate.py")
    return subprocess.run([sys.executable, str(tool), *arguments], cwd=root, capture_output=True, text=True,
                          env={**__import__("os").environ, "NEBULA_PRODUCT_ROOT": str(root)})


def test_the_ci_command_passes_then_fails_naming_the_file(committed):
    root, _manifest = committed
    assert validate(root, "--check-extraction-inputs").returncode == 0
    (root / "src/eta.py").write_text("x = 1\n")
    done = validate(root, "--check-extraction-inputs")
    assert done.returncode == 1 and "src/eta.py" in done.stderr and "--regenerate-symbols" in done.stderr


def test_an_unknown_superseded_decision_is_a_graph_error(committed):
    root, _manifest = committed
    (root / "planning-mds/knowledge-graph/canonical-nodes.yaml").write_text(
        "version: 1\nadrs:\n  - id: adr:002\n    label: New\n    supersedes: [adr:404]\n")
    done = validate(root)
    assert done.returncode and "adr:404" in done.stdout + done.stderr
