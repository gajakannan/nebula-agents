"""Runs real parser tools when installed; CI explicitly requires both toolchains."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[3]


@pytest.mark.parametrize("language", ["typescript", "csharp"])
def test_real_valid_empty_missing_and_syntax_receipts(tmp_path, language):
    if language == "typescript":
        entry = Path(os.environ.get("KG_TS_EXTRACTOR_ROOT", ROOT / "scripts/kg/ts-symbols"))
        command = [shutil.which("node") or "node", str(entry / "extract.js")]
        available = shutil.which("node") and (entry / "node_modules/ts-morph").is_dir()
        suffix, valid, invalid = ".ts", "export function greet(): number { return 1; }\n", "export function ( {\n"
    else:
        entry = Path(os.environ.get("KG_CS_EXTRACTOR_ROOT", ROOT / "scripts/kg/csharp-symbols"))
        dll = list((entry / "bin/Release").glob("net*/CSharpSymbols.dll"))
        command = [shutil.which("dotnet") or "dotnet", str(dll[0]) if dll else "missing.dll"]
        available = shutil.which("dotnet") and dll
        suffix, valid, invalid = ".cs", "public class Greeter { public int Greet() => 1; }\n", "public class {\n"
    if not available:
        if os.environ.get("KG_REQUIRE_REAL_EXTRACTORS") == "1":
            pytest.fail(f"required real {language} toolchain unavailable")
        pytest.skip(f"real {language} toolchain not installed in this runner")
    empty, source = tmp_path / ("empty" + suffix), tmp_path / ("source" + suffix)
    empty.write_text("// valid empty\n")
    source.write_text(valid)
    receipt = tmp_path / "receipt.json"
    def invoke(paths):
        receipt.unlink(missing_ok=True)
        return subprocess.run(command + ["--receipt", str(receipt)], input=json.dumps(paths),
            cwd=tmp_path, text=True, capture_output=True, timeout=120)
    result = invoke([empty.name, source.name])
    assert result.returncode == 0, result.stderr[:500]
    assert set(json.loads(receipt.read_text())["parsed_files"]) == {empty.name, source.name}
    assert json.loads(result.stdout)
    for paths in [["missing" + suffix], [source.name]]:
        source.write_text(invalid)
        result = invoke(paths)
        assert result.returncode != 0 and not receipt.exists()
