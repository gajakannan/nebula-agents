"""Bounded retrieval views shared by CLI and MCP; never return source bodies."""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
from typing import Any

import kg_common as kg
from extraction_contract import atomic_write, verify_generation

DEFAULT_BYTES = 16_384
DEFAULT_ITEMS = 100
MIN_BYTES = 1_024
MAX_BYTES = 1_048_576


def add_arguments(parser) -> None:
    parser.add_argument("--view", choices=["legacy", "routing"], default="legacy")
    parser.add_argument("--max-output-bytes", type=int, default=DEFAULT_BYTES)
    parser.add_argument("--max-items", type=int, default=DEFAULT_ITEMS)
    parser.add_argument("--output", type=Path, help="Explicit export under .kg-state/exports or a run's artifacts/")


def _encode(payload: Any) -> bytes:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def fingerprint(bundle: dict) -> str:
    return hashlib.sha256(_encode({k: bundle.get(k, {}) for k in
                                  ["canonical", "mappings", "code_index", "symbols"]})).hexdigest()


def _safe_file(rel: str) -> Path | None:
    p = (kg.REPO_ROOT / rel).resolve()
    return p if p.is_relative_to(kg.REPO_ROOT.resolve()) and p.is_file() else None


# Relevance of a referenced node to the target: the target itself, then what it
# changes, then what governs it, then what it merely depends on. Lower is closer.
_FIELD_RANK = {"affects": 1, "uses_schema": 1, "uses_api_contract": 1, "restricted_to_role": 1,
               "governed_by": 2, "depends_on": 3}
CODE_SUFFIXES = {".py", ".cs", ".ts", ".tsx", ".js", ".jsx"}


def is_test_path(rel: str) -> bool:
    path = Path(rel)
    name = path.name.lower()
    if any(part.lower() in {"test", "tests", "__tests__", "spec", "specs"} or part.endswith(".Tests")
           for part in path.parts[:-1]):
        return True
    return (name.startswith("test_") or name.endswith(("_test.py", ".test.ts", ".test.tsx", ".spec.ts",
            ".spec.tsx", ".test.js", ".spec.js", "tests.cs", "test.cs")) or name == "conftest.py")


def _route_key(route: dict, rank: int, exact: bool, node_size: int, sharing: int = 0) -> tuple:
    """Closest node first, production before tests, code before docs, then files owned
    by a node few features share (the target's own capability before cross-cutting
    ones such as authorization), then files named explicitly or owned by a narrower
    node before broad glob members."""
    rel = route["file"]
    return (rank, is_test_path(rel), Path(rel).suffix not in CODE_SUFFIXES, sharing, not exact, node_size, rel)


def _feature_sharing(bundle: dict) -> dict[str, int]:
    """How many features reference each node through any relationship field."""
    counts: dict[str, int] = {}
    for nid, node in bundle.get("all_nodes", {}).items():
        if not nid.startswith("feature:"):
            continue
        refs = {ref for field in kg.REF_FIELDS for ref in kg.edge_ref_ids(node.get(field, []))}
        for ref in refs:
            counts[ref] = counts.get(ref, 0) + 1
    return counts


def _by_priority(symbols: list[dict]) -> list[dict]:
    """Outermost declarations first, so trimming keeps a class over its methods."""
    ordered = sorted(symbols, key=lambda s: (s["line"], -s["end_line"], s["id"]))
    open_ends: list[int] = []
    depth = {}
    for symbol in ordered:
        while open_ends and open_ends[-1] < symbol["line"]:
            open_ends.pop()
        depth[symbol["id"]] = len(open_ends)
        open_ends.append(symbol["end_line"])
    return sorted(ordered, key=lambda s: (depth[s["id"]], s["line"], s["id"]))


def finalize(payload: dict) -> dict:
    """Present each route's surviving ranges in source order."""
    for route in payload.get("routes", []):
        route["symbols"] = sorted(route.get("symbols", []), key=lambda s: (s["line"], s["end_line"], s["id"]))
    return payload


def build_routes(target: str, bundle: dict, *, max_items: int | None = DEFAULT_ITEMS) -> dict:
    """Routes are ordered by relevance (closest node, production before tests, code
    before docs); symbols stay in trimming-priority order until `finalize`."""
    if max_items is not None and (not isinstance(max_items, int) or isinstance(max_items, bool) or not 1 <= max_items <= 10_000):
        raise ValueError("max_items must be between 1 and 10000")
    normalized = kg.normalize_target_id(target)
    node = bundle.get("all_nodes", {}).get(normalized)
    node_rank = {normalized: 0}
    if node:
        for field in kg.REF_FIELDS:
            for ref in kg.edge_ref_ids(node.get(field, [])):
                node_rank[ref] = min(node_rank.get(ref, 9), _FIELD_RANK.get(field, 2))
    else:
        # File-centric routing is deliberately explicit and uses the same binding matcher.
        for match in kg.match_bindings_for_path(target, bundle):
            node_rank[match["id"]] = 0
    refs = set(node_rank)
    summary = bundle.get("symbols", {}).get("summary", {})
    status = "complete" if summary.get("extraction_status") == "complete" else "unavailable"
    if status == "complete" and verify_generation(kg.KG_DIR / "extraction-manifest.json", kg.REPO_ROOT):
        status = "stale"
    routes: dict[str, dict] = {}
    route_rank: dict[str, int] = {}
    source_refs = set()
    gaps = 0
    exact_paths: set[str] = set()
    route_size: dict[str, int] = {}
    for nid in sorted(refs):
        n = bundle.get("all_nodes", {}).get(nid, {})
        for rel in [n.get("path"), *n.get("source_docs", [])]:
            if isinstance(rel, str):
                source_refs.add(rel)
        declared = bundle.get("bindings", {}).get(nid, {}).get("declared_paths", [])
        node_files = {rel for entry in declared for rel in kg.expand_declared_pattern(entry["pattern"])}
        for entry in declared:
            expanded = kg.expand_declared_pattern(entry["pattern"])
            if not kg.has_wildcards(entry["pattern"]):
                exact_paths.update(expanded)
            if not expanded:
                gaps += 1
            for rel in expanded:
                if not _safe_file(rel):
                    # A directory matched by `**` is not a missing binding; only an
                    # escaping or absent path is a gap.
                    candidate = (kg.REPO_ROOT / rel).resolve()
                    if not (candidate.is_dir() and candidate.is_relative_to(kg.REPO_ROOT.resolve())):
                        gaps += 1
                    continue
                item = routes.setdefault(rel, {"file": rel, "node_ids": [], "symbols": []})
                if nid not in item["node_ids"]:
                    item["node_ids"].append(nid)
                route_rank[rel] = min(route_rank.get(rel, 9), node_rank.get(nid, 9))
                route_size[rel] = min(route_size.get(rel, len(node_files)), len(node_files))
    sharing = _feature_sharing(bundle)
    # Specificity of a file is that of its most specific node at the file's own rank.
    route_sharing = {rel: min(sharing.get(n, 0) for n in item["node_ids"]
                              if node_rank.get(n, 9) == route_rank[rel])
                     for rel, item in routes.items()}
    file_hashes = summary.get("file_hashes", {})
    for rel, item in routes.items():
        path = _safe_file(rel)
        actual = hashlib.sha256(path.read_bytes()).hexdigest() if path else None
        item["file_sha256"] = actual
        current = file_hashes.get(rel) == actual and actual is not None
        symbols = bundle.get("symbols_by_file", {}).get(rel, [])
        if status == "complete" and Path(rel).suffix in {".py", ".cs", ".ts", ".tsx"} and not current:
            status = "stale"
        if current:
            for symbol in sorted(symbols, key=lambda s: s["id"]):
                start, end = symbol.get("line", 0), symbol.get("end_line", 0)
                if isinstance(start, int) and isinstance(end, int) and 1 <= start <= end:
                    item["symbols"].append({"id": symbol["id"], "line": start, "end_line": end})
                else:
                    status = "partial"
            item["symbols"] = _by_priority(item["symbols"])
    if gaps or (node is not None and not routes):
        status = "partial" if status == "complete" else status
    payload = {"contract_version": 1, "target": target,
               "status": "complete" if status == "complete" else "partial",
               "complete": status == "complete", "index_completeness": status,
               "graph_fingerprint": fingerprint(bundle),
               "routes": sorted(routes.values(), key=lambda r: _route_key(
                   r, route_rank.get(r["file"], 9), r["file"] in exact_paths, route_size.get(r["file"], 0),
                   route_sharing.get(r["file"], 0))),
               "source_refs": sorted(source_refs), "omitted": {"routes": 0, "symbols": 0, "source_refs": 0},
               "binding_gaps": gaps, "continuation": None}
    if status != "complete":
        payload["continuation"] = "python3 scripts/kg/symbols.py --force"
    if node is None and not routes:
        payload.update(status="unmapped", complete=False)
    return limit_items(payload, max_items) if max_items is not None else payload


def _omit_symbol(payload: dict, *, cap: int, tests: bool | None = None) -> bool:
    """Drop one lowest-priority range from the least relevant route holding more than `cap`."""
    for route in reversed(payload.get("routes", [])):
        if tests is not None and is_test_path(route["file"]) != tests:
            continue
        if len(route.get("symbols", [])) > cap:
            route["symbols"].pop()
            payload["omitted"]["symbols"] += 1
            return True
    return False


def _omit_route(payload: dict, *, tests_only: bool, keep: int) -> bool:
    routes = payload.get("routes", [])
    for index in range(len(routes) - 1, -1, -1):
        if len(routes) <= keep:
            return False
        if tests_only and not is_test_path(routes[index]["file"]):
            continue
        dropped = routes.pop(index)
        payload["omitted"]["routes"] += 1
        payload["omitted"]["symbols"] += len(dropped.get("symbols", []))
        return True
    return False


def _omit_one(payload: dict) -> bool:
    """Shed detail in an order that keeps the most useful routing: test ranges,
    then deep ranges, then test files, then least relevant files; source refs and
    the closest file go last. Routes are already ordered by relevance."""
    return (_omit_symbol(payload, cap=0, tests=True)
            or _omit_symbol(payload, cap=10, tests=False)
            or _omit_route(payload, tests_only=True, keep=1)
            or _omit_symbol(payload, cap=3, tests=False)
            or _omit_route(payload, tests_only=False, keep=1)
            or _omit_symbol(payload, cap=1, tests=False)
            or _omit_symbol(payload, cap=0, tests=False)
            or _omit_source_ref(payload)
            or _omit_route(payload, tests_only=False, keep=0))


def _omit_source_ref(payload: dict) -> bool:
    if payload.get("source_refs"):
        payload["source_refs"].pop()
        payload["omitted"]["source_refs"] += 1
        return True
    return False


def _partial(payload: dict) -> None:
    payload.update(status="partial", complete=False)
    target = str(payload["target"])
    mode = "--file " if "/" in target or Path(target).suffix else ""
    payload["continuation"] = "python3 scripts/kg/lookup.py " + mode + __import__("shlex").quote(target) + " --view legacy --allow-missing --output .kg-state/exports/context.json"


def limit_items(payload: dict, maximum: int) -> dict:
    count = lambda: len(payload.get("routes", [])) + len(payload.get("source_refs", [])) + sum(
        len(r.get("symbols", [])) for r in payload.get("routes", []))
    while count() > maximum and _omit_one(payload):
        _partial(payload)
    return payload


def serialize_bounded(payload: dict, *, max_output_bytes: int = DEFAULT_BYTES) -> bytes:
    if not isinstance(max_output_bytes, int) or isinstance(max_output_bytes, bool) or not MIN_BYTES <= max_output_bytes <= MAX_BYTES:
        raise ValueError(f"max_output_bytes must be between {MIN_BYTES} and {MAX_BYTES}")
    # Reordering ranges never changes the encoded size, so measure before finalizing.
    bounded = copy.deepcopy(payload)
    while len(_encode(bounded)) > max_output_bytes:
        if not _omit_one(bounded):
            raise ValueError("budget cannot fit the minimum valid response envelope")
        _partial(bounded)
    return _encode(finalize(bounded))


def summarize(payload: dict, *, max_output_bytes: int = DEFAULT_BYTES, max_items: int = DEFAULT_ITEMS) -> dict:
    """Bound an impact/risk payload without silently deleting failures."""
    if not 1 <= max_items <= 10_000:
        raise ValueError("max_items must be between 1 and 10000")
    output = {"contract_version": 1, "complete": False, "status": "partial", "summary": {},
              "continuation": "Export the legacy result explicitly for complete diagnostics"}
    remaining = max_items
    for key, value in sorted(payload.items()):
        if isinstance(value, list):
            output["summary"][key] = {"count": len(value), "items": value[:remaining]}
            remaining -= min(remaining, len(value))
        elif isinstance(value, dict):
            output["summary"][key] = {"keys": len(value)}
        else:
            output["summary"][key] = value
    while len(_encode(output)) > max_output_bytes:
        lists = [v["items"] for v in output["summary"].values() if isinstance(v, dict) and v.get("items")]
        if lists:
            max(lists, key=lambda v: len(_encode(v))).pop()
        else:
            raise ValueError("budget cannot fit the summary; export explicitly")
    if not MIN_BYTES <= max_output_bytes <= MAX_BYTES:
        raise ValueError("invalid output budget")
    return output


def export(path: Path, payload: dict) -> dict:
    root = kg.REPO_ROOT.resolve()
    path = path if path.is_absolute() else root / path
    if not path.absolute().is_relative_to(root):
        raise ValueError("export escapes product root")
    for ancestor in [path, *path.parents]:
        if ancestor == root:
            break
        if ancestor.is_symlink():
            raise ValueError("export symlink traversal is forbidden")
    resolved = path.resolve()
    allowed = (root / ".kg-state/exports").resolve()
    runs = (root / "planning-mds/operations/evidence/runs").resolve()
    relative = resolved.relative_to(root) if resolved.is_relative_to(root) else None
    in_run = resolved.is_relative_to(runs) and "artifacts" in resolved.relative_to(runs).parts[1:2]
    if relative is None or not (resolved.is_relative_to(allowed) or in_run) or path.is_symlink():
        raise ValueError("export must stay under .kg-state/exports or a run's artifacts directory")
    data = _encode(payload) + b"\n"
    atomic_write(resolved, data)
    return {"artifact": relative.as_posix(), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def emit_cli(payload: dict, args, *, tool: str = 'routing') -> bool:
    """Return False for untouched legacy rendering; new output is explicitly opted in."""
    if args.view == 'legacy' and args.output is None:
        return False
    import sys
    try:
        if args.output:
            result = export(args.output, finalize(copy.deepcopy(payload)) if "routes" in payload else payload)
            encoded = _encode(result)
        elif 'routes' in payload:
            encoded = serialize_bounded(payload, max_output_bytes=args.max_output_bytes)
        else:
            encoded = _encode(summarize(payload, max_output_bytes=args.max_output_bytes, max_items=args.max_items))
    except (ValueError, OSError) as exc:
        raise SystemExit(f"{tool}: invalid routing/export request: {str(exc)[:300]}") from exc
    sys.stdout.write(encoded.decode() + '\n')
    kg.emit_telemetry(getattr(args, 'telemetry_file', None), getattr(args, 'run_id', None), tool,
                      {'query_kind': args.view, 'outcome': payload.get('status', 'partial'),
                       'target': payload.get('target'), 'bytes_returned': len(encoded),
                       'tokens_estimated': kg.estimate_tokens(json.loads(encoded)), 'estimate_method': 'chars-div4'})
    return True
