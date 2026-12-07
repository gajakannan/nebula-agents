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


def build_routes(target: str, bundle: dict, *, max_items: int | None = DEFAULT_ITEMS) -> dict:
    if max_items is not None and (not isinstance(max_items, int) or isinstance(max_items, bool) or not 1 <= max_items <= 10_000):
        raise ValueError("max_items must be between 1 and 10000")
    normalized = kg.normalize_target_id(target)
    node = bundle.get("all_nodes", {}).get(normalized)
    refs = {normalized}
    if node:
        for field in kg.REF_FIELDS:
            refs.update(kg.edge_ref_ids(node.get(field, [])))
    else:
        # File-centric routing is deliberately explicit and uses the same binding matcher.
        refs.update(x["id"] for x in kg.match_bindings_for_path(target, bundle))
    summary = bundle.get("symbols", {}).get("summary", {})
    status = "complete" if summary.get("extraction_status") == "complete" else "unavailable"
    if status == "complete" and verify_generation(kg.KG_DIR / "extraction-manifest.json", kg.REPO_ROOT):
        status = "stale"
    routes: dict[str, dict] = {}
    source_refs = set()
    gaps = 0
    for nid in sorted(refs):
        n = bundle.get("all_nodes", {}).get(nid, {})
        for rel in [n.get("path"), *n.get("source_docs", [])]:
            if isinstance(rel, str):
                source_refs.add(rel)
        for entry in bundle.get("bindings", {}).get(nid, {}).get("declared_paths", []):
            expanded = kg.expand_declared_pattern(entry["pattern"])
            if not expanded:
                gaps += 1
            for rel in expanded:
                if not _safe_file(rel):
                    gaps += 1
                    continue
                item = routes.setdefault(rel, {"file": rel, "node_ids": [], "symbols": []})
                if nid not in item["node_ids"]:
                    item["node_ids"].append(nid)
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
    if gaps or (node is not None and not routes):
        status = "partial" if status == "complete" else status
    payload = {"contract_version": 1, "target": target,
               "status": "complete" if status == "complete" else "partial",
               "complete": status == "complete", "index_completeness": status,
               "graph_fingerprint": fingerprint(bundle), "routes": [routes[k] for k in sorted(routes)],
               "source_refs": sorted(source_refs), "omitted": {"routes": 0, "symbols": 0, "source_refs": 0},
               "binding_gaps": gaps, "continuation": None}
    if status != "complete":
        payload["continuation"] = "python3 scripts/kg/symbols.py --force"
    if node is None and not routes:
        payload.update(status="unmapped", complete=False)
    return limit_items(payload, max_items) if max_items is not None else payload


def _omit_one(payload: dict) -> bool:
    # Preserve useful file routes before optional neighborhood detail.
    for route in reversed(payload.get("routes", [])):
        if route.get("symbols"):
            route["symbols"].pop()
            payload["omitted"]["symbols"] += 1
            return True
    if payload.get("source_refs"):
        payload["source_refs"].pop()
        payload["omitted"]["source_refs"] += 1
        return True
    if payload.get("routes"):
        payload["routes"].pop()
        payload["omitted"]["routes"] += 1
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
    bounded = copy.deepcopy(payload)
    while len(_encode(bounded)) > max_output_bytes:
        if not _omit_one(bounded):
            raise ValueError("budget cannot fit the minimum valid response envelope")
        _partial(bounded)
    return _encode(bounded)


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
            result = export(args.output, payload)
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
