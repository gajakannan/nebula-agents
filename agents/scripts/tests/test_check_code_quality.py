"""check-code-quality.py: file arguments are scanned and an empty scan never passes."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "code-reviewer" / "scripts" / "check-code-quality.py"


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], capture_output=True, text=True, check=False
    )


def test_file_argument_is_scanned_and_long_lines_reported(tmp_path: Path) -> None:
    source = tmp_path / "module.py"
    source.write_text("x = 1\n" + "y = '" + "a" * 130 + "'\n")
    result = run(str(source))
    assert result.returncode == 0, result.stdout
    assert "Scanned 1 file(s)" in result.stdout
    assert f"{source}:2" in result.stdout


def test_several_file_and_directory_arguments_are_combined(tmp_path: Path) -> None:
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "a.py").write_text("a = 1\n")
    (tmp_path / "b.py").write_text("b = 2\n")
    result = run(str(tmp_path / "pkg"), str(tmp_path / "b.py"))
    assert result.returncode == 0, result.stdout
    assert "Scanned 2 file(s)" in result.stdout


def test_todo_in_a_file_argument_fails(tmp_path: Path) -> None:
    source = tmp_path / "todo.py"
    source.write_text("# TODO remove\n")
    result = run(str(source))
    assert result.returncode == 1
    assert "TODO/FIXME count exceeded: 1" in result.stdout


def test_empty_scan_is_an_error_not_a_pass(tmp_path: Path) -> None:
    ignored = tmp_path / "image.png"
    ignored.write_bytes(b"\x89PNG")
    result = run(str(ignored))
    assert result.returncode == 2
    assert "Scanned 0 file(s)" in result.stdout
