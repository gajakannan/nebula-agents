#!/usr/bin/env python3
"""Read-only cold-checkout diagnostics for the versioned KG tooling package."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import yaml

CONTRACT = 1
PACKAGE_VERSION = "2026-12-05"


def check(root: Path, *, mcp_available: bool | None = None) -> dict:
    root = root.resolve()
    errors = []
    languages = set()
    binding = root / "planning-mds/knowledge-graph/code-index.yaml"
    if not binding.is_file():
        errors.append("missing compiled code-index; author shards and run compile.py")
    else:
        import kg_common
        doc = yaml.safe_load(binding.read_text()) or {}
        if not isinstance(doc, dict) or not isinstance(doc.get("node_bindings", []), list):
            raise ValueError("invalid binding document")
        for item in doc.get("node_bindings", []):
            if not isinstance(item, dict) or not isinstance(item.get("paths", {}), dict):
                raise ValueError("invalid binding record")
            for entry in kg_common._collect_patterns(item.get("paths", {})):
                    pattern = entry["pattern"]
                    if Path(pattern).is_absolute() or ".." in Path(pattern).parts:
                        raise ValueError("binding pattern escapes root")
                    for path in kg_common.glob_paths(root, pattern):
                        if path.is_file():
                            if path.is_symlink() or not path.resolve().is_relative_to(root):
                                raise ValueError("binding traverses symlink or escapes root")
                            language = {".py": "python", ".ts": "typescript", ".tsx": "typescript", ".cs": "csharp"}.get(path.suffix)
                            if language:
                                languages.add(language)
    dependencies = {"python": bool(shutil.which("python3")), "typescript": bool(shutil.which("node")) and
        (root / "scripts/kg/ts-symbols/node_modules/ts-morph").is_dir(), "csharp": bool(shutil.which("dotnet"))}
    for lang in sorted(languages):
        if not dependencies[lang]:
            errors.append(f"required {lang} extractor unavailable; restore declared dependencies")
    from extraction_contract import verify_generation
    freshness = verify_generation(root / "planning-mds/knowledge-graph/extraction-manifest.json", root)
    script = root / "scripts/kg/lookup.py"
    import shlex
    return {"contract_version": CONTRACT, "package_version": PACKAGE_VERSION,
        "product_root": str(root), "required_languages": sorted(languages), "dependencies": dependencies,
        "ready": not errors, "errors": errors, "extraction_completeness": "complete" if not freshness else "unknown-or-stale",
        "freshness_diagnostics": freshness[:3], "mcp_available": mcp_available,
        "mcp_diagnostic": "transport unavailable; use bounded CLI" if mcp_available is False else "transport must be verified by the operator",
        "cli_fallback": "NEBULA_PRODUCT_ROOT=" + shlex.quote(str(root)) + " python3 " + shlex.quote(str(script)) + " F#### --view routing",
        "global_configuration_changed": False}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--product-root", type=Path, required=True)
    parser.add_argument("--mcp-unavailable", action="store_true")
    args = parser.parse_args()
    try:
        result = check(args.product_root, mcp_available=False if args.mcp_unavailable else None)
        print(json.dumps(result, indent=2))
        return 0 if result["ready"] else 1
    except (OSError, ValueError, TypeError, KeyError, AttributeError, yaml.YAMLError):
        parser.exit(2, "portable: invalid or unreadable product bindings\n")


if __name__ == "__main__":
    raise SystemExit(main())
