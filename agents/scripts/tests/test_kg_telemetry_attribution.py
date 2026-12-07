import importlib.util
from pathlib import Path
import sys
from datetime import datetime, timezone

SCRIPTS = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("kg_capture_attribution", SCRIPTS / "capture-run-telemetry.py")
capture = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = capture
spec.loader.exec_module(capture)


def turn(second, run="r1", msg="m1"):
    return capture.Turn(datetime(2026, 12, 5, 12, 0, second, tzinfo=timezone.utc),
        100, 80, 20, None, None, None, 10, None, run, msg, "session1")


def test_exact_identity_window_dedup_and_compacted_session(tmp_path):
    session = capture.Session(tmp_path / "original.jsonl", "codex", "/repo",
        turns=[turn(0), turn(5, msg="m2"), turn(6, run="other", msg="m3"), turn(7, run=None, msg="m4"), turn(30, msg="m5")])
    compacted = capture.Session(tmp_path / "compacted.jsonl", "codex", "/repo", turns=[turn(5, msg="m2")])
    selected, attribution = capture.select_run_turns([session, compacted], run_id="r1",
        start_utc="2026-12-05T12:00:01Z", end_utc="2026-12-05T12:00:20Z")
    assert [t.msg_id for t in selected] == ["m2"]
    assert attribution["excluded"] == {"outside_window": 2, "unknown_identity": 1, "different_run": 1, "duplicate": 1}
    assert attribution["economics"] == "inconclusive"


def test_no_turn_identity_falls_back_to_labelled_window_estimate(tmp_path):
    session = capture.Session(tmp_path / "session.jsonl", "claude", "/repo",
        turns=[turn(5, run=None), turn(6, run=None, msg="m2"), turn(30, run=None, msg="m3")])
    report = capture.build_report(run_id="r1", session=session,
        window=(turn(1).timestamp, turn(20).timestamp), phases=[], strict_attribution=True)
    assert report["totals"]["turns"] == 2 and report["totals"]["context_tokens"] == 200
    assert report["session_totals"]["context_tokens"] == 300
    assert report["attribution"]["method"] == "closed-window-without-turn-identity"
    assert report["attribution"]["economics"] == "window-estimate" and not report["attribution"]["complete"]


def test_other_run_in_window_keeps_strict_null_attribution(tmp_path):
    session = capture.Session(tmp_path / "session.jsonl", "claude", "/repo",
        turns=[turn(5, run=None), turn(6, run="other", msg="m2")])
    report = capture.build_report(run_id="r1", session=session,
        window=(turn(1).timestamp, turn(20).timestamp), phases=[], strict_attribution=True)
    assert report["totals"]["context_tokens"] is None
    assert report["attribution"]["economics"] == "inconclusive"


def test_strict_report_includes_identified_resumed_and_child_sessions(tmp_path):
    parent = capture.Session(tmp_path / "parent.jsonl", "codex", "/repo", turns=[turn(5)])
    resumed = capture.Session(tmp_path / "resumed.jsonl", "codex", "/repo", turns=[turn(7, msg="m2")])
    child = capture.Session(tmp_path / "child.jsonl", "claude", "/repo", turns=[turn(9, msg="m3")])
    report = capture.build_report(run_id="r1", session=parent, sessions=[parent, resumed, child],
        window=(turn(1).timestamp, turn(20).timestamp), phases=[], strict_attribution=True)
    assert report["totals"]["context_tokens"] == 300 and report["totals"]["turns"] == 3
    assert len(report["session_context"]) == 3
