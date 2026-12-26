"""Authorized, verified source reads for governed exploration (F0011-S0003, ADR-011).

One immutable buffer is read, hashed, decoded and sliced, so a hash always describes
exactly the text beside it. Text read here is data; nothing in it is interpreted.
"""
from __future__ import annotations

from dataclasses import dataclass
from fnmatch import fnmatchcase
import hashlib
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess

MAX_FILE_BYTES = 2 * 1024 * 1024
DENIED_FOLDERS = {".git", ".kg-state"}
DENIED_NAMES = (".env*", "*.pem", "*.key", "*.p12", "*.pfx", "id_rsa*", "id_ed25519*", "*credentials*.json")
# One message for every refusal, so a caller cannot learn why a path is protected.
FORBIDDEN = "path is not readable through kg_explore"


class SourceProblem(Exception):
    """Source could not be served. Messages never quote file contents."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code, self.message = code, message


class FileTooLarge(PermissionError):
    pass


def read_contained(root: Path, rel: str, *, limit: int = MAX_FILE_BYTES) -> bytes:
    """Read one regular file under root, refusing a symlink in any component.

    Raises FileNotFoundError when absent and PermissionError when not allowed.
    """
    parts = PurePosixPath(rel).parts
    if not parts or "\0" in rel or rel.startswith("/") or ".." in parts:
        raise PermissionError("path is outside the product")
    descriptor = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for index, part in enumerate(parts):
            last = index == len(parts) - 1
            flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | (0 if last else os.O_DIRECTORY)
            try:
                following = os.open(part, flags, dir_fd=descriptor)
            except FileNotFoundError:
                raise
            except OSError as exc:
                raise PermissionError("path is not a readable regular file") from exc
            os.close(descriptor)
            descriptor = following
        details = os.fstat(descriptor)
        if not stat.S_ISREG(details.st_mode):
            raise PermissionError("path is not a readable regular file")
        with os.fdopen(os.dup(descriptor), "rb") as source:
            data = source.read(limit + 1)
        if len(data) > limit:
            raise FileTooLarge("file is over the size limit")
        return data
    finally:
        os.close(descriptor)


def _git(root: Path, *arguments: str, options: tuple[str, ...] = ("--literal-pathspecs",)) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(["git", *options, "-C", str(root), *arguments],
                              capture_output=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as exc:
        raise SourceProblem("path_forbidden", FORBIDDEN) from exc


def _well_formed(rel: str) -> bool:
    path = PurePosixPath(rel)
    return bool(rel) and path.as_posix() == rel and not path.is_absolute() and rel != "." \
        and ".." not in path.parts and not any(c in rel for c in "\0\\\n")


def _denied(rel: str) -> bool:
    parts = [part.lower() for part in PurePosixPath(rel).parts]
    return bool(DENIED_FOLDERS & set(parts)) or any(fnmatchcase(p, name) for p in parts for name in DENIED_NAMES)


def refusals(root: Path, paths: list[str]) -> dict[str, str]:
    """{path: path_forbidden | path_not_found} for every path that may not be read.

    Only files Git would show are readable, minus `.agentignore` and the denylist.
    Outside a Git checkout, or if Git fails, everything is refused.
    """
    wanted = [p for p in dict.fromkeys(paths) if _well_formed(p) and not _denied(p)]
    refused = {p: "path_forbidden" for p in paths if p not in wanted}
    if not wanted:
        return refused
    listed = _git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *wanted)
    visible = set(listed.stdout.decode("utf-8", "surrogateescape").split("\0")) if listed.returncode == 0 else set()
    ignore = root / ".agentignore"
    guarded = ignore.is_symlink() or ignore.exists()
    if guarded and visible:
        hidden = _git(root, "ls-files", "-z", "--cached", "--others", "--ignored",
                      f"--exclude-from={ignore}", "--", *wanted)
        if hidden.returncode != 0 or ignore.is_symlink():
            visible = set()
        visible -= set(hidden.stdout.decode("utf-8", "surrogateescape").split("\0"))
    for path in wanted:
        if path in visible:
            continue
        refused[path] = "path_forbidden"
        if not os.path.lexists(root / path):
            # Say "not found" only for a path no ignore rule covers, or the answer would reveal protected files.
            # check-ignore refuses --literal-pathspecs; a leading "./" keeps the name literal instead.
            options = ("-c", f"core.excludesFile={ignore}") if guarded else ()
            if _git(root, "check-ignore", "--no-index", "-q", "--", f"./{path}", options=options).returncode == 1:
                refused[path] = "path_not_found"
    return refused


@dataclass(frozen=True)
class Slice:
    path: str
    start: int
    end: int
    text: str
    sha256: str
    file_sha256: str


@dataclass(frozen=True)
class SourceFile:
    path: str
    file_sha256: str
    lines: tuple[str, ...]  # each keeps its own line ending

    def slice(self, start: int, end: int | None = None) -> Slice:
        """Whole lines start..end, inclusive. An end past the last line stops at the last line."""
        end = len(self.lines) if end is None else min(end, len(self.lines))
        if not 1 <= start <= end:
            raise SourceProblem("range_invalid", f"the requested lines are not in this file, which has {len(self.lines)}")
        text = "".join(self.lines[start - 1:end])
        return Slice(self.path, start, end, text, hashlib.sha256(text.encode()).hexdigest(), self.file_sha256)


def load_source(root: Path, rel: str) -> SourceFile:
    root = root.resolve()
    refused = refusals(root, [rel]).get(rel)
    if refused == "path_not_found":
        raise SourceProblem("path_not_found", "path does not exist in the product")
    if refused:
        raise SourceProblem("path_forbidden", FORBIDDEN)
    try:
        data = read_contained(root, rel)
    except FileNotFoundError as exc:
        raise SourceProblem("path_not_found", "path does not exist in the product") from exc
    except FileTooLarge as exc:
        raise SourceProblem("file_too_large", f"file is over {MAX_FILE_BYTES} bytes") from exc
    except OSError as exc:
        raise SourceProblem("path_forbidden", FORBIDDEN) from exc
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SourceProblem("not_text", "file is not UTF-8 text") from exc
    if "\0" in text:
        raise SourceProblem("not_text", "file is not UTF-8 text")
    # Only "\n" separates lines, as in the extractors; str.splitlines would also split on form feeds.
    lines = text.split("\n")
    kept = [line + "\n" for line in lines[:-1]] + ([lines[-1]] if lines[-1] else [])
    return SourceFile(rel, hashlib.sha256(data).hexdigest(), tuple(kept))


def source_unchanged(root: Path, files: list[SourceFile]) -> bool:
    try:
        return all(hashlib.sha256(read_contained(root.resolve(), f.path)).hexdigest() == f.file_sha256 for f in files)
    except OSError:
        return False
