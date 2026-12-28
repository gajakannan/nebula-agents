import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import evaluation_protocol as ep

RUN = "planning-mds/operations/evidence/runs/2026-01-01-abcdef12/artifacts/s0001"
TASKS = [{"id": "A", "cohort": "feature-first", "prompt": "Explain approvals.", "source": None},
         {"id": "B", "cohort": "known-source", "prompt": "Explain target_function.", "source": {"symbol": "target_function"}}]
KEY = {name: {"sources": [{"repository": "r", "path": "src/deep/target_module.py", "symbol": "target_function",
                           "line": 1, "end_line": 2, "file_sha256": "0"}],
              "checks": [{"field": "code", "expected": "STALE_THING"}]} for name in "AB"}


def schedule():
    return [{"cohort": t["cohort"], "task": t["id"], "pair": pair, "arm": arm, "order": 1 + (index + pair) % 2}
            for t in TASKS for pair in (1, 2, 3) for index, arm in enumerate(ep.ARMS)]


def draft(**changes):
    value = {name: {} for name in ep.REQUIRED}
    value.update(version=1, supersedes=None, cohorts={c: {} for c in ep.COHORTS}, arms={a: "" for a in ep.ARMS},
                 schedule=schedule(), files={"tasks.json": None, "answer-key.json": None})
    return {**value, **changes}


@pytest.fixture
def saved(tmp_path, monkeypatch):
    monkeypatch.setattr(ep.kg, "REPO_ROOT", tmp_path)
    directory = tmp_path / RUN
    directory.mkdir(parents=True)
    (directory / "tasks.json").write_text(json.dumps({"tasks": TASKS}))
    (directory / "answer-key.json").write_text(json.dumps({"tasks": KEY}))

    def write(**changes):
        path = tmp_path / "draft.json"
        path.write_text(json.dumps(draft(**changes)))
        return path
    return directory, write


def test_freeze_then_verify_round_trip(saved):
    directory, write = saved
    result = ep.freeze(write(), directory)
    path = directory / "protocol-v1.json"
    assert result["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert ep.verify(path) == {**result, "files": 2}


def test_amendment_adds_a_version_and_never_replaces_one(saved):
    directory, write = saved
    first = ep.freeze(write(), directory)
    before = (directory / "protocol-v1.json").read_bytes()
    with pytest.raises(ep.ProtocolError, match="next version is 2"):
        ep.freeze(write(), directory)
    with pytest.raises(ep.ProtocolError, match="supersedes"):
        ep.freeze(write(version=2), directory)
    ep.freeze(write(version=2, supersedes=first["sha256"]), directory)
    assert (directory / "protocol-v1.json").read_bytes() == before
    assert ep.verify(directory / "protocol-v1.json")["version"] == 1


@pytest.mark.parametrize("target", ["protocol-v1.json", "tasks.json", "answer-key.json"])
def test_any_change_after_freezing_is_detected(saved, target):
    directory, write = saved
    ep.freeze(write(), directory)
    with (directory / target).open("a") as out:
        out.write(" ")
    with pytest.raises(ep.ProtocolError):
        ep.verify(directory / "protocol-v1.json")


@pytest.mark.parametrize("changes", [
    {"version": 0}, {"version": True}, {"cohorts": {"known-source": {}}}, {"arms": {"f0010": ""}},
    {"files": {"tasks.json": None}}, {"schedule": schedule()[:-1]}, {"schedule": schedule() + schedule()[:1]},
    {"schedule": [{**t, "order": 1 if t["arm"] == "f0010" else 2} for t in schedule()]},
    {"schedule": [t for t in schedule() if t["pair"] < 3]},
    {"files": {"tasks.json": None, "answer-key.json": None, "../outside.json": None}},
    {"files": {"tasks.json": None, "answer-key.json": None, "missing.json": None}},
])
def test_invalid_protocols_write_nothing(saved, changes):
    directory, write = saved
    with pytest.raises(ep.ProtocolError):
        ep.freeze(write(**changes), directory)
    assert not list(directory.glob("protocol-v*"))


def test_missing_field_and_mismatched_tasks_are_rejected(saved):
    directory, write = saved
    incomplete = draft()
    del incomplete["stopping"]
    with pytest.raises(ep.ProtocolError, match="stopping"):
        ep.validate(incomplete)
    (directory / "answer-key.json").write_text(json.dumps({"tasks": {"A": KEY["A"]}}))
    with pytest.raises(ep.ProtocolError, match="same tasks"):
        ep.freeze(write(), directory)


def test_protocols_are_saved_only_with_run_evidence(saved, tmp_path):
    _, write = saved
    for directory in [tmp_path, tmp_path / "planning-mds", tmp_path.parent]:
        with pytest.raises(ep.ProtocolError, match="artifacts folder"):
            ep.freeze(write(), directory)


def test_symlinked_evidence_is_rejected(saved, tmp_path):
    directory, write = saved
    (tmp_path / "elsewhere.json").write_text((directory / "tasks.json").read_text())
    (directory / "tasks.json").unlink()
    (directory / "tasks.json").symlink_to(tmp_path / "elsewhere.json")
    with pytest.raises(ep.ProtocolError, match="outside"):
        ep.freeze(write(), directory)


@pytest.mark.parametrize("hint", ["src/deep/target_module.py", "TARGET_MODULE.PY", "target_function", "stale_thing"])
def test_feature_first_inputs_cannot_disclose_locations_or_answers(saved, hint):
    directory, write = saved
    tasks = [{**TASKS[0], "prompt": f"See {hint}."}, TASKS[1]]
    assert ep.leaks(tasks, KEY)
    (directory / "tasks.json").write_text(json.dumps({"tasks": tasks}))
    with pytest.raises(ep.ProtocolError, match="disclose"):
        ep.freeze(write(), directory)


def test_known_source_may_name_its_selector_but_not_an_answer():
    assert ep.leaks(TASKS, KEY) == []
    assert ep.leaks([TASKS[0], {**TASKS[1], "prompt": "It returns STALE_THING."}], KEY)
    assert ep.leaks([{**TASKS[0], "source": {"path": "x"}}, TASKS[1]], KEY)


def test_answer_anchors_are_checked_against_the_pinned_revision(tmp_path):
    git = lambda *a: subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@example.com", *a],
                                    check=True, capture_output=True, text=True).stdout.strip()
    git("init", "-q")
    source = tmp_path / "a.py"
    source.write_text("def f():\n    return 1\n")
    git("add", "a.py")
    git("commit", "-qm", "x")
    revision = git("rev-parse", "HEAD")
    anchor = {"repository": "r", "path": "a.py", "symbol": "f", "line": 1, "end_line": 2,
              "file_sha256": hashlib.sha256(source.read_bytes()).hexdigest()}
    check = lambda **change: ep.check_sources({"T": {"sources": [{**anchor, **change}]}}, {"r": revision}, {"r": tmp_path})
    source.write_text("changed in the worktree\n")  # Only the pinned revision counts.
    assert check() == []
    for change in [{"line": 2}, {"end_line": 9}, {"file_sha256": "0"}, {"path": "gone.py"}]:
        assert len(check(**change)) == 1


def test_scoring_is_strict_about_types_and_ignores_list_order():
    entry = {"checks": [{"field": "ids", "expected": [1, 2]}, {"field": "ok", "expected": True}]}
    assert ep.score(entry, {"ids": [2, 1], "ok": True})["accepted"]
    for answer in [{"ids": [1], "ok": True}, {"ids": [1, 2], "ok": 1}, {"ids": [1, 2]}, {}, None, [],
                   {"ids": ["1", "2"], "ok": True}, {"ids": [1, "2"], "ok": True}, {"ids": [1, 2, "2"], "ok": True},
                   {"ids": [1.0, 2], "ok": True}, {"ids": [True, 2], "ok": True}, {"ids": "[1, 2]", "ok": True},
                   {"ids": [1, 2], "ok": True, "note": "extra"}]:
        assert not ep.score(entry, answer)["accepted"]
    assert not ep.score({"checks": []}, {})["accepted"]
    assert ep.score(entry, {"ids": [1, 2], "ok": True, "note": 1})["unexpected_fields"] == ["note"]


def test_usage_keeps_unlabelled_and_unattributed_calls_visible(tmp_path):
    log = tmp_path / "telemetry.jsonl"
    events = [{"ts": "2026-01-02T00:00:00", "tool": "lookup", "run_identity_source": "explicit", "payload": {"view": "routing"}},
              {"ts": "2026-01-01T00:00:00", "tool": "lookup", "payload": {}}, {"ts": "2026-01-03T00:00:00", "tool": "symbols"}]
    log.write_text("\n".join(map(json.dumps, events)) + "\nnot json\n")
    assert ep.usage(log) == {"events": 3, "invalid_lines": 1, "first": "2026-01-01", "last": "2026-01-03", "retrieval_calls": [
        {"tool": "lookup", "view": "routing", "run_identity": "explicit", "count": 1},
        {"tool": "lookup", "view": "unlabelled", "run_identity": "unrecorded", "count": 1}]}


def test_command_line_reports_errors_without_a_traceback(saved, monkeypatch, capsys):
    directory, write = saved
    run = lambda *argv: (monkeypatch.setattr(sys, "argv", ["evaluation_protocol.py", *map(str, argv)]), ep.main())[1]
    assert run("freeze", write(), "--directory", directory) == 0
    assert run("verify", directory / "protocol-v1.json") == 0
    log = directory / "log.jsonl"
    log.write_text("")
    assert run("usage", "--telemetry", log) == 0
    capsys.readouterr()
    with pytest.raises(SystemExit) as stop:
        run("verify", directory / "absent.json")
    assert stop.value.code == 2 and "Traceback" not in capsys.readouterr().err
