#!/usr/bin/env python3
"""Offline paired retrieval benchmark. Never makes paid model calls."""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import statistics
import time

import kg_common as kg
import routing
import lookup

FIXTURE = Path(__file__).parent / "tests/fixtures/value-benchmark"


def check_contracts(checks: list[dict], sources: dict[str, bytes], discovered: set[str], routes: list[dict]) -> list[dict]:
    """Source-grounded golden assertions, independent of the graph's expected answers."""
    results = []
    ids = [s["id"] for route in routes for s in route["symbols"]]
    for check in checks:
        rel = check["file"]
        ok = rel in discovered and rel in sources
        content = sources.get(rel, b"").decode()
        if check["kind"] == "python-definition":
            expected = ast.parse(check["definition"]).body[0]
            actual = [n for n in ast.walk(ast.parse(content)) if isinstance(n, type(expected)) and getattr(n, "name", None) == expected.name]
            ok = ok and len(actual) == 1 and ast.dump(actual[0]) == ast.dump(expected)
        elif check["kind"] == "source-contract":
            # Minimal TS/C# fixtures have a literal, independently reviewed declaration.
            ok = ok and content.strip() == check["declaration"]
        elif check["kind"] == "dependency":
            tree = ast.parse(content)
            ok = ok and any(isinstance(n, ast.ImportFrom) and n.module == check["module"] and
                any(a.name == check["symbol"] for a in n.names) for n in tree.body)
            caller = next((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == check["caller"]), None)
            ok = ok and caller is not None and any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                and n.func.id == check["symbol"] for n in ast.walk(caller))
        elif check["kind"] == "range":
            lines = content.splitlines()
            ok = ok and 1 <= check["line"] <= check["end_line"] <= len(lines)
            matching = [r for r in routes if r["file"] == rel]
            ok = ok and any(s["line"] == check["line"] and s["end_line"] == check["end_line"]
                           for r in matching for s in r["symbols"])
        else:
            raise ValueError("unknown golden correctness check")
        results.append({"kind": check["kind"], "file": rel, "passed": bool(ok)})
    results.append({"kind": "distinct-symbol-identities", "passed": len(ids) == len(set(ids))})
    return results


def evaluate_model_trials(trials: list[dict] | None) -> dict:
    if not trials:
        return {"status": "inconclusive", "reason": "no attributed paired model trials", "net_tokens": None}
    required = {"pair", "method", "snapshot", "task", "model", "cache_policy", "stopping_rule",
                "input", "cached_input", "output", "verified_correct", "order"}
    pairs = {}
    for trial in trials:
        if not required <= trial.keys() or trial["method"] not in {"baseline", "kg"}:
            raise ValueError("incomplete controlled model trial")
        if any(not isinstance(trial[k], int) or isinstance(trial[k], bool) or trial[k] < 0
               for k in ["input", "cached_input", "output"]):
            raise ValueError("usage must be measured nonnegative integer categories")
        pair = pairs.setdefault(trial["pair"], {})
        if trial["method"] in pair:
            raise ValueError("duplicate trial method in pair")
        pair[trial["method"]] = trial
    for pair in pairs.values():
        if set(pair) != {"baseline", "kg"} or any(pair["baseline"][k] != pair["kg"][k]
            for k in ["snapshot", "task", "model", "cache_policy", "stopping_rule"]):
            raise ValueError("unpaired or incomparable model trials")
    if len(pairs) < 3 or len({p["baseline"]["order"] for p in pairs.values()}) < 2:
        return {"status": "inconclusive", "reason": "at least three counterbalanced pairs required", "net_tokens": None}
    if any(p["kg"]["verified_correct"] is not True for p in pairs.values()):
        return {"status": "regression", "net_tokens": None}
    # Authoring/maintenance/repair and observed reuse are additional measured costs.
    return {"status": "retrieval-measured-total-economics-inconclusive", "paired_trials": len(pairs),
            "net_tokens": None, "reason": "total economics also requires attributed maintenance and observed reuse"}


TOKEN_KINDS = ("uncached_input", "cache_read", "cache_write", "output")
OUTCOMES = {"accepted", "failed", "blocked"}


def _measured(trial: dict) -> int | None:
    """All tokens of a trial's sessions, or None when any category is unknown."""
    tokens = trial["tokens"]
    if tokens is None or any(tokens.get(kind) is None for kind in TOKEN_KINDS):
        return None
    values = [tokens[kind] for kind in TOKEN_KINDS]
    if any(type(v) is not int or v < 0 for v in values):
        raise ValueError("token categories must be nonnegative integers or null")
    return sum(values)  # Reasoning is reported separately; vendors already count it as output.


def _arm(trials: list[dict]) -> dict:
    """Every attempted trial counts here, whatever its outcome."""
    outcomes = Counter(t["outcome"] for t in trials)
    totals = [_measured(t) for t in trials]
    known = bool(totals) and None not in totals
    accepted, attempts = outcomes["accepted"], len(trials)
    mean = lambda name: statistics.fmean(v) if (v := [t[name] for t in trials if t.get(name) is not None]) else None
    return {"attempted": attempts, **{name: outcomes[name] for name in sorted(OUTCOMES)},
            "acceptance_rate": accepted / attempts if attempts else None,
            "blocked_rate": outcomes["blocked"] / attempts if attempts else None,
            "missed_mandatory_references": sum(t["missed_mandatory_references"] for t in trials),
            "stale_ranges_as_current": sum(t["stale_ranges_as_current"] for t in trials),
            "tokens": {k: sum(t["tokens"][k] for t in trials) for k in TOKEN_KINDS} if known else None,
            "reasoning_tokens": sum(t["tokens"]["reasoning"] for t in trials)
                if known and all(t["tokens"].get("reasoning") is not None for t in trials) else None,
            "tokens_per_accepted_task": sum(totals) / accepted if known and accepted else None,
            "mean_latency_seconds": mean("latency_seconds"), "mean_tool_calls": mean("tool_calls"),
            "mean_raw_reads": mean("raw_reads")}


def _cohort(trials: list[dict], scheduled: int, thresholds: dict) -> dict:
    arms = {arm: _arm([t for t in trials if t["arm"] == arm]) for arm in ("f0010", "f0011")}
    base, candidate = arms["f0010"], arms["f0011"]
    pairs: dict[tuple, dict[str, int | None]] = {}
    for t in trials:
        pairs.setdefault((t["cohort"], t["task"], t["pair"]), {})[t["arm"]] = _measured(t)
    both = [p for p in pairs.values() if len(p) == 2 and all(p.values())]
    ratios = [math.log(p["f0011"] / p["f0010"]) for p in both]
    deviation = statistics.stdev(ratios) if len(ratios) > 1 else None
    out = {"scheduled_trials": scheduled, "missing_trials": scheduled - len(trials), "arms": arms,
           "paired": {"complete_pairs": len(both),
                      "mean_token_difference": statistics.fmean(p["f0011"] - p["f0010"] for p in both) if both else None,
                      "mean_log_ratio": statistics.fmean(ratios) if ratios else None, "log_ratio_deviation": deviation}}
    lost = candidate["missed_mandatory_references"] or candidate["stale_ranges_as_current"]
    # Acceptance is comparable only over the same completed schedule; a wrong complete answer is a miss at once.
    if lost or (not out["missing_trials"] and trials and candidate["accepted"] < base["accepted"]):
        return {**out, "status": "regressed", "reason": "quality"}
    per = base["tokens_per_accepted_task"], candidate["tokens_per_accepted_task"]
    if out["missing_trials"] or not trials:
        return {**out, "status": "inconclusive", "reason": "scheduled trials are missing"}
    if None in per:
        return {**out, "status": "inconclusive", "reason": "tokens per accepted task is undefined"}
    out["token_change_per_accepted_task"] = per[1] / per[0] - 1
    if out["token_change_per_accepted_task"] > -thresholds["economics"]["smallest_effect_of_interest"]:
        return {**out, "status": "inconclusive", "reason": "saving is below the smallest effect of interest"}
    return {**out, "status": "promising", "reason": None}


def _triggers(trials: list[dict], protocol: dict) -> dict:
    """Per-capability follow-up rates. A rate only allows S0005; an operator still has to decide."""
    rule, result = protocol["s0005_trigger"], {}
    for capability, classes in sorted(rule["capabilities"].items()):
        rates = {}
        for cohort in sorted(protocol["cohorts"]):
            mine = [t for t in trials if t["cohort"] == cohort and t["arm"] == "f0011"]
            observed = [t for t in mine if t.get("follow_ups") is not None]
            hits = sum(any(t["follow_ups"].get(c, 0) for c in classes) for t in observed)
            rates[cohort] = {"trials": len(mine), "observed": len(observed), "with_need": hits,
                             "rate": hits / len(mine) if mine else None}
        result[capability] = {"cohorts": rates, "threshold": rule["threshold"], "threshold_met": any(
            r["rate"] is not None and r["rate"] >= rule["threshold"] for r in rates.values())}
    return result


def evaluate_accepted_tasks(trials: list[dict] | None, protocol: dict) -> dict:
    """Score a frozen-protocol pilot by accepted task, beside the unchanged v1 trial format.

    Never `measured`: that needs the confirmatory sample, which a later protocol version must define."""
    sha256 = hashlib.sha256(json.dumps(protocol, indent=2, sort_keys=True, ensure_ascii=False).encode() + b"\n").hexdigest()
    result = {"contract_version": 2, "protocol_version": protocol["version"], "protocol_sha256": sha256, "dollars_saved": None}
    if not trials:
        return {**result, "status": "inconclusive", "reason": "trials_declined", "trial_criteria": "not run"}
    schedule = {(t["cohort"], t["task"], t["pair"], t["arm"]): t["order"] for t in protocol["schedule"]}
    required = {"protocol_sha256", "cohort", "task", "pair", "arm", "order", "session_ids", "outcome", "tokens",
                "missed_mandatory_references", "stale_ranges_as_current"}
    seen, sessions = set(), set()
    for trial in trials:
        if not required <= trial.keys() or trial["outcome"] not in OUTCOMES:
            raise ValueError("incomplete trial record")
        cell = (trial["cohort"], trial["task"], trial["pair"], trial["arm"])
        if trial["protocol_sha256"] != sha256 or schedule.get(cell) != trial["order"] or cell in seen:
            raise ValueError("trial does not match one scheduled cell of this protocol")
        ids = trial["session_ids"]
        if not isinstance(ids, list) or not ids or len(set(ids)) != len(ids) or sessions & set(ids):
            raise ValueError("each trial needs its own dedicated sessions")
        for name in ("missed_mandatory_references", "stale_ranges_as_current"):
            if type(trial[name]) is not int or trial[name] < 0:
                raise ValueError("quality counts must be nonnegative integers")
        if set(trial.get("follow_ups") or {}) - set(protocol["follow_up_classes"]):
            raise ValueError("unknown follow-up class")
        seen.add(cell)
        sessions |= set(ids)
    planned = Counter(cell[0] for cell in schedule)
    cohorts = {name: _cohort([t for t in trials if t["cohort"] == name], planned[name], protocol["thresholds"])
               for name in sorted(protocol["cohorts"])}
    states = {c["status"] for c in cohorts.values()}
    status = "regressed" if "regressed" in states else "promising" if states == {"promising"} else "inconclusive"
    return {**result, "status": status, "reason": None if status == "promising" else "; ".join(
                f"{name}: {c['reason']}" for name, c in cohorts.items() if c["status"] == status),
            "cohorts": cohorts, "overall": {arm: _arm([t for t in trials if t["arm"] == arm]) for arm in ("f0010", "f0011")},
            "expansion": _triggers(trials, protocol),
            "limitation": "A pilot cannot establish measured savings or justify default promotion"}


def run(fixture: Path = FIXTURE, trials: list[dict] | None = None) -> dict:
    golden = json.loads((fixture / "golden.json").read_text())
    graph = json.loads((fixture / "graph.json").read_text())
    sources = {p.relative_to(fixture).as_posix(): p.read_bytes() for p in sorted((fixture / "src").rglob("*")) if p.is_file()}
    snapshot = hashlib.sha256(b"".join(k.encode() + b"\0" + v for k, v in sources.items())).hexdigest()
    old_root, old_dir = kg.REPO_ROOT, kg.KG_DIR
    kg.REPO_ROOT, kg.KG_DIR = fixture.resolve(), fixture.resolve() / "planning-mds/knowledge-graph"
    results = []
    try:
        for task in golden["tasks"]:
            pattern = re.compile(task["pattern"])
            started = time.perf_counter()
            baseline = {p for p, data in sources.items() if pattern.search(data.decode())}
            baseline_latency = time.perf_counter() - started
            started = time.perf_counter()
            route = routing.build_routes(task["target"], graph)
            candidates = {r["file"] for r in route["routes"]}
            # Every incomplete route requires a bounded source fallback in this small fixture.
            fallback = not route["complete"]
            if fallback:
                candidates.update(sources)
            found = {p for p in candidates if p in sources and pattern.search(sources[p].decode())}
            expected = set(task["relevant_files"])
            checks = check_contracts(task.get("checks", []), sources, found, route["routes"])
            baseline_checks = check_contracts([c for c in task.get("checks", []) if c["kind"] != "range"], sources, baseline, [])
            correct = expected <= baseline and expected <= found and all(c["passed"] for c in checks + baseline_checks)
            legacy = lookup.lookup_by_target(task["target"], graph, tier=4, fields="full", allow_missing=True)
            compact_bytes = len(routing.serialize_bounded(route))
            results.append({"id": task["id"], "correct": correct,
                "baseline_recall": len(expected & baseline) / len(expected) if expected else 1.0,
                "kg_recall": len(expected & found) / len(expected) if expected else 1.0,
                "relevant_files": sorted(expected), "baseline_found": sorted(baseline), "kg_found": sorted(found),
                "correctness_checks": checks, "baseline_correctness_checks": baseline_checks,
                "scoped_fallback": fallback, "baseline_files_searched": len(sources), "kg_files_searched": len(candidates),
                "baseline_bytes_read": sum(map(len, sources.values())),
                "kg_bytes_read": sum(len(sources[p]) for p in candidates if p in sources),
                "baseline_latency_seconds": baseline_latency, "kg_latency_seconds": time.perf_counter() - started,
                "routing_bytes": compact_bytes, "legacy_bytes": len(routing._encode(legacy)),
                "input_tokens": None, "cached_input_tokens": None, "output_tokens": None})
    finally:
        kg.REPO_ROOT, kg.KG_DIR = old_root, old_dir
    passed = all(r["correct"] for r in results)
    mapped = [r for r in results if r["id"] != "unmapped"]
    compact_smaller = sum(r["routing_bytes"] for r in mapped) < sum(r["legacy_bytes"] for r in mapped)
    return {"contract_version": 1, "fixture_version": golden["version"], "source_snapshot": snapshot,
        "accuracy": "pass" if passed else "regression", "compact_smaller_on_mapped_suite": compact_smaller, "tasks": results,
        "golden_provenance": golden["provenance"], "method": "same snapshot; independent literal expected files; exhaustive textual baseline; routed raw verification with fallback",
        "model_economics": evaluate_model_trials(trials), "dollars_saved": None,
        "authoring_tokens": None, "maintenance_tokens": None, "repair_tokens": None,
        "observed_later_reuse": None, "observation_horizon": None, "amortized_cost": None,
        "limitation": "Offline fixture accuracy and response bytes do not prove model accuracy or net token savings"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", type=Path, default=FIXTURE)
    parser.add_argument("--trials", type=Path)
    parser.add_argument("--protocol", type=Path, help="Frozen S0001 protocol: score --trials by accepted task instead; "
                        "without --trials, record that trials were declined")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        if args.protocol:
            import evaluation_protocol
            evaluation_protocol.verify(args.protocol)
            result = evaluate_accepted_tasks(json.loads(args.trials.read_text()) if args.trials else None,
                                             json.loads(args.protocol.read_text()))
            print(json.dumps(routing.export(args.output, result) if args.output else result, indent=2))
            return 0
        result = run(args.fixture, json.loads(args.trials.read_text()) if args.trials else None)
        print(json.dumps(routing.export(args.output, result) if args.output else result, indent=2))
        return 0 if result["accuracy"] == "pass" and result["compact_smaller_on_mapped_suite"] else 1
    except (ValueError, OSError, KeyError, TypeError):
        parser.exit(2, "benchmark: invalid fixture or measured trial contract\n")


if __name__ == "__main__":
    raise SystemExit(main())
