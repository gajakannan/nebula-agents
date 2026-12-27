#!/usr/bin/env python3
"""Freeze and verify the retrieval evaluation protocol. Offline; never starts a model trial.

A protocol version and the files it cites (tasks, answer key, baseline manifest,
hidden tests) are hashed together, so results can name exactly what they were
judged against. Versions are append-only: an amendment is a new file that cites
its predecessor's hash.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess

import kg_common as kg

COHORTS = ("feature-first", "known-source")
ARMS = ("f0010", "f0011")
REQUIRED = {"version", "supersedes", "cohorts", "arms", "schedule", "stopping", "limits", "thresholds",
            "cache_regime", "follow_up_classes", "s0005_trigger", "sampling", "economics", "session_rules",
            "authorization", "files"}
RUN_ARTIFACTS = re.compile(r"planning-mds/operations/evidence/runs/\d{4}-\d{2}-\d{2}-[a-z0-9]{8}/artifacts(/|$)")
RETRIEVAL_TOOLS = {"lookup", "hint", "blast", "risk", "diff-impact", "kg_context"}


class ProtocolError(ValueError):
    """The protocol or a file it cites is invalid; nothing was written."""


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _run_file(directory: Path, rel: str) -> Path:
    pure = PurePosixPath(rel)
    path = directory / rel
    if pure.is_absolute() or ".." in pure.parts or not path.is_file() or any(
            p.is_symlink() for p in [path, *path.parents] if p.is_relative_to(directory)):
        raise ProtocolError(f"cited file is missing or outside the protocol folder: {rel}")
    return path


def validate(protocol: dict) -> None:
    missing = REQUIRED - protocol.keys()
    if missing:
        raise ProtocolError(f"protocol is missing: {', '.join(sorted(missing))}")
    if not isinstance(protocol["version"], int) or isinstance(protocol["version"], bool) or protocol["version"] < 1:
        raise ProtocolError("version must be a positive integer")
    if set(protocol["cohorts"]) != set(COHORTS) or set(protocol["arms"]) != set(ARMS):
        raise ProtocolError("both cohorts and both arms are required")
    if not {"tasks.json", "answer-key.json"} <= set(protocol["files"]):
        raise ProtocolError("tasks.json and answer-key.json must be cited")
    trials = protocol["schedule"]
    cells = Counter((t["cohort"], t["task"], t["pair"], t["arm"]) for t in trials)
    pairs = {cell[:3] for cell in cells}
    if set(cells) != {(*pair, arm) for pair in pairs for arm in ARMS} or set(cells.values()) != {1}:
        raise ProtocolError("every pair needs exactly one trial per arm")
    for cohort in COHORTS:
        firsts = Counter(t["arm"] for t in trials if t["cohort"] == cohort and t["order"] == 1)
        if set(firsts) != set(ARMS) or abs(firsts[ARMS[0]] - firsts[ARMS[1]]) > 1:
            raise ProtocolError(f"{cohort}: arm order is not counterbalanced")
        if min(Counter(p[1] for p in pairs if p[0] == cohort).values()) < 3:
            raise ProtocolError(f"{cohort}: each task needs at least three pairs")


def _strings(value: object) -> list[str]:
    if isinstance(value, dict):
        return [s for v in value.values() for s in _strings(v)]
    if isinstance(value, list):
        return [s for v in value for s in _strings(v)]
    return [value] if isinstance(value, str) else []


def leaks(tasks: list[dict], key: dict) -> list[str]:
    """Expected source locations in feature-first inputs, or literal answers in any input."""
    found = []
    for task in tasks:
        text = "\n".join(_strings(task)).casefold()
        answer = key[task["id"]]
        hints = set()
        if task["cohort"] == "feature-first":
            if task.get("source"):
                found.append(f"{task['id']}: feature-first task has a source selector")
            for source in answer["sources"]:
                hints |= {source["path"], PurePosixPath(source["path"]).name, source["symbol"]}
        for check in answer.get("checks", []):
            # Values the prompt offers as choices are not disclosures.
            hints |= {s for s in _strings(check["expected"])
                      if s not in task.get("choices", []) and len(s) > 3}
        found += [f"{task['id']}: input contains {hint!r}" for hint in sorted(hints) if hint.casefold() in text]
    return found


def check_sources(key: dict, snapshots: dict, repositories: dict[str, Path]) -> list[str]:
    """Compare every answer-key anchor with the pinned revision, read straight from Git."""
    errors = []
    for owner, entry in key.items():
        for source in entry["sources"]:
            name = source["repository"]
            shown = subprocess.run(["git", "-C", str(repositories[name]), "show",
                                    f"{snapshots[name]}:{source['path']}"], capture_output=True, timeout=60)
            lines = shown.stdout.decode("utf-8", "replace").split("\n")
            start, end = source["line"], source["end_line"]
            if shown.returncode or _sha256(shown.stdout) != source["file_sha256"]:
                errors.append(f"{owner}: {source['path']} differs from the pinned snapshot")
            elif not 1 <= start <= end <= len(lines) or source["symbol"] not in lines[start - 1]:
                errors.append(f"{owner}: {source['symbol']} is not at {source['path']}:{start}")
    return errors


def score(entry: dict, answer: dict) -> dict:
    """Mechanical comparison with the answer key: exactly its fields, and values equal as JSON,
    so 1, "1" and true differ. Lists are unordered sets."""
    def normal(value: object) -> object:
        return sorted({json.dumps(v, sort_keys=True) for v in value}) if isinstance(value, list) \
            else json.dumps(value, sort_keys=True)

    answer = answer if isinstance(answer, dict) else {}
    results = {check["field"]: check["field"] in answer and normal(answer[check["field"]]) == normal(check["expected"])
               for check in entry["checks"]}
    unexpected = sorted(answer.keys() - results.keys())
    return {"accepted": bool(results) and all(results.values()) and not unexpected,
            "checks": results, "unexpected_fields": unexpected}


def _versions(directory: Path) -> dict[int, Path]:
    return {int(p.stem.rsplit("-v", 1)[1]): p for p in directory.glob("protocol-v*.json")
            if re.fullmatch(r"protocol-v\d+", p.stem)}


def freeze(draft: Path, directory: Path) -> dict:
    directory = directory.resolve()
    root = kg.REPO_ROOT.resolve()
    if not directory.is_relative_to(root) or not RUN_ARTIFACTS.match(directory.relative_to(root).as_posix()):
        raise ProtocolError("protocols are saved only under a run's artifacts folder")
    protocol = json.loads(draft.read_text(encoding="utf-8"))
    validate(protocol)
    existing = _versions(directory)
    latest = max(existing, default=0)
    if protocol["version"] != latest + 1:
        raise ProtocolError(f"next version is {latest + 1}; earlier versions are never replaced")
    if protocol["supersedes"] != (_sha256(existing[latest].read_bytes()) if latest else None):
        raise ProtocolError("supersedes must be the previous version's sha256, or null for version 1")
    tasks = json.loads(_run_file(directory, "tasks.json").read_text(encoding="utf-8"))["tasks"]
    key = json.loads(_run_file(directory, "answer-key.json").read_text(encoding="utf-8"))["tasks"]
    if {t["id"] for t in tasks} != set(key) or {t["task"] for t in protocol["schedule"]} != set(key):
        raise ProtocolError("schedule, tasks and answer key must name the same tasks")
    found = leaks(tasks, key)
    if found:
        raise ProtocolError("task inputs disclose answers: " + "; ".join(found))
    protocol["files"] = {rel: _sha256(_run_file(directory, rel).read_bytes()) for rel in sorted(protocol["files"])}
    data = json.dumps(protocol, indent=2, sort_keys=True, ensure_ascii=False).encode() + b"\n"
    target = directory / f"protocol-v{protocol['version']}.json"
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
    with os.fdopen(fd, "wb") as out:
        out.write(data)
    target.with_suffix(".sha256").write_text(f"{_sha256(data)}  {target.name}\n", encoding="utf-8")
    return {"protocol": target.name, "version": protocol["version"], "sha256": _sha256(data)}


def verify(path: Path) -> dict:
    data = path.read_bytes()
    recorded = path.with_suffix(".sha256").read_text(encoding="utf-8").split()[0]
    if _sha256(data) != recorded:
        raise ProtocolError("protocol bytes do not match the recorded sha256")
    protocol = json.loads(data)
    validate(protocol)
    for rel, expected in protocol["files"].items():
        if _sha256(_run_file(path.parent.resolve(), rel).read_bytes()) != expected:
            raise ProtocolError(f"cited file changed after freezing: {rel}")
    return {"protocol": path.name, "version": protocol["version"], "sha256": recorded, "files": len(protocol["files"])}


def usage(telemetry: Path) -> dict:
    """Count recorded retrieval calls. Unlabelled and unattributed calls stay visible as such."""
    counts: Counter = Counter()
    days, invalid = [], 0
    for line in telemetry.read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(line)
            tool, payload = event["tool"], event.get("payload") or {}
            days.append(event["ts"][:10])
        except (ValueError, KeyError, TypeError):
            invalid += 1
            continue
        if tool in RETRIEVAL_TOOLS:
            counts[(tool, payload.get("view") or "unlabelled", event.get("run_identity_source") or "unrecorded")] += 1
    return {"events": len(days), "invalid_lines": invalid, "first": min(days, default=None),
            "last": max(days, default=None),
            "retrieval_calls": [{"tool": t, "view": v, "run_identity": i, "count": n}
                                for (t, v, i), n in sorted(counts.items())]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("freeze", help="validate a draft and save it as the next version")
    command.add_argument("draft", type=Path)
    command.add_argument("--directory", type=Path, required=True)
    command = commands.add_parser("verify", help="recheck a frozen version and every file it cites")
    command.add_argument("protocol", type=Path)
    command = commands.add_parser("usage", help="summarize recorded retrieval calls")
    command.add_argument("--telemetry", type=Path, default=kg.DEFAULT_TELEMETRY_PATH)
    args = parser.parse_args()
    try:
        if args.command == "freeze":
            result = freeze(args.draft, args.directory)
        elif args.command == "verify":
            result = verify(args.protocol)
        else:
            result = usage(args.telemetry)
    except (ProtocolError, OSError, KeyError, TypeError, IndexError, ValueError) as exc:
        parser.exit(2, f"evaluation protocol: {type(exc).__name__}: {str(exc)[:600]}\n")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
