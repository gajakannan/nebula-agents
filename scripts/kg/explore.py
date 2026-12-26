#!/usr/bin/env python3
"""Governed, source-backed exploration (F0011, ADR-011): `kg_explore` for the CLI and MCP.

One request returns the decisions that govern a scope and, when asked for, one exact
symbol or path range, inside hard byte and item limits. It is opt-in per checkout and
read-only apart from `.kg-state/`. The contract is planning-mds/schemas/kg-explore-v1.schema.json.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field, replace
import json
import os
from pathlib import Path
import re
import shlex
import sys
import time
from typing import Any, Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))


def _error(code: str, message: str) -> dict:
    return {"contract_version": 1, "status": "error", "error": {"code": code, "message": message[:300]}}


if __name__ == "__main__":
    # Modules bind the product's paths when imported, so an explicit selection has to come first.
    _early = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    _early.add_argument("--product-root", nargs="?")
    _chosen = _early.parse_known_args()[0].product_root
    if _chosen:
        os.environ["NEBULA_PRODUCT_ROOT"] = _chosen
try:
    import kg_common as kg
except SystemExit as refusal:  # The ambient-root guard; library callers keep the original exception.
    if __name__ != "__main__":
        raise
    print(json.dumps(_error("product_mismatch", str(refusal))))
    raise SystemExit(2) from None

from extraction_contract import atomic_write, digest
import index_cache
import references
from references import ReferenceResult, ScopeResult
import routing
from source_snippets import SourceFile, SourceProblem, load_source, read_contained, refusals, source_unchanged

CONTRACT_VERSION = 1
POLICY_VERSION = 1
CONFIG = f"{index_cache.STATE}/config.json"
MAX_ITEMS = 10_000
LIMITS = {"max_output_bytes": (routing.MIN_BYTES, routing.MAX_BYTES, routing.DEFAULT_BYTES),
          "max_items": (1, MAX_ITEMS, routing.DEFAULT_ITEMS)}
NO_SNAPSHOT = "0" * 64  # reference_input_id when the authored shards could not be read at all
_SCOPE = re.compile(r"F\d{4}(-S\d{4})?")


class Refused(Exception):
    """The request itself cannot be served; becomes the error response."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code, self.message = code, message


class _Drift(Exception):
    """Something changed between two reads of the same request."""


# --------------------------------------------------------------------------- request and opt-in

def validate_request(request: Any) -> dict:
    """The request with its limits filled in, or Refused. Messages never echo caller input."""
    def require(condition: bool, message: str) -> None:
        if not condition:
            raise Refused("invalid_request", message)

    integer = lambda value: type(value) is int
    require(isinstance(request, dict), "the request must be an object")
    known = {"contract_version", "scope", "symbol", "path", "lines", *LIMITS}
    require(not set(request) - known, "the request has an unknown field")
    require(integer(request.get("contract_version")) and request["contract_version"] == CONTRACT_VERSION,
            "contract_version must be 1")
    require(bool({"scope", "symbol", "path"} & set(request)), "give a scope, a symbol or a path")
    require(not {"symbol", "path"} <= set(request), "give a symbol or a path, not both")
    for name in {"scope", "symbol", "path"} & set(request):
        require(isinstance(request[name], str) and bool(request[name]), f"{name} must be a non-empty string")
    require("scope" not in request or bool(_SCOPE.fullmatch(request["scope"])), "scope must look like F0001 or F0001-S0001")
    if "lines" in request:
        lines = request["lines"]
        require("path" in request, "lines need a path")
        require(isinstance(lines, dict) and set(lines) == {"start", "end"} and all(map(integer, lines.values())),
                "lines must be an object with integer start and end")
        require(1 <= lines["start"] <= lines["end"], "lines must run from 1 or later, start before end")
    for name, (low, high, default) in LIMITS.items():
        value = request.get(name, default)
        require(integer(value) and low <= value <= high, f"{name} must be between {low} and {high}")
        request = {**request, name: value}
    return request


def enabled(root: Path) -> bool:
    """Opt-in state, read on every call. A missing, unreadable or unknown file means disabled."""
    try:
        config = json.loads(read_contained(root.resolve(), CONFIG))
        return (isinstance(config, dict) and type(config.get("contract_version")) is int
                and config["contract_version"] == CONTRACT_VERSION and config.get("enabled") is True)
    except (OSError, ValueError):
        return False


def set_enabled(root: Path, value: bool, *, run_id: str | None = None) -> None:
    root = root.resolve()
    folder = index_cache.state_folder(root)
    atomic_write(folder / "config.json", json.dumps({"contract_version": CONTRACT_VERSION, "enabled": value}).encode())
    _record(root, run_id, {"event": "opt_in_changed", "enabled": value, "outcome": "success"})


def _record(root: Path, run_id: str | None, event: dict) -> bool:
    """Append one telemetry event; report whether it was written."""
    with kg.selected_root(root):
        target = kg.DEFAULT_TELEMETRY_PATH
        if target.is_symlink() or target.parent.is_symlink():
            return False
        try:
            kg.emit_telemetry(target, run_id, "kg_explore", event)
            return True
        except OSError:
            return False


# --------------------------------------------------------------------------- evidence

@dataclass
class Snippet:
    source: SourceFile
    start: int
    end: int
    origin: str = "raw_request"
    trust: str = "unavailable"
    symbol_ids: tuple[str, ...] = ()


@dataclass
class Evidence:
    scope: ScopeResult
    references: ReferenceResult
    input_id: str
    snapshot: references.AuthoredSnapshot | None = None
    symbols: list[dict] = field(default_factory=list)
    snippet: Snippet | None = None
    routes: list[dict] = field(default_factory=list)
    extraction: str = "not_needed"
    extraction_id: str | None = None
    diagnostics: list[dict] = field(default_factory=list)
    raw_path: str | None = None        # where to look when an indexed range was refused


def _diagnostic(problem: Any) -> dict:
    return {"code": problem.code, "message": problem.message[:300]}


def _blocked(request: dict, problem: Any, snapshot: Any = None) -> Evidence:
    scope = request.get("scope")
    return Evidence(ScopeResult(scope, None, "explicit" if scope else "none", "not_found" if scope else "unmapped"),
                    ReferenceResult("blocked", "unverified", diagnostics=(_diagnostic(problem),)),
                    snapshot.input_id if snapshot else NO_SNAPSHOT, snapshot)


def _symbol_entry(symbol: dict) -> dict:
    return {"id": symbol["id"], "name": symbol["name"], "kind": symbol["kind"], "file": symbol["file"],
            "evidence": "legacy_unverified", "callsite": "unknown", "dispatch": "unknown"}


def _find_symbol(generation: index_cache.Generation, wanted: str) -> list[dict]:
    """By full ID, else by exact name or Container.name. Never a partial or closest match."""
    exact = generation.symbols.get(wanted)
    return [exact] if exact else [s for _id, s in sorted(generation.symbols.items())
                                  if wanted in (s["name"], f"{s.get('container')}.{s['name']}")]


def _routes(snapshot: references.AuthoredSnapshot, scope: ScopeResult, root: Path) -> list[dict]:
    """F0010's routed files in F0010's order, from authored relationships instead of the projection."""
    target = kg.normalize_target_id(scope.effective)
    if target in snapshot.stories and not snapshot.stories[target].get("affects"):
        target = snapshot.stories[target]["feature"]
    # The projection drops excluded features, and F0010's order counts features per concept.
    features = {i: f for i, f in snapshot.features.items() if i == target or not f.get("coverage_excluded")}
    bundle = {"all_nodes": {**snapshot.nodes, **features, **snapshot.stories}, "bindings": snapshot.bindings}
    with kg.selected_root(root):
        routes = routing.build_routes(target, bundle, max_items=None)["routes"]
    hidden = refusals(root, [route["file"] for route in routes])
    return [{"file": route["file"], "node_ids": route["node_ids"]} for route in routes if route["file"] not in hidden]


def _gather(request: dict, root: Path, refresh_seconds: float) -> Evidence:
    """One consistent reading of everything the request needs. Raises _Drift if it was not consistent."""
    path, snippet, found, early = request.get("path"), None, [], []
    pinned, extraction, extraction_id, raw_path = None, "not_needed", None, None

    if path is not None:
        try:
            source = load_source(root, path)
            lines = request.get("lines", {"start": 1, "end": len(source.lines)})
            part = source.slice(lines["start"], lines["end"])
            snippet = Snippet(source, part.start, part.end)
        except SourceProblem as problem:
            if problem.code == "path_forbidden":
                raise Refused(problem.code, problem.message) from problem
            early.append(_diagnostic(problem))
    elif "symbol" in request:
        try:
            pinned = references.load_snapshot(root, deadline=time.monotonic() + references.DEFAULT_SECONDS)
        except references.ReferenceProblem as problem:
            if problem.code == "reference_drift":
                raise _Drift from problem
            return _blocked(request, problem)
        result = index_cache.current_generation(root, pinned, seconds=refresh_seconds)
        extraction = result.status
        if result.problem:
            early.append(_diagnostic(result.problem))
        for generation in (result.generation,) if result.generation else result.candidates:
            found = _find_symbol(generation, request["symbol"])
            extraction_id = generation.id
            if found:
                break
        if len(found) == 1:
            path = found[0]["file"]
            try:
                source = load_source(root, path)
                where = index_cache.symbol_range(result, pinned, found[0], source, root)
                snippet = Snippet(source, where.start, where.end, where.origin, where.trust, (found[0]["id"],))
            except SourceProblem as problem:
                if problem.code == "source_drift" or (problem.code == "path_not_found" and result.generation):
                    raise _Drift from problem
                early.append(_diagnostic(problem))
                raw_path = path if problem.code == "range_untrusted" else None
        elif found:
            early.append({"code": "symbol_ambiguous", "message": f"{len(found)} symbols have this name; select one by ID"})
        elif extraction != "unavailable":
            early.append({"code": "symbol_not_found", "message": "no indexed symbol has this ID or exact name"})

    if request.get("scope") is None and path is None:
        # The symbol gave no single file, so nothing can say which scope governs it.
        scope, refs, snapshot = ScopeResult(None, None, "none", "unmapped"), ReferenceResult("incomplete", "current"), pinned
    else:
        snapshot, scope, refs = references.discover(root, request.get("scope"), path)
    if pinned and snapshot and pinned.input_id != snapshot.input_id:
        raise _Drift
    evidence = Evidence(scope, refs, snapshot.input_id if snapshot else NO_SNAPSHOT, snapshot)
    if refs.verdict == "blocked":
        return evidence
    evidence.symbols = [_symbol_entry(symbol) for symbol in found]
    evidence.snippet, evidence.raw_path, evidence.diagnostics = snippet, raw_path, early
    evidence.extraction, evidence.extraction_id = extraction, extraction_id
    if path is None and "symbol" not in request and scope.resolution == "resolved":
        evidence.routes = _routes(snapshot, scope, root)
    return evidence


def _still_true(evidence: Evidence, root: Path) -> bool:
    if evidence.snippet and not source_unchanged(root, [evidence.snippet.source]):
        return False
    if evidence.snapshot is None or evidence.references.freshness != "current":
        return True  # Nothing here is claimed to be current.
    try:
        return references.unchanged(evidence.snapshot, evidence.references, root,
                                    deadline=time.monotonic() + references.DEFAULT_SECONDS)
    except references.ReferenceProblem:
        return False


# --------------------------------------------------------------------------- composition

def _command(request: dict, **changes: Any) -> str:
    merged = {k: v for k, v in {**request, **changes}.items() if v is not None}
    parts = ["python3 scripts/kg/explore.py"]
    for name in ("scope", "symbol"):
        if name in merged:
            parts += [f"--{name}", shlex.quote(merged[name])]
    if "path" in merged:
        lines = merged.get("lines")
        parts += ["--path", shlex.quote(merged["path"] + (f":{lines['start']}-{lines['end']}" if lines else ""))]
    for name, (_low, _high, default) in LIMITS.items():
        if merged[name] != default:
            parts += [f"--{name.replace('_', '-')}", str(merged[name])]
    return " ".join(parts)


def _largest(maximum: int, fits: Callable[[int], bool]) -> int:
    """Largest count that fits, given that zero does and that larger counts are larger packets."""
    if fits(maximum):
        return maximum
    low, high = 0, maximum
    while high - low > 1:
        middle = (low + high) // 2
        low, high = (middle, high) if fits(middle) else (low, middle)
    return low


@dataclass(frozen=True)
class _Kept:
    """How much of each category, in reservation order, is in the packet."""
    scope_alternatives: int = 0
    mandatory_references: int = 0
    symbols: int = 0
    snippet_lines: int = 0
    related_decisions: int = 0
    routes: int = 0


class _Composer:
    """Builds candidate packets and measures the real encoding, so the limits hold by construction."""

    def __init__(self, request: dict, evidence: Evidence) -> None:
        self.request, self.evidence = request, evidence
        refs = evidence.references
        self.blocked = refs.verdict == "blocked"
        self.wants_source = "symbol" in request or "path" in request
        snippet = evidence.snippet
        self.total = _Kept(len(evidence.scope.alternatives), len(refs.mandatory), len(evidence.symbols),
                           snippet.end - snippet.start + 1 if snippet else 0,
                           0 if self.blocked else len(refs.related), len(evidence.routes))
        self.reasons: dict[str, str] = {}
        self.follow_up_limit = 8
        self.required: dict | None = None  # set when the mandatory references do not fit

    def items(self, kept: _Kept) -> int:
        return (kept.scope_alternatives + kept.mandatory_references + kept.symbols + bool(kept.snippet_lines)
                + kept.related_decisions + kept.routes)

    def _omitted(self, kept: _Kept) -> list[dict]:
        rows = []
        for name in _Kept.__dataclass_fields__:
            missing = getattr(self.total, name) - getattr(kept, name)
            if name == "snippet_lines" and missing and not kept.snippet_lines:
                name, missing = "snippets", 1
            if missing:
                rows.append({"category": name, "count": missing, "reason": self.reasons.get(name, "byte_limit")})
        if self.required:
            for row in rows:
                row["reason"] = row["reason"] if row["category"] == "mandatory_references" else "blocked"
        elif self.blocked and self.wants_source:
            rows.append({"category": "snippets", "count": 1, "reason": "blocked"})
        return rows

    def _diagnostics(self, kept: _Kept) -> list[dict]:
        rows = [*self.evidence.references.diagnostics, *self.evidence.diagnostics]
        if self.required:
            rows.insert(0, {"code": "reference_budget_exceeded",
                            "message": f"{self.total.mandatory_references} mandatory references do not fit; raise the limits"})
        elif self.total.snippet_lines and not kept.snippet_lines and self.reasons.get("snippets") != "item_limit":
            rows.append({"code": "line_too_long",
                         "message": f"line {self.evidence.snippet.start} does not fit in the remaining bytes"})
        if len(rows) > 8:
            rows = [*rows[:7], {"code": rows[7]["code"], "message": f"{len(rows) - 7} more problems were found"}]
        return rows

    def _follow_ups(self, kept: _Kept, omitted: list[dict]) -> list[dict]:
        request, evidence, rows = self.request, self.evidence, []
        add = lambda reason, command: rows.append({"reason": reason, "command": command})
        scope, snippet = evidence.scope, evidence.snippet
        if self.required:
            if all(self.required[name] <= LIMITS[name][1] for name in LIMITS):
                add("raise_limit", _command(request, **{n: max(self.required[n], request[n]) for n in LIMITS}))
            return rows
        if self.blocked:
            add("repair_graph", "python3 scripts/kg/validate.py --check-reproducible")
            return rows
        for alternative in scope.alternatives[:3]:
            add("select_scope", _command(request, scope=alternative))
        if scope.resolution == "mismatch":
            add("select_scope", _command(request, scope=None))
        elif scope.resolution == "not_found":
            add("repair_graph", f"python3 scripts/kg/lookup.py {scope.requested} --allow-missing")
        elif scope.resolution == "unmapped" and (request.get("path") or len(evidence.symbols) == 1):
            add("repair_graph", "python3 scripts/kg/hint.py " + shlex.quote(request.get("path") or evidence.symbols[0]["file"]))
        if len(evidence.symbols) > 1:
            for symbol in evidence.symbols[:3]:
                add("select_symbol", _command(request, symbol=symbol["id"]))
        if evidence.raw_path:
            add("raw_range", _command(request, symbol=None, path=evidence.raw_path))
        if kept.snippet_lines and kept.snippet_lines < self.total.snippet_lines:
            add("read_omitted_range", _command(request, symbol=None, path=snippet.source.path, lines={
                "start": snippet.start + kept.snippet_lines, "end": snippet.end}))
        if any(row["category"] != "snippet_lines" for row in omitted):
            larger = {n: min(request[n] * 4, LIMITS[n][1]) for n in LIMITS}
            if any(larger[n] > request[n] for n in LIMITS):
                add("raise_limit", _command(request, **larger))
        if evidence.routes and not self.wants_source:
            add("select_source", _command(request, path=evidence.routes[0]["file"]))
        return [row for row in rows if len(row["command"]) <= 400][:self.follow_up_limit]

    def render(self, kept: _Kept) -> dict:
        evidence, refs, scope = self.evidence, self.evidence.references, self.evidence.scope
        omitted, diagnostics = self._omitted(kept), self._diagnostics(kept)
        snippets = []
        if kept.snippet_lines:
            whole = evidence.snippet
            part = whole.source.slice(whole.start, whole.start + kept.snippet_lines - 1)
            snippets.append({
                "path": part.path, "range": {"start": part.start, "end": part.end}, "sha256": part.sha256,
                "file_sha256": part.file_sha256, "content_verified": True, "range_origin": whole.origin,
                "range_trust": whole.trust, "symbol_ids": list(whole.symbol_ids), "text": part.text,
                "omitted_range": {"start": part.end + 1, "end": whole.end} if part.end < whole.end else None})
        blocked = self.blocked or self.required is not None
        good = refs.verdict in ("complete", "none_recorded") and scope.resolution == "resolved"
        served = bool(snippets) or not self.wants_source
        return {
            "contract_version": CONTRACT_VERSION,
            "status": "blocked" if blocked else "ok" if good and served and not omitted and not diagnostics else "partial",
            "snapshot": {"reference_input_id": evidence.input_id, "extraction_id": evidence.extraction_id,
                         "policy_version": POLICY_VERSION},
            "scope": {"requested": scope.requested, "effective": scope.effective, "basis": scope.basis,
                      "resolution": scope.resolution, "alternatives": list(scope.alternatives[:kept.scope_alternatives])},
            "references": {"verdict": "blocked" if blocked else refs.verdict, "freshness": refs.freshness,
                           "mandatory_total": refs.mandatory_total, "required_limits": self.required,
                           "items": list(refs.mandatory[:kept.mandatory_references])},
            "related_decisions": list(refs.related[:kept.related_decisions]),
            "symbols": evidence.symbols[:kept.symbols],
            "snippets": snippets,
            "routes": evidence.routes[:kept.routes],
            "completeness": {
                "extraction": evidence.extraction,
                "relationships": "not_returned" if not kept.symbols else
                                 "legacy_unverified" if evidence.extraction == "current" else "stale",
                "output": "truncated" if omitted else "complete", "traversal": "not_performed"},
            "omitted": omitted,
            "follow_ups": self._follow_ups(kept, omitted),
            "diagnostics": diagnostics,
            "receipt": {"id": NO_SNAPSHOT, "recorded": False},  # Same width as the final ID; false is the wider value.
        }

    def fits(self, kept: _Kept) -> bool:
        return (self.items(kept) <= self.request["max_items"]
                and len(routing._encode(self.render(kept))) <= self.request["max_output_bytes"])

    def compose(self) -> dict:
        base = _Kept(mandatory_references=self.total.mandatory_references)
        while not self.fits(base) and self.follow_up_limit:
            self.follow_up_limit -= 1  # Suggestions give way to evidence.
        if not self.fits(base):
            self.follow_up_limit = 8
            if not self.total.mandatory_references:
                raise Refused("budget_too_small", "max_output_bytes cannot hold the smallest valid response")
            return self._mandatory_do_not_fit(base)
        kept = base
        for name in ("scope_alternatives", "symbols", "snippet_lines", "related_decisions", "routes"):
            total = getattr(self.total, name)
            if not total:
                continue
            category = "snippets" if name == "snippet_lines" else name
            one = self.items(replace(kept, **{name: 1}))
            if one > self.request["max_items"]:
                self.reasons[category] = "item_limit"
                continue
            count = _largest(total, lambda n: self.fits(replace(kept, **{name: n})))
            if name != "snippet_lines" and count < total \
                    and self.items(replace(kept, **{name: count + 1})) > self.request["max_items"]:
                self.reasons[category] = "item_limit"  # Both reasons are the same width.
            kept = replace(kept, **{name: count})
        return self.render(kept)

    def _mandatory_do_not_fit(self, base: _Kept) -> dict:
        """Blocked: no reference is shown, because a partial list could be taken for the whole one."""
        original, needed = self.request, routing.MIN_BYTES
        for _ in range(8):  # The limits appear in the packet they describe, so settle on a fixed point.
            self.request = {**original, "max_output_bytes": max(needed, original["max_output_bytes"]),
                            "max_items": max(self.items(base), original["max_items"])}
            self.follow_up_limit = 0
            size = len(routing._encode(self.render(base)))
            if size <= needed:
                break
            needed = size
        self.request, self.follow_up_limit = original, 8
        self.reasons["mandatory_references"] = ("item_limit" if self.items(base) > original["max_items"] else "byte_limit")
        self.required = {"max_output_bytes": needed, "max_items": self.items(base)}
        while not self.fits(_Kept()) and self.follow_up_limit:
            self.follow_up_limit -= 1
        if not self.fits(_Kept()):
            raise Refused("budget_too_small", "max_output_bytes cannot hold the smallest valid response")
        return self.render(_Kept())


def _receipt_body(request: dict, packet: dict) -> dict:
    """What was asked, returned and withheld. No source text and no document bodies."""
    refs = [*packet["references"]["items"], *packet["related_decisions"]]
    return {
        "request": request, "status": packet["status"], "snapshot": packet["snapshot"], "scope": packet["scope"],
        "references": {k: packet["references"][k] for k in ("verdict", "freshness", "mandatory_total", "required_limits")},
        "documents": [{k: ref[k] for k in ("id", "path", "sha256", "tier")} for ref in refs],
        "symbols": [symbol["id"] for symbol in packet["symbols"]],
        "snippets": [{k: v for k, v in snippet.items() if k != "text"} for snippet in packet["snippets"]],
        "routes": [route["file"] for route in packet["routes"]],
        "completeness": packet["completeness"], "omitted": packet["omitted"],
        "diagnostics": [row["code"] for row in packet["diagnostics"]]}


def explore(request: Any, *, root: Path, run_id: str | None = None,
            refresh_seconds: float = index_cache.DEFAULT_SECONDS) -> dict:
    """Serve one request. Always returns a contract response or error; the caller checks opt-in."""
    root = root.resolve()
    try:
        request = validate_request(request)
        for attempt in range(2):
            try:
                evidence = _gather(request, root, refresh_seconds)
                packet = _Composer(request, evidence).compose()
                if _still_true(evidence, root):
                    break
            except _Drift:
                evidence = None
            if attempt:  # Changed twice: serve nothing that could mix two versions.
                evidence = _blocked(request, SourceProblem("source_drift", "the product kept changing during the request"),
                                    evidence.snapshot if evidence else None)
                packet = _Composer(request, evidence).compose()
        body = _receipt_body(request, packet)
        packet["receipt"]["id"] = digest(body)
        packet["receipt"]["recorded"] = _record(root, run_id, {
            "outcome": packet["status"], "target": packet["scope"]["effective"] or packet["scope"]["requested"],
            "receipt_id": packet["receipt"]["id"], "receipt": body,
            "bytes_returned": len(routing._encode(packet)), "tokens_estimated": kg.estimate_tokens(packet),
            "estimate_method": "chars-div4"})
        return packet
    except Refused as refusal:
        _record(root, run_id, {"outcome": "refused", "diagnostic_code": refusal.code})
        return _error(refusal.code, refusal.message)
    except (Exception, SystemExit) as exc:  # noqa: BLE001 - never leak a traceback, which could quote source.
        _record(root, run_id, {"outcome": "failed", "diagnostic_code": "internal_error", "exception": type(exc).__name__})
        return _error("internal_error", f"exploration failed ({type(exc).__name__})")


def serve(request: Any, *, root: Path, run_id: str | None = None) -> dict:
    """The entry point both transports share."""
    if not enabled(root):
        return _error("disabled", "kg_explore is off for this checkout; enable it with explore.py --enable")
    return explore(request, root=root, run_id=run_id)


# --------------------------------------------------------------------------- CLI

def exit_code(response: dict) -> int:
    if response["status"] == "error":
        return 1 if response["error"]["code"] in ("internal_error", "budget_too_small") else 2
    return 3 if response["status"] == "blocked" else 0


class _Parser(argparse.ArgumentParser):
    """Reports a bad command line through the contract, without repeating what was typed."""

    def error(self, message: str) -> None:
        raise Refused("invalid_request", "the command line is not valid; see explore.py --help")


def _parse(argv: list[str] | None) -> argparse.Namespace:
    parser = _Parser(allow_abbrev=False, description="Return governing decisions and exact verified source in one bounded packet.")
    parser.add_argument("--scope", help="Feature or story, such as F0011 or F0011-S0004")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--symbol", help="Full symbol ID, exact name or Container.name")
    source.add_argument("--path", help="Repo-relative file, optionally PATH:START-END")
    parser.add_argument("--max-output-bytes", type=int, default=routing.DEFAULT_BYTES)
    parser.add_argument("--max-items", type=int, default=routing.DEFAULT_ITEMS)
    parser.add_argument("--run-id")
    parser.add_argument("--product-root", type=Path, help="Explicitly select another product")
    switch = parser.add_mutually_exclusive_group()
    for name, text in {"enable": "Opt this checkout in", "disable": "Opt this checkout out", "status": "Show the setting"}.items():
        switch.add_argument(f"--{name}", action="store_true", help=text)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    try:
        args = _parse(argv)
        root = (args.product_root or kg.REPO_ROOT).resolve()
        if not (root / "planning-mds").is_dir():
            raise Refused("product_mismatch", "the selected product root has no planning-mds")
        if args.enable or args.disable:
            set_enabled(root, args.enable, run_id=args.run_id)
        if args.enable or args.disable or args.status:
            print(json.dumps({"contract_version": CONTRACT_VERSION, "enabled": enabled(root)}))
            return 0
        request = {"contract_version": CONTRACT_VERSION, "max_output_bytes": args.max_output_bytes, "max_items": args.max_items}
        request.update({k: v for k, v in {"scope": args.scope, "symbol": args.symbol, "path": args.path}.items() if v is not None})
        ranged = re.fullmatch(r"(.+):(\d+)-(\d+)", request.get("path", ""), re.DOTALL)
        if ranged:
            request.update(path=ranged[1], lines={"start": int(ranged[2]), "end": int(ranged[3])})
        response = serve(request, root=root, run_id=args.run_id)
    except Refused as refusal:
        response = _error(refusal.code, refusal.message)
    except (SourceProblem, OSError):
        response = _error("internal_error", "the local setting could not be saved")
    sys.stdout.buffer.write(routing._encode(response) + b"\n")
    return exit_code(response)


if __name__ == "__main__":
    raise SystemExit(main())
