import copy
import hashlib
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import benchmark

REPO = Path(__file__).resolve().parents[3]
PROTOCOL_PATH = Path(__file__).parent / "fixtures/accepted-tasks/protocol-v1.json"
PROTOCOL = json.loads(PROTOCOL_PATH.read_text())
SHA = hashlib.sha256(PROTOCOL_PATH.read_bytes()).hexdigest()
FROZEN = REPO / "planning-mds/operations/evidence/runs/2026-12-25-6a332607/artifacts/s0001/protocol-v1.sha256"


@pytest.mark.skipif(not FROZEN.is_file(), reason="the frozen protocol exists only in nebula-agents")
def test_the_fixture_is_the_frozen_protocol_and_the_command_accepts_it(monkeypatch, capsys):
    assert SHA == FROZEN.read_text().split()[0]
    monkeypatch.setattr(sys, "argv", ["benchmark", "--protocol", str(FROZEN.with_suffix(".json"))])
    assert benchmark.main() == 0 and json.loads(capsys.readouterr().out) == score(None)


def trials(saving=0.4, **changes):
    rows = []
    for n, cell in enumerate(PROTOCOL["schedule"]):
        size = 1000 + 50 * cell["pair"]
        size = int(size * (1 - saving)) if cell["arm"] == "f0011" else size
        rows.append({"protocol_sha256": SHA, **{k: cell[k] for k in ("cohort", "task", "pair", "arm", "order")},
                     "session_ids": [f"s{n}"], "outcome": "accepted", "missed_mandatory_references": 0, "stale_ranges_as_current": 0,
                     "tokens": {"uncached_input": size, "cache_read": 10, "cache_write": 5, "output": 5, "reasoning": 3},
                     "follow_ups": {}, "latency_seconds": 10.0, "tool_calls": 4, "raw_reads": 2, **changes})
    return rows


def pick(rows, cohort, arm):
    return [t for t in rows if t["cohort"] == cohort and t["arm"] == arm]


def score(rows):
    return benchmark.evaluate_accepted_tasks(rows, PROTOCOL)


def test_a_clean_saving_is_promising_but_never_measured():
    result = score(trials())
    assert result["status"] == "promising" and result["protocol_sha256"] == SHA and result["dollars_saved"] is None
    arm = result["cohorts"]["feature-first"]["arms"]["f0010"]
    assert arm["tokens_per_accepted_task"] == 1100 + 20 and arm["reasoning_tokens"] == 27  # Reasoning is not added again.
    assert result["cohorts"]["feature-first"]["paired"]["complete_pairs"] == 9
    assert result["overall"]["f0010"]["attempted"] == 18


def test_failed_and_blocked_attempts_keep_their_cost():
    rows = trials()
    for arm in ("f0010", "f0011"):
        for trial, outcome in zip(pick(rows, "known-source", arm), ["failed", "blocked", "failed"]):
            trial["outcome"] = outcome
    arm = score(rows)["cohorts"]["known-source"]["arms"]["f0010"]
    assert (arm["accepted"], arm["failed"], arm["blocked"], arm["acceptance_rate"]) == (6, 2, 1, 6 / 9)
    assert arm["tokens_per_accepted_task"] == 9 * 1120 / 6


def test_zero_accepted_is_undefined():
    rows = trials()
    for trial in pick(rows, "known-source", "f0010") + pick(rows, "known-source", "f0011"):
        trial["outcome"] = "failed"
    result = score(rows)
    assert result["cohorts"]["known-source"]["arms"]["f0011"]["tokens_per_accepted_task"] is None
    assert result["status"] == "inconclusive" and result["cohorts"]["feature-first"]["status"] == "promising"


@pytest.mark.parametrize("tokens", [None, {"uncached_input": 5, "cache_read": None, "cache_write": 1, "output": 1}])
def test_unknown_tokens_stay_unknown_while_the_outcome_counts(tokens):
    rows = trials()
    pick(rows, "feature-first", "f0011")[0]["tokens"] = tokens
    cohort = score(rows)["cohorts"]["feature-first"]
    assert cohort["arms"]["f0011"]["tokens_per_accepted_task"] is None and cohort["arms"]["f0011"]["accepted"] == 9
    assert cohort["status"] == "inconclusive"


def test_one_cohort_losing_quality_regresses_the_whole_result():
    rows = trials()
    pick(rows, "known-source", "f0011")[0]["outcome"] = "failed"
    result = score(rows)
    assert result["status"] == "regressed" and result["cohorts"]["feature-first"]["status"] == "promising"
    for field in ("missed_mandatory_references", "stale_ranges_as_current"):
        rows = trials()[:2]  # A wrong complete answer counts at once, even before the schedule is finished.
        rows[1][field] = 1
        assert score(rows)["status"] == "regressed"


def test_missing_trials_and_small_savings_prove_nothing():
    result = score(trials()[:-1])
    assert result["status"] == "inconclusive" and sum(c["missing_trials"] for c in result["cohorts"].values()) == 1
    assert score(pick(trials(), "known-source", "f0010") + pick(trials(), "known-source", "f0011"))["status"] == "inconclusive"
    assert score(trials(saving=0.1))["status"] == "inconclusive"
    assert score(trials(saving=-0.5))["status"] == "inconclusive"


@pytest.mark.parametrize("change", [
    {"protocol_sha256": "0" * 64}, {"order": 3}, {"task": "XX"}, {"outcome": "skipped"}, {"session_ids": []}, {"session_ids": ["s1"]},
    {"session_ids": ["a", "a"]}, {"missed_mandatory_references": -1}, {"follow_ups": {"other": 1}},
    {"tokens": {"uncached_input": -1, "cache_read": 0, "cache_write": 0, "output": 0}},
    {"tokens": {"uncached_input": 1.5, "cache_read": 0, "cache_write": 0, "output": 0}}])
def test_records_that_break_the_protocol_are_rejected(change):
    rows = trials()
    rows[0].update(change)
    with pytest.raises(ValueError):
        score(rows)
    missing, repeated = trials(), trials()
    del missing[0]["outcome"]
    repeated.append({**repeated[0], "session_ids": ["new"]})
    for bad in (missing, repeated):
        with pytest.raises(ValueError):
            score(bad)


def test_follow_up_rates_are_per_cohort_and_unobserved_trials_do_not_trigger():
    rows = trials()
    mine = pick(rows, "feature-first", "f0011")
    mine[0]["follow_ups"] = {"omitted-source": 3, "expected-source-selection": 9}
    mine[1]["follow_ups"] = {"unknown": 40, "required-document-read": 9}
    mine[2]["follow_ups"] = None
    expansion = score(rows)["expansion"]
    first = expansion["continuation"]["cohorts"]["feature-first"]
    assert (first["with_need"], first["observed"], first["trials"]) == (1, 8, 9) and not expansion["continuation"]["threshold_met"]
    mine[3]["follow_ups"] = {"omitted-source": 1}
    expansion = score(rows)["expansion"]
    assert expansion["continuation"]["threshold_met"] and not expansion["call-paths-and-tests"]["threshold_met"]


def test_declined_trials_are_recorded_as_not_run():
    result = score(None)
    assert (result["status"], result["reason"], result["trial_criteria"]) == ("inconclusive", "trials_declined", "not run")


def test_an_altered_protocol_is_refused(tmp_path, monkeypatch):
    changed = copy.deepcopy(PROTOCOL)
    changed["s0005_trigger"]["threshold"] = 0.01
    (tmp_path / "protocol-v1.json").write_text(json.dumps(changed))
    (tmp_path / "protocol-v1.sha256").write_text(SHA + "\n")
    monkeypatch.setattr(sys, "argv", ["benchmark", "--protocol", str(tmp_path / "protocol-v1.json")])
    with pytest.raises(SystemExit):
        benchmark.main()
