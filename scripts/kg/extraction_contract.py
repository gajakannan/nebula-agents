"""Required extraction states and recoverable publication of a complete generation."""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import asdict, dataclass
import fcntl
import hashlib
import json
import os
from pathlib import Path
import tempfile
import shutil
import subprocess
from typing import Literal

CONTRACT_VERSION = "1"


class ExtractionError(RuntimeError):
    """An index generation cannot be accepted as current."""


@dataclass(frozen=True)
class ExtractionIdentity:
    language: str
    file_sha256: str
    binding_set_sha256: str
    extractor_contract_version: str
    toolchain_version: str
    compilation_inputs_sha256: str


@dataclass(frozen=True)
class ExtractionResult:
    language: str
    status: Literal["success", "failed", "unavailable"]
    requested_files: tuple[str, ...]
    parsed_files: tuple[str, ...]
    records: tuple[dict, ...]
    diagnostic_code: str | None = None
    diagnostic_message: str | None = None

    def require_complete(self) -> None:
        if self.status != "success" or set(self.requested_files) != set(self.parsed_files):
            raise ExtractionError(f"{self.language}: {self.diagnostic_code or 'incomplete-extraction'}; "
                                  "restore the required extractor and regenerate (prior index is stale)")


def digest(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def implementation_identity() -> str:
    package = Path(__file__).resolve().parent
    names = ["symbols.py", "extraction_contract.py", "ts-symbols/extract.js", "ts-symbols/pnpm-lock.yaml",
             "ts-symbols/pnpm-workspace.yaml", "csharp-symbols/Program.cs", "csharp-symbols/CSharpSymbols.csproj"]
    return digest({name: hashlib.sha256((package / name).read_bytes()).hexdigest()
                   for name in names if (package / name).is_file()})


def cache_identity(path: str, binding_ids: tuple[str, ...], extractor_version: str,
                   toolchain_version: str, compilation_digest: str) -> ExtractionIdentity:
    suffix = Path(path).suffix.lower()
    language = {".py": "python", ".cs": "csharp", ".ts": "typescript", ".tsx": "typescript"}[suffix]
    return ExtractionIdentity(language, hashlib.sha256(Path(path).read_bytes()).hexdigest(),
                              digest(sorted(set(binding_ids))), extractor_version,
                              toolchain_version, compilation_digest)


def atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".kg-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def open_folder(name: str | Path, parent: int | None = None) -> int:
    """Hold a real folder open. Work done through the descriptor cannot be redirected by replacing its name."""
    return os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)


def write_new(name: str, folder: int, data: bytes) -> None:
    descriptor = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=folder)
    with os.fdopen(descriptor, "wb") as out:
        out.write(data)
        out.flush()
        os.fsync(out.fileno())


def read_file(name: str, folder: int) -> bytes:
    with os.fdopen(os.open(name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=folder), "rb") as source:
        return source.read()


@contextmanager
def publication_lock(state_dir: Path):
    for path in [state_dir, *state_dir.parents]:
        if path.is_symlink():
            raise ExtractionError("symlinked extraction state directory")
    state_dir.mkdir(parents=True, exist_ok=True)
    fd = os.open(state_dir / "extraction.lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


TOOLCHAINS = {"python3", "node", "dotnet"}
EXCLUDED_PARTS = {"node_modules", ".venv", "venv", "bin", "obj", "__pycache__"}


def git_visible_files(root: Path) -> set[str] | None:
    """Tracked plus untracked-but-not-ignored files, or None outside a Git checkout.

    Ignored local artifacts (egg-info, build output) differ between a developer
    machine and a fresh clone, so they must not decide index freshness."""
    try:
        result = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached", "--others",
                                 "--exclude-standard"], capture_output=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode != 0:
        return None
    return {p for p in result.stdout.decode("utf-8", "surrogateescape").split("\0") if p}


def is_visible(rel: str, visible: set[str] | None) -> bool:
    return not EXCLUDED_PARTS & set(Path(rel).parts) and (visible is None or rel in visible)


def membership(root: Path, pattern: str, visible: set[str] | None = None) -> list[str]:
    """Files a binding pattern selects, identical on every Python version and checkout."""
    from kg_common import glob_paths
    root = root.resolve()
    if visible is None:
        visible = git_visible_files(root)
    return sorted(rel for rel in (p.relative_to(root).as_posix() for p in glob_paths(root, pattern) if p.is_file())
                  if is_visible(rel, visible))


def toolchain_version(name: str) -> str | None:
    """Human-readable version for the manifest's provenance record."""
    if name not in TOOLCHAINS:
        raise ValueError(f"unknown toolchain {name}")
    executable = shutil.which(name)
    if not executable:
        return None
    try:
        result = subprocess.run([executable, "--version"], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    text = (result.stdout or result.stderr).strip().splitlines()
    return text[0][:80] if result.returncode == 0 and text else None


TRACKED = {"planning-mds/knowledge-graph/symbol-index.yaml",
           "planning-mds/knowledge-graph/unbound-but-referenced.yaml"}
LOCAL = {".kg-state/symbols-cache.json", ".kg-state/compilation-roots.json"}
MANIFEST = "planning-mds/knowledge-graph/extraction-manifest.json"


def safe_target(path: Path, root: Path) -> Path:
    root = root.resolve()
    path = path.absolute()
    if not path.is_relative_to(root) or str(path.relative_to(root)) not in TRACKED | LOCAL | {MANIFEST, ".kg-state/extraction-pending.json"}:
        raise ExtractionError("unexpected extraction publication target")
    for ancestor in [path, *path.parents]:
        if ancestor == root:
            break
        if ancestor.is_symlink():
            raise ExtractionError("symlinks are not permitted in extraction publication paths")
    if not path.resolve().is_relative_to(root):
        raise ExtractionError("extraction publication escapes product root")
    return path


def publish_generation(outputs: dict[Path, bytes], manifest: Path, root: Path,
                       *, inputs: dict[str, str] | None = None, scope: str = "full",
                       memberships: dict[str, list[str]] | None = None,
                       toolchains: dict[str, str] | None = None, implementation: str | None = None) -> None:
    root = root.resolve()
    safe_target(manifest, root)
    for p in outputs:
        safe_target(p, root)
    if not TRACKED <= {str(p.relative_to(root)) for p in outputs}:
        raise ExtractionError("a generation requires both symbol and sidecar outputs")
    state = safe_target(root / ".kg-state/extraction-pending.json", root)
    recover_generation(manifest, root)
    prior = {str(p.relative_to(root)): p.read_bytes().hex() if p.exists() else None
             for p in [*outputs, manifest]}
    atomic_write(state, json.dumps(prior, sort_keys=True).encode())
    try:
        for p, data in outputs.items():
            atomic_write(p, data)
        tracked = {str(p.relative_to(root)): hashlib.sha256(data).hexdigest()
                   for p, data in outputs.items() if str(p.relative_to(root)) in TRACKED}
        receipt = {"contract_version": 1, "status": "complete" if scope == "full" else "partial",
                   "scope": scope, "outputs": tracked, "inputs": inputs or {},
                   "memberships": memberships or {}, "toolchains": toolchains or {}, "implementation": implementation}
        atomic_write(manifest, json.dumps(receipt, sort_keys=True, indent=2).encode() + b"\n")
        state.unlink()
    except BaseException:
        recover_generation(manifest, root)
        raise


def recover_generation(manifest: Path, root: Path) -> None:
    safe_target(manifest, root)
    pending = safe_target(root / ".kg-state/extraction-pending.json", root)
    if not pending.exists():
        return
    prior = json.loads(pending.read_text())
    if not isinstance(prior, dict) or not prior:
        raise ExtractionError("invalid publication recovery marker")
    restored = []
    for rel, data in prior.items():
        path = safe_target(root / rel, root)
        if rel == ".kg-state/extraction-pending.json":
            raise ExtractionError("recursive publication recovery marker")
        restored.append((path, None if data is None else bytes.fromhex(data)))
    # Validate the complete marker before performing any mutation.
    for path, data in restored:
        if data is None:
            path.unlink(missing_ok=True)
        else:
            atomic_write(path, data)
    pending.unlink()


def mark_stale(manifest: Path, root: Path) -> None:
    safe_target(manifest, root)
    receipt = {"contract_version": 1, "status": "stale", "outputs": {}}
    atomic_write(manifest, json.dumps(receipt, sort_keys=True).encode() + b"\n")


SOURCE_SUFFIXES = (".py", ".cs", ".ts", ".tsx")


def compilation_patterns() -> set[str]:
    """Membership patterns whose every file can affect extraction, whatever its suffix."""
    import symbols
    return {root.rstrip("/") + "/**/*" for extractor in (symbols.PythonAstExtractor, symbols.TsExtractor, symbols.CsExtractor)
            for root in extractor.compilation_roots}


def changed_inputs(receipt: dict, root: Path) -> set[str]:
    """Files whose addition, removal or content differs from what this receipt was extracted from.

    Files that cannot affect a symbol (documents selected by a binding) are left out."""
    from kg_common import pattern_selects
    root = root.resolve()
    changed = set()
    for rel, expected in receipt["inputs"].items():
        path = root / rel
        if Path(rel).is_absolute() or ".." in Path(rel).parts or not path.resolve().is_relative_to(root):
            raise ExtractionError("invalid extraction input path")
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            changed.add(rel)
    visible = git_visible_files(root)
    if visible is not None:
        # One listing answers every pattern; globbing each one takes seconds on a large product.
        present = [rel for rel in visible if is_visible(rel, visible) and (root / rel).is_file()]
        select = lambda pattern: {rel for rel in present if pattern_selects(pattern, rel)}
    else:
        select = lambda pattern: set(membership(root, pattern))
    everything = compilation_patterns()
    for pattern, expected in receipt["memberships"].items():
        if Path(pattern).is_absolute() or ".." in Path(pattern).parts:
            raise ExtractionError("invalid extraction membership pattern")
        changed |= {rel for rel in select(pattern) ^ set(expected)
                    if pattern in everything or rel.endswith(SOURCE_SUFFIXES)}
    return changed


def complete_receipt(receipt: object, outputs: set[str]) -> bool:
    return (isinstance(receipt, dict) and receipt.get("contract_version") == 1 and receipt.get("status") == "complete"
            and receipt.get("scope") == "full" and isinstance(receipt.get("implementation"), str)
            and all(isinstance(receipt.get(name), dict) for name in ("outputs", "inputs", "memberships"))
            and set(receipt["outputs"]) == outputs)


def verify_extraction_inputs(manifest: Path, root: Path) -> list[str]:
    """Whether the committed index still describes this revision's source, bindings and extractor.

    Narrower than `verify_generation`: a planning-only change passes. Needs no extractor installed."""
    try:
        safe_target(manifest, root)
        if safe_target(root / ".kg-state/extraction-pending.json", root).exists():
            return ["interrupted extraction publication; regenerate to recover"]
        if not manifest.exists():
            return ["extraction completeness is unknown; regenerate the legacy index"]
        receipt = json.loads(manifest.read_text())
        if not complete_receipt(receipt, TRACKED):
            return ["extraction generation incomplete/stale; regenerate all required languages"]
        errors = []
        if receipt["implementation"] != implementation_identity():
            errors.append("extraction implementation changed")
        for rel, expected in sorted(receipt["outputs"].items()):
            if not (root / rel).is_file() or hashlib.sha256((root / rel).read_bytes()).hexdigest() != expected:
                errors.append(f"extraction output does not match its receipt: {rel}")
        errors += [f"extraction input changed since the index was generated: {rel}"
                   for rel in sorted(changed_inputs(receipt, root))]
        return errors
    except (ValueError, OSError, TypeError, AttributeError, ExtractionError):
        return ["invalid extraction completion manifest; regenerate"]


def verify_generation(manifest: Path, root: Path) -> list[str]:
    try:
        safe_target(manifest, root)
        if safe_target(root / ".kg-state/extraction-pending.json", root).exists():
            return ["interrupted extraction publication; regenerate to recover"]
        if not manifest.exists():
            return ["extraction completeness is unknown; regenerate the legacy index"]
        receipt = json.loads(manifest.read_text())
        if (receipt.get("contract_version") != 1 or receipt.get("status") != "complete"
                or set(receipt.get("outputs", {})) != TRACKED):
            return ["extraction generation incomplete/stale; regenerate all required languages"]
        errors = []
        if receipt.get("implementation") is not None and receipt["implementation"] != implementation_identity():
            errors.append("extraction implementation changed")
        # Toolchain versions are provenance, not freshness: identical source parsed by
        # the pinned extractor packages yields the same ranges on any machine, and a
        # reader does not need the toolchain installed to use a current index.
        for name in receipt.get("toolchains", {}):
            if name not in TOOLCHAINS:
                return ["invalid extraction toolchain identity"]
        visible = git_visible_files(root)
        for pattern, expected in receipt.get("memberships", {}).items():
            if Path(pattern).is_absolute() or ".." in Path(pattern).parts:
                return ["invalid extraction membership pattern"]
            if membership(root, pattern, visible) != expected:
                errors.append(f"extraction membership changed: {pattern}")
        for rel, expected in {**receipt["outputs"], **receipt.get("inputs", {})}.items():
            p = (root / rel).resolve()
            if not p.is_relative_to(root.resolve()) or not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != expected:
                errors.append(f"extraction generation mismatch: {rel}")
        return errors
    except (ValueError, OSError, TypeError, AttributeError, ExtractionError):
        return ["invalid extraction completion manifest; regenerate"]
