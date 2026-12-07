"""Same-stage deterministic compile reuse. Never caches validation or authority."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import os
import subprocess

# Only successful execution observed by this runner process authorizes reuse.
# The mutable on-disk JSONL is an audit trail, never a PASS authority.
_TRUSTED: dict[tuple[str, str], list[dict]] = {}

ELIGIBLE = {"kg-compile", "kg-compile-closeout", "kg-compile-post-approval"}
_UNWALKED = {".git", "node_modules", ".venv", "venv", "__pycache__", ".pytest_cache", ".mypy_cache",
             ".ruff_cache", ".kg-state"}
# Symbols/coverage/decisions remain ineligible until their full volatile dependencies
# have an independently tested fingerprint. Final validation is never eligible.


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compile_fingerprint(root: Path, argv: list[str]) -> tuple[str, dict[str, str]] | None:
    """Conservative superset: source, tools, all tracker inputs, Git state and membership."""
    try:
        files = []
        for rel in ["planning-mds/kg-source", "planning-mds/schemas/kg-source", "scripts/kg", "planning-mds/features"]:
            for p in (root / rel).rglob("*"):
                if any(x in p.parts for x in ["node_modules", "bin", "obj", "__pycache__", ".pytest_cache"]):
                    continue
                if p.is_symlink():
                    return None
                if p.is_file():
                    files.append(p)
        inputs = {str(p.relative_to(root)): _digest(p) for p in sorted(files)}
        inputs[".gitattributes"] = _digest(root / ".gitattributes")
        # Compiler reference validation and overlap analysis depend on existence
        # outside the shard tree. This is path membership, not a source-content scan.
        # Dependency/tool caches never hold bound paths; walking them made reuse
        # impossible (their symlinks) and slow. A symlink elsewhere is recorded by
        # its target, so retargeting it still invalidates the fingerprint.
        membership = []
        for parent, dirs, names in os.walk(root):
            dirs[:] = sorted(d for d in dirs if d not in _UNWALKED)
            for name in [*dirs, *sorted(names)]:
                p = Path(parent) / name
                rel = str(p.relative_to(root))
                membership.append(f"{rel} -> {os.readlink(p)}" if p.is_symlink() else rel)
        git = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
        outputs = {}
        for name in ["canonical-nodes.yaml", "feature-mappings.yaml", "code-index.yaml", "solution-ontology.yaml"]:
            p = root / "planning-mds/knowledge-graph" / name
            outputs[str(p.relative_to(root))] = _digest(p)
        for name in ["REGISTRY.md", "ROADMAP.md"]:
            p = root / "planning-mds/features" / name
            outputs[str(p.relative_to(root))] = _digest(p)
        fingerprint = hashlib.sha256(json.dumps({"inputs": inputs, "membership": sorted(membership), "argv": argv, "git": git,
                           "python": __import__('sys').version}, sort_keys=True).encode()).hexdigest()
        return fingerprint, outputs
    except (OSError, subprocess.CalledProcessError):
        return None


def eligible_receipt(run_id: str, stage: str, operation: str, fingerprint: str,
                     outputs: dict[str, str], *, receipts: list[dict] = ()) -> dict | None:
    if operation not in ELIGIBLE or not fingerprint or not outputs:
        return None
    for receipt in reversed(receipts):
        if not isinstance(receipt, dict):
            continue
        if (receipt.get("run_id") == run_id and receipt.get("stage") == stage
                and receipt.get("operation") == operation and receipt.get("ok") is True
                and receipt.get("fingerprint") == fingerprint and receipt.get("outputs") == outputs):
            return receipt
    return None


def run_compile(operation: dict, *, root: Path, run_folder: Path, stage: str,
                run_id: str, argv: list[str], execute):
    """An inert opt-in wrapper; receipts cannot bypass a checkpoint or a final check."""
    op_id = operation.get("run", {}).get("id")
    if (op_id not in ELIGIBLE or len(argv) != 2
            or Path(argv[1]).resolve() != (root / "scripts/kg/compile.py").resolve()):
        return execute()
    receipt_path = run_folder / "artifacts/kg-generation-receipts.jsonl"
    log_path = run_folder / "commands.log"
    if log_path.is_symlink() or not log_path.resolve().is_relative_to(root.resolve()):
        raise ValueError("generation command log must be a regular path inside product root")
    if not receipt_path.resolve().is_relative_to(root.resolve()) or any(
            p.is_symlink() for p in [receipt_path, *receipt_path.parents] if p != root):
        return execute()
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    receipt_path.touch(exist_ok=True)
    (run_folder / "commands.log").touch(exist_ok=True)
    # Include newly-created audit paths in the first fingerprint as well.
    measured = compile_fingerprint(root, argv)
    identity = (str(root.resolve()), str(run_folder.resolve()))
    receipts = _TRUSTED.setdefault(identity, [])
    if measured:
        found = eligible_receipt(run_id, stage, op_id, *measured, receipts=receipts)
        if found:
            from datetime import datetime, timezone
            with (run_folder / "commands.log").open("a") as log:
                log.write(json.dumps({"schema_version": 1, "timestamp": datetime.now(timezone.utc).isoformat(),
                    "cwd": "product", "command": "kg-generation-reuse --operation " + op_id,
                    "exit_code": 0, "artifacts": [str(receipt_path.relative_to(root))], "redactions": []}) + "\n")
            return {"ok": True, "exit_code": 0, "timed_out": False,
                    "reused": True, "receipt": str(receipt_path.relative_to(run_folder)),
                    "fingerprint": measured[0]}
    result = execute()
    after = compile_fingerprint(root, argv)
    if result.get("ok") and after:
        receipt = {"run_id": run_id, "stage": stage, "operation": op_id,
                   "ok": True, "fingerprint": after[0], "outputs": after[1]}
        receipts.append(receipt)
        with receipt_path.open("a") as out:
            out.write(json.dumps(receipt, sort_keys=True) + "\n")
    return result
