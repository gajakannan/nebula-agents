#!/usr/bin/env python3
"""Link later retrieval in one trial session to the kg_explore response before it (F0011-S0006).

Reads a Claude Code transcript and writes metadata only: tool, repo-relative path, line
range and the S0001 follow-up class. Commands, prompts, results and source text are never
copied. A call this cannot interpret is `unknown`, which can never trigger S0005.
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
import json
from pathlib import Path, PurePosixPath
import re
import shlex
from typing import Any, Iterator

import routing

CLASSES = ("expected-source-selection", "required-document-read", "omitted-source", "call-path-or-test-need",
           "scope-resolution", "stale-or-untrusted", "unknown")
RELATIONSHIP_TOOLS = {"kg_blast", "blast.py", "diff-impact.py", "risk.py"}
SEARCH_TOOLS = {"Grep", "Glob", "kg_context", "kg_hint", "lookup.py", "hint.py"}
_UNTRUSTED = {"range_untrusted", "extraction_stale", "refresh_failed", "refresh_timeout", "extractor_unavailable", "source_drift"}
_EXPLORE = re.compile(r"(?:^|__)kg_explore$")


@dataclass(frozen=True)
class Call:
    id: str | None
    tool: str
    path: str | None = None
    start: int | None = None
    end: int | None = None
    request: dict | None = None  # kg_explore only


def _relative(value: Any, root: Path) -> str | None:
    """A repo-relative path, or None when it is not inside the trial workspace."""
    if not isinstance(value, str) or not value:
        return None
    path = PurePosixPath(value)
    if path.is_absolute():
        try:
            path = path.relative_to(root)
        except ValueError:
            return None
    return None if ".." in path.parts else path.as_posix()


def _explore_arguments(words: list[str]) -> dict:
    options = dict(zip(words, words[1:]))
    request = {name: options[f"--{name}"] for name in ("scope", "symbol", "path") if f"--{name}" in options}
    ranged = re.fullmatch(r"(.+):(\d+)-(\d+)", request.get("path", ""))
    if ranged:
        request.update(path=ranged[1], lines={"start": int(ranged[2]), "end": int(ranged[3])})
    return request


def _shell(identity: str | None, command: Any, root: Path) -> Call | None:
    """Only a single plain command is interpreted; anything composed stays unknown."""
    unknown = Call(identity, "shell")
    if not isinstance(command, str) or re.search(r"[|;&<>`$\n]", command):
        return unknown
    try:
        words = shlex.split(command)
    except ValueError:
        return unknown
    if not words:
        return None
    program = PurePosixPath(words[0]).name
    if program.startswith("python") and len(words) > 1:
        script = PurePosixPath(words[1]).name
        if script == "explore.py":
            return Call(identity, "kg_explore", request=_explore_arguments(words[2:]))
        if script in RELATIONSHIP_TOOLS | SEARCH_TOOLS:
            return Call(identity, script)
    if program == "cat" and len(words) == 2 and not words[1].startswith("-"):
        return Call(identity, "shell-read", _relative(words[1], root))
    if program == "sed" and len(words) == 4 and words[1] == "-n":
        lines = re.fullmatch(r"(\d+)(?:,(\d+))?p", words[2])
        if lines:
            return Call(identity, "shell-read", _relative(words[3], root), int(lines[1]), int(lines[2] or lines[1]))
    return unknown


def _call(block: dict, root: Path) -> Call | None:
    """A retrieval call, or None for tools that do not read the product."""
    name, data, identity = block.get("name"), block.get("input"), block.get("id")
    if not isinstance(name, str) or not isinstance(data, dict):
        return None
    if _EXPLORE.search(name):
        return Call(identity, "kg_explore", request={k: data[k] for k in ("scope", "symbol", "path", "lines") if k in data})
    short = name.rsplit("__", 1)[-1]
    if name == "Bash":
        return _shell(identity, data.get("command"), root)
    if name == "Read":
        offset, limit = data.get("offset"), data.get("limit")
        start = offset if type(offset) is int else None
        end = (start or 1) + limit - 1 if type(limit) is int else None
        return Call(identity, "Read", _relative(data.get("file_path"), root), start, end)
    if short in RELATIONSHIP_TOOLS | SEARCH_TOOLS:
        return Call(identity, short)
    return None


def _result_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    return "".join(b["text"] for b in content or [] if isinstance(b, dict) and isinstance(b.get("text"), str))


def _packet(content: Any) -> dict | None:
    try:
        packet = json.loads(_result_text(content))
        return packet if packet["receipt"]["id"] and packet["contract_version"] == 1 else None
    except (ValueError, KeyError, TypeError):
        return None


def _records(transcript: Path) -> Iterator[dict]:
    with transcript.open(encoding="utf-8", errors="replace") as lines:
        for line in lines:
            try:
                record = json.loads(line)
            except ValueError:
                continue
            if isinstance(record, dict):
                yield record


def _overlaps(call: Call, wanted: dict | None) -> bool:
    return wanted is not None and (call.start or 1) <= wanted["end"] and (call.end or wanted["end"]) >= wanted["start"]


def classify(call: Call, packet: dict) -> str:
    """The S0001 class that this packet explains, or unknown."""
    request = call.request or {}
    path = call.path or request.get("path")
    lines = request.get("lines") or {}
    if call.request is not None:
        call = Call(call.id, call.tool, path, lines.get("start"), lines.get("end"))
        if packet["scope"]["resolution"] != "resolved" and request.get("scope") not in (None, packet["scope"]["requested"]):
            return "scope-resolution"
    if path is not None and path in {r["path"] for r in [*packet["references"]["items"], *packet["related_decisions"]]}:
        return "required-document-read"
    for snippet in packet["snippets"]:
        if path == snippet["path"] and _overlaps(call, snippet["omitted_range"]):
            return "omitted-source"
    if any(row["code"] in _UNTRUSTED for row in packet["diagnostics"]) \
            and path is not None and path in {s["file"] for s in packet["symbols"]}:
        return "stale-or-untrusted"
    if call.tool in RELATIONSHIP_TOOLS:
        return "call-path-or-test-need"
    routed = {route["file"] for route in packet["routes"]}
    if path is not None and path in routed:
        return "expected-source-selection"
    if request.get("symbol") and routed:
        return "expected-source-selection"  # Naming a symbol is the documented step after a feature-only answer.
    if path is not None and routing.is_test_path(path):
        return "call-path-or-test-need"
    return "unknown"


def correlate(transcript: Path, root: Path, *, trial: str, cohort: str, task: str) -> dict:
    receipts: list[dict] = []
    packets: list[dict] = []
    events: list[dict] = []
    before = 0
    calls: dict[str | None, Call] = {}
    for record in _records(transcript):
        message = record.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        for block in content if isinstance(content, list) else []:
            if not isinstance(block, dict):
                continue
            if block.get("type") == "tool_result":
                asked = calls.get(block.get("tool_use_id"))
                packet = _packet(block.get("content")) if asked and asked.request is not None else None
                if packet:
                    packets.append(packet)
                    receipts.append({"receipt": packet["receipt"]["id"], "status": packet["status"]})
            elif block.get("type") == "tool_use":
                call = _call(block, root)
                if call is None:
                    continue
                calls[call.id] = call
                if not packets:
                    before += call.request is None
                    continue
                # The latest response that explains the call; otherwise it stays unknown against the latest one.
                index, label = len(packets) - 1, "unknown"
                for candidate in range(len(packets) - 1, -1, -1):
                    label = classify(call, packets[candidate])
                    if label != "unknown":
                        index = candidate
                        break
                request = call.request or {}
                lines = request.get("lines") or {}
                events.append({"receipt": packets[index]["receipt"]["id"], "sequence": len(events) + 1, "tool": call.tool,
                               "path": call.path or _relative(request.get("path"), root),
                               "start": call.start or lines.get("start"), "end": call.end or lines.get("end"), "class": label})
    counts = Counter(event["class"] for event in events)
    return {"contract_version": 1, "trial": trial, "cohort": cohort, "task": task, "receipts": receipts, "events": events,
            "retrieval_before_first_receipt": before, "follow_ups": {name: counts[name] for name in CLASSES},
            "limitation": "Covers tool calls in this transcript only; composed shell commands and reads outside it are unknown"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transcript", type=Path)
    parser.add_argument("--workspace", type=Path, required=True, help="The trial's checkout, used to shorten paths")
    for name in ("trial", "cohort", "task"):
        parser.add_argument(f"--{name}", required=True)
    parser.add_argument("--output", type=Path, help="Save under a run's artifacts folder instead of printing")
    args = parser.parse_args()
    try:
        result = correlate(args.transcript, args.workspace.absolute(), trial=args.trial, cohort=args.cohort, task=args.task)
        print(json.dumps(routing.export(args.output, result) if args.output else result, indent=2))
        return 0
    except (OSError, ValueError) as exc:
        parser.exit(2, f"exploration events: {type(exc).__name__}\n")


if __name__ == "__main__":
    raise SystemExit(main())
