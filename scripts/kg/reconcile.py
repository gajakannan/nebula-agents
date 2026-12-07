#!/usr/bin/env python3
"""Verify touched implementation paths against actual bindings, not report prose."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess

import kg_common as kg
from routing import fingerprint

SOURCE_ROOTS = ("engine", "experience", "neuron", "scripts", "agents")
SOURCE_SUFFIXES = {".py", ".cs", ".ts", ".tsx", ".js", ".sh"}


def _git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=kg.REPO_ROOT, text=True)


def _revision(ref: str) -> str:
    return _git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").strip()


def changed_paths(base: str, head: str) -> list[dict]:
    base = _revision(base)
    refs = [base] if head == "WORKTREE" else [base, _revision(head)]
    fields = _git("diff", "--no-ext-diff", "--name-status", "-z", "--find-renames", *refs, "--").split("\0")
    changed = []
    while fields and fields[0]:
        status = fields.pop(0)
        old = fields.pop(0)
        if status.startswith(("R", "C")):
            changed.append({"path": fields.pop(0), "previous_path": old, "change": status[0]})
        else:
            changed.append({"path": old, "change": status[0]})
    if head == "WORKTREE":
        changed.extend({"path": p, "change": "A"} for p in _git("ls-files", "--others", "--exclude-standard", "-z").split("\0") if p)
    return sorted({x["path"]: x for x in changed}.values(), key=lambda r: r["path"])


def _snapshot_documents(files: dict) -> dict[str, dict]:
    """Load the projections a verified pre-build receipt names; accepts raw YAML copies
    and the `{"content": ...}` JSON wrappers written by --capture-prebuild."""
    import yaml
    docs = {}
    for rel in files:
        path = kg.REPO_ROOT / rel
        name = Path(rel).name
        if name.endswith(".json"):
            name, text = name[:-5], json.loads(path.read_text())["content"]
        else:
            text = path.read_text()
        docs[name] = yaml.safe_load(text) or {}
    return docs


def planning_recall(docs: dict[str, dict], feature_id: str, records: list[dict]) -> dict:
    """Share of existing source files the build modified that the plan-time slice
    (the feature's and its stories' references, resolved through pre-build bindings)
    already pointed to. New files are excluded: no slice can name them in advance."""
    import fnmatch
    fid = kg.normalize_target_id(feature_id)
    mappings = docs.get("feature-mappings.yaml", {})
    feature = next((f for f in mappings.get("features", []) if f.get("id") == fid), None)
    if feature is None:
        return {"planning_recall": None, "reason": f"{fid} is absent from the pre-build graph"}
    owners = [feature, *(s for s in mappings.get("stories", []) if s.get("feature") == fid)]
    slice_ids = {fid, *(o.get("id") for o in owners)}
    for owner in owners:
        for field in kg.REF_FIELDS:
            slice_ids.update(kg.edge_ref_ids(owner.get(field, []) or []))
    patterns = sorted({entry["pattern"] for item in docs.get("code-index.yaml", {}).get("node_bindings", [])
                       if item.get("id") in slice_ids for entry in kg._collect_patterns(item.get("paths", {}))})
    existing = sorted({r.get("previous_path") or r["path"] for r in records if r.get("change") in {"M", "R", "D", "T"}})
    covered = [rel for rel in existing if any(fnmatch.fnmatch(rel, pattern) for pattern in patterns)]
    return {"planning_recall": round(len(covered) / len(existing), 4) if existing else None,
            "existing_files_modified": len(existing), "covered_by_slice": len(covered),
            "missed": [rel for rel in existing if rel not in covered],
            "reason": None if existing else "no existing source file was modified"}


def build_inventory(base: str, head: str, bundle: dict, *, plan_snapshot: str | None,
                    dispositions: dict | None = None, source_roots=SOURCE_ROOTS,
                    feature_id: str | None = None) -> dict:
    if head != "WORKTREE":
        raise ValueError("reconciliation verifies current source; --head must be WORKTREE")
    records, errors = [], []
    dispositions = dispositions or {}
    for change in changed_paths(base, head):
        rel = change["path"]
        path = Path(rel)
        if path.parts[0] not in source_roots or path.suffix not in SOURCE_SUFFIXES:
            continue
        if not (kg.REPO_ROOT / rel).resolve().is_relative_to(kg.REPO_ROOT.resolve()):
            errors.append(f"changed source escapes product root: {rel}")
            continue
        matches = kg.match_bindings_for_path(rel, bundle)
        record = {**change, "nodes": sorted(x["id"] for x in matches),
                  "patterns": sorted({p["pattern"] for x in matches for p in x["matched_patterns"]})}
        if change["change"] == "D":
            record["disposition"] = "deleted"
            if any(p["pattern"] == rel for x in matches for p in x["matched_patterns"]):
                errors.append(f"deleted path retains an exact live binding: {rel}")
        elif matches and (kg.REPO_ROOT / rel).is_file():
            record["disposition"] = "bound"
        else:
            exempt = dispositions.get(rel, {})
            if exempt.get("disposition") == "exempt" and all(isinstance(exempt.get(k), str) and exempt[k].strip()
                    for k in ["rationale", "owner", "approver", "evidence"]):
                evidence = (kg.REPO_ROOT / exempt["evidence"]).resolve()
                if evidence.is_relative_to(kg.REPO_ROOT.resolve()) and evidence.is_file():
                    record.update({k: exempt[k] for k in ["disposition", "rationale", "owner", "approver", "evidence"]})
                else:
                    record["disposition"] = "unresolved"
            else:
                record["disposition"] = "unresolved"
            if record["disposition"] == "unresolved":
                errors.append(f"changed source has no verified binding or approved exemption: {rel}")
        if change.get("previous_path"):
            record["previous_path_live"] = (kg.REPO_ROOT / change["previous_path"]).exists()
            if not record["previous_path_live"] and any(
                    p["pattern"] == change["previous_path"] for b in bundle.get("bindings", {}).values()
                    for p in b.get("declared_paths", [])):
                errors.append(f"renamed path has stale exact binding: {change['previous_path']}")
        records.append(record)
    # A user-supplied revision is not proof that it was used before implementation.
    snapshot = {"reference": plan_snapshot, "confidence": "unknown", "planning_recall": None}
    if plan_snapshot:
        p = (kg.REPO_ROOT / plan_snapshot).resolve()
        if p.is_relative_to(kg.REPO_ROOT.resolve()) and p.is_file():
            receipt = json.loads(p.read_text())
            if receipt.get("kind") == "pre-build-graph" and receipt.get("observed_before_implementation") is True:
                files = receipt.get("files", {})
                import hashlib
                valid = bool(files)
                for rel, expected in files.items():
                    source = (kg.REPO_ROOT / rel).resolve()
                    valid = valid and source.is_relative_to(kg.REPO_ROOT.resolve()) and source.is_file()
                    valid = valid and hashlib.sha256(source.read_bytes()).hexdigest() == expected
                if valid:
                    snapshot["confidence"] = "recorded-pre-build"
                    if feature_id:
                        recall = planning_recall(_snapshot_documents(files), feature_id, records)
                        snapshot["planning_recall"] = recall.pop("planning_recall")
                        snapshot["planning_recall_detail"] = recall
                    else:
                        snapshot["planning_recall_detail"] = {"reason": "pass --feature to score the plan-time slice"}
    return {"contract_version": 1, "base": base, "head": head, "feature_id": feature_id,
            "graph_fingerprint": fingerprint(bundle),
            "source_roots": list(source_roots), "source_suffixes": sorted(SOURCE_SUFFIXES),
            "plan_snapshot": snapshot, "paths": records, "errors": errors, "complete": not errors}


def verify_inventory(inventory: dict, bundle: dict, *, expected_base: str | None = None) -> list[str]:
    """Reject a narrative bound claim that no longer matches the graph."""
    if inventory.get("contract_version") != 1 or inventory.get("source_roots") != list(SOURCE_ROOTS) or inventory.get("source_suffixes") != sorted(SOURCE_SUFFIXES):
        return ["invalid reconciliation contract or source scope"]
    if inventory.get("head") != "WORKTREE":
        return ["reconciliation must cover current WORKTREE source"]
    if expected_base is not None and _revision(inventory["base"]) != _revision(expected_base):
        return ["reconciliation base does not match the run SCM base"]
    dispositions = {r["path"]: r for r in inventory.get("paths", []) if r.get("disposition") == "exempt"}
    actual = build_inventory(inventory["base"], inventory["head"], bundle,
        plan_snapshot=inventory.get("plan_snapshot", {}).get("reference"), dispositions=dispositions,
        feature_id=inventory.get("feature_id"))
    if actual["paths"] != inventory.get("paths") or actual["errors"] != inventory.get("errors"):
        return ["reconciliation differs from actual changed source paths/bindings"]
    errors = list(inventory.get("errors", []))
    for record in inventory.get("paths", []):
        if record.get("disposition") == "bound":
            matches = kg.match_bindings_for_path(record["path"], bundle)
            if sorted(x["id"] for x in matches) != record.get("nodes") or not matches:
                errors.append(f"unverifiable bound assertion: {record['path']}")
        elif record.get("disposition") == "unresolved":
            errors.append(f"unresolved source: {record['path']}")
    if inventory.get("graph_fingerprint") != fingerprint(bundle):
        errors.append("reconciliation graph fingerprint is stale")
    return errors


def verify_feature_discoverability(feature_id: str, bundle: dict, waiver: dict | None = None) -> list[str]:
    fid = kg.normalize_target_id(feature_id)
    feature = next((f for f in bundle.get("mappings", {}).get("features", []) if f.get("id") == fid), None)
    if feature and any(kg.expand_declared_pattern(p["pattern"])
        for node in kg.edge_ref_ids(feature.get("affects", []))
        for p in bundle.get("bindings", {}).get(node, {}).get("declared_paths", [])):
        return []
    waiver = waiver or {}
    required = ["rationale", "owner", "follow_up", "approver", "evidence"]
    if all(isinstance(waiver.get(k), str) and waiver[k].strip() for k in required):
        evidence = (kg.REPO_ROOT / waiver["evidence"]).resolve()
        if evidence.is_relative_to(kg.REPO_ROOT.resolve()) and evidence.is_file():
            return []
    return [f"{fid}: as-built mapping is not discoverable; coverage exclusion needs an approved migration waiver with owner/follow-up"]


def capture_prebuild(output: Path) -> dict:
    """Capture the observed projection, rather than guessing an earlier Git parent."""
    import hashlib
    from datetime import datetime, timezone
    from routing import export
    files = {}
    for name in ["canonical-nodes.yaml", "feature-mappings.yaml", "code-index.yaml"]:
        source = kg.KG_DIR / name
        artifact = export(output.parent / "pre-build" / (name + ".json"),
                          {"content": source.read_text()})
        files[artifact["artifact"]] = artifact["sha256"]
    return {"kind": "pre-build-graph", "observed_before_implementation": True, "base_commit": _revision("HEAD"),
            "captured_on": datetime.now(timezone.utc).isoformat(), "files": files,
            "graph_fingerprint": fingerprint(kg.load_bundle())}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base")
    parser.add_argument("--head")
    parser.add_argument("--capture-prebuild", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--plan-snapshot")
    parser.add_argument("--dispositions", type=Path)
    parser.add_argument("--feature", help="Feature ID (F####) whose plan-time slice is scored against the build")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        from routing import export
        if args.capture_prebuild:
            print(json.dumps(export(args.capture_prebuild, capture_prebuild(args.capture_prebuild))))
            return 0
        if not args.base or not args.head:
            parser.error("--base and --head are required for reconciliation")
        dispositions = json.loads(args.dispositions.read_text()) if args.dispositions else None
        result = build_inventory(args.base, args.head, kg.load_bundle(), plan_snapshot=args.plan_snapshot,
                                 dispositions=dispositions, feature_id=args.feature)
        print(json.dumps(export(args.output, result) if args.output else result, indent=2))
        return 0 if result["complete"] else 1
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print(json.dumps({"complete": False, "error": str(exc)[:500]}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
