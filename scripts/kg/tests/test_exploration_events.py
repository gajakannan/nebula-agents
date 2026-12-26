import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import exploration_events as E

ROOT = Path("/work/trial")


def packet(name, *, routes=(), documents=(), omitted=None, resolution="resolved", codes=(), symbols=(), snippet="src/a.py"):
    return {"contract_version": 1, "status": "partial", "receipt": {"id": name, "recorded": True},
            "scope": {"resolution": resolution, "requested": None}, "references": {"items": [{"path": d} for d in documents]},
            "related_decisions": [], "symbols": [{"file": f} for f in symbols], "routes": [{"file": r} for r in routes],
            "snippets": [{"path": snippet, "omitted_range": omitted}] if omitted else [], "diagnostics": [{"code": c} for c in codes]}


def transcript(tmp_path, *steps):
    """Steps are (tool name, input) or (tool name, input, result packet or text)."""
    lines = ["not json", json.dumps({"message": {"content": "SECRET PROMPT"}}), json.dumps(["list"])]
    for n, (name, data, *result) in enumerate(steps):
        lines.append(json.dumps({"message": {"content": [{"type": "text", "text": "SECRET"}, {"type": "tool_use", "id": str(n), "name": name, "input": data}]}}))
        if result:
            text = json.dumps(result[0]) if isinstance(result[0], dict) else result[0]
            content = text if n % 2 else [{"type": "text", "text": text}]
            lines.append(json.dumps({"message": {"content": [{"type": "tool_result", "tool_use_id": str(n), "content": content}]}}))
    path = tmp_path / "session.jsonl"
    path.write_text("\n".join(lines))
    return path


def run(path):
    return E.correlate(path, ROOT, trial="t", cohort="feature-first", task="FF-1")


def explore(result, **request):
    return ("mcp__kg__kg_explore", {"contract_version": 1, **request}, result)


FULL = packet("r1", routes=["src/a.py", "src/b.py"], documents=["docs/ADR-1.md"], omitted={"start": 50, "end": 90})


@pytest.mark.parametrize("step,label,path", [
    (("Read", {"file_path": "/work/trial/src/b.py"}), "expected-source-selection", "src/b.py"),
    (("Read", {"file_path": "/work/trial/docs/ADR-1.md"}), "required-document-read", "docs/ADR-1.md"),
    (("Read", {"file_path": "/work/trial/src/a.py", "offset": 60, "limit": 5}), "omitted-source", "src/a.py"),
    (("Read", {"file_path": "/work/trial/src/a.py", "offset": 1, "limit": 5}), "expected-source-selection", "src/a.py"),
    (("Bash", {"command": "sed -n '60,70p' src/a.py"}), "omitted-source", "src/a.py"),
    (("Bash", {"command": "cat docs/ADR-1.md"}), "required-document-read", "docs/ADR-1.md"),
    (("Bash", {"command": "python3 scripts/kg/explore.py --scope F0001 --path src/a.py:50-90"}), "omitted-source", "src/a.py"),
    (("Bash", {"command": "python3 scripts/kg/explore.py --symbol run"}), "expected-source-selection", None),
    (("Bash", {"command": "python3 scripts/kg/blast.py x"}), "call-path-or-test-need", None),
    (("mcp__kg__kg_blast", {"ref": "x"}), "call-path-or-test-need", None),
    (("Read", {"file_path": "/work/trial/tests/test_a.py"}), "call-path-or-test-need", "tests/test_a.py"),
    (("Bash", {"command": "cat src/b.py | head"}), "unknown", None),
    (("Bash", {"command": "cat $(echo src/b.py)"}), "unknown", None),
    (("Bash", {"command": "cat 'src/b.py"}), "unknown", None),
    (("Read", {"file_path": "/etc/passwd"}), "unknown", None),
    (("Read", {"file_path": "/work/trial/../x.py"}), "unknown", None),
    (("Grep", {"pattern": "SECRET"}), "unknown", None)])
def test_each_follow_up_is_classified_by_the_answer_before_it(tmp_path, step, label, path):
    result = run(transcript(tmp_path, explore(FULL, scope="F0001"), step))
    assert [(e["receipt"], e["class"], e["path"]) for e in result["events"]] == [("r1", label, path)]
    assert result["follow_ups"][label] == 1 and sum(result["follow_ups"].values()) == 1


def test_scope_choice_and_refused_ranges(tmp_path):
    first = packet("r1", resolution="ambiguous")
    second = packet("r2", symbols=["src/a.py"], codes=["range_untrusted"])
    result = run(transcript(tmp_path, explore(first, path="src/a.py"), explore(second, scope="F0002", symbol="run"),
                            ("Read", {"file_path": "/work/trial/src/a.py"})))
    assert [(e["receipt"], e["class"]) for e in result["events"]] == [("r1", "scope-resolution"), ("r2", "stale-or-untrusted")]
    assert [r["receipt"] for r in result["receipts"]] == ["r1", "r2"]


def test_an_older_answer_can_explain_a_later_read(tmp_path):
    result = run(transcript(tmp_path, explore(FULL, scope="F0001"), explore(packet("r2"), symbol="x"),
                            ("Read", {"file_path": "/work/trial/src/b.py"}), ("Read", {"file_path": "/work/trial/other.txt"})))
    assert [(e["receipt"], e["class"]) for e in result["events"][1:]] == [("r1", "expected-source-selection"), ("r2", "unknown")]


def test_only_metadata_is_kept_and_other_tools_are_ignored(tmp_path):
    result = run(transcript(tmp_path, ("Read", {"file_path": "/work/trial/src/a.py"}, "SECRET BODY"), explore("error text", scope="F1"),
                            explore(FULL, scope="F0001"), ("Edit", {"file_path": "/work/trial/src/a.py", "new_string": "SECRET"}),
                            ("Bash", {"command": "echo SECRET > src/a.py"}), ("Bash", {"command": ""})))
    assert result["retrieval_before_first_receipt"] == 1 and len(result["events"]) == 1
    assert "SECRET" not in json.dumps(result) and "echo" not in json.dumps(result)


def test_command_line_output_stays_under_the_run_folder(tmp_path, monkeypatch, capsys):
    path = transcript(tmp_path, explore(FULL, scope="F0001"))
    base = ["events", str(path), "--workspace", str(ROOT), "--trial", "t", "--cohort", "c", "--task", "k"]
    monkeypatch.setattr(sys, "argv", base)
    assert E.main() == 0 and json.loads(capsys.readouterr().out)["receipts"][0]["receipt"] == "r1"
    for extra in [["--output", str(tmp_path / "out.json")], ["--output", "scripts/kg/out.json"]]:
        monkeypatch.setattr(sys, "argv", [*base, *extra])
        with pytest.raises(SystemExit) as stopped:
            E.main()
        assert stopped.value.code == 2
