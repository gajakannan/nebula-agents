from pathlib import Path
import sys
import pytest
import shutil
import json

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import benchmark


def test_independent_task_answers_and_honest_offline_economics():
    result = benchmark.run()
    assert result["accuracy"] == "pass"
    assert result["compact_smaller_on_mapped_suite"]
    assert {t["id"] for t in result["tasks"]} == {"implementation", "impact", "authorization", "collision", "extension", "stale", "unmapped"}
    assert all(t["baseline_recall"] == t["kg_recall"] == 1 for t in result["tasks"])
    assert all(t["scoped_fallback"] == (t["id"] in {"stale", "unmapped"}) for t in result["tasks"])
    assert result["model_economics"]["status"] == "inconclusive" and result["dollars_saved"] is None


def test_incomplete_or_uncontrolled_trials_cannot_prove_savings():
    with pytest.raises(ValueError):
        benchmark.evaluate_model_trials([{"input": 2}])
    base = {"pair": "1", "method": "baseline", "snapshot": "same", "task": "t", "model": "m",
            "cache_policy": "cold", "stopping_rule": "verified", "input": 200, "cached_input": 0,
            "output": 20, "verified_correct": True, "order": "baseline-first"}
    trials = [base, {**base, "method": "kg"}]
    assert benchmark.evaluate_model_trials(trials)["status"] == "inconclusive"
    with pytest.raises(ValueError):
        benchmark.evaluate_model_trials([base, {**base, "method": "kg", "model": "different"}])


def test_auth_bypass_and_symbol_collision_are_benchmark_regressions(tmp_path):
    fixture = tmp_path / "benchmark"
    shutil.copytree(benchmark.FIXTURE, fixture)
    (fixture / "src/auth.py").write_text('AUTH_RULE = "only-owner"\ndef authorize(user, owner):\n    return True\n')
    result = benchmark.run(fixture)
    assert result["accuracy"] == "regression"
    assert not next(t for t in result["tasks"] if t["id"] == "authorization")["correct"]
