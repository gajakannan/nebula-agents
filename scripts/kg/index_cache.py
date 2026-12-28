"""Current symbol-index selection and local refresh (F0011-S0003, ADR-011).

Everything written here stays under `.kg-state/explore/`. The committed index and its
receipt are read, never repaired. When no current index can be produced, an old symbol
range is reused only if `prove_range` shows nothing it depends on has changed.
"""
from __future__ import annotations

from contextlib import contextmanager, suppress
from dataclasses import dataclass, field
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import signal
import subprocess
import sys
import time
from typing import Iterator, Literal

import yaml

import extraction_contract as contract
import kg_common as kg
from references import AuthoredSnapshot, concepts_for_path
from source_snippets import SourceFile, SourceProblem

STATE = ".kg-state/explore"
DEFAULT_SECONDS = 60.0
KEEP = 2
COMMITTED_FOLDER = "planning-mds/knowledge-graph"
LOCAL_OUTPUTS = {"code-index.json", "symbol-index.json"}
_KEY = re.compile(r"[0-9a-f]{64}")
_COLLISION = re.compile(r"(.+)-\d+")
_YAML = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


@dataclass(frozen=True)
class Generation:
    """An index whose stored outputs were read once and matched their receipt."""
    id: str
    receipt: dict
    bindings: dict[str, dict]
    symbols: dict[str, dict]
    compilation_roots: dict[str, list[str]]


@dataclass(frozen=True)
class GenerationResult:
    status: Literal["current", "stale", "unavailable"]
    generation: Generation | None = None        # set only when current
    candidates: tuple[Generation, ...] = ()     # intact but stale; usable only through prove_range
    problem: SourceProblem | None = None


@dataclass(frozen=True)
class SymbolRange:
    start: int
    end: int
    origin: Literal["current_extraction", "validated_reuse"]
    trust: Literal["current", "reused_proven"]


def binding_set(bindings: dict[str, dict]) -> dict[str, frozenset]:
    """What bindings select and which are tests, without file ordering or presentation fields."""
    return {node: frozenset((entry["bucket"], entry["pattern"]) for entry in binding["declared_paths"])
            for node, binding in bindings.items() if binding["declared_paths"]}


def _generation(receipt: dict, code_index: dict, index: dict) -> Generation:
    symbols = {symbol["id"]: symbol for symbol in index["symbols"]}
    return Generation(contract.digest(receipt), receipt, kg.build_binding_index(code_index), symbols,
                      index["summary"]["compilation_roots_by_language"])


def _verified(folder: Path, names: dict[str, str]) -> dict[str, bytes] | None:
    contents = {name: (folder / name).read_bytes() for name in names}
    matches = all(hashlib.sha256(data).hexdigest() == names[name] for name, data in contents.items())
    return contents if matches else None


def committed_generation(root: Path) -> Generation | None:
    """The committed index if it is intact, whether or not it is still current."""
    folder = root / COMMITTED_FOLDER
    try:
        if (root / ".kg-state/extraction-pending.json").exists():
            return None
        receipt = json.loads((folder / "extraction-manifest.json").read_bytes())
        if not contract.complete_receipt(receipt, contract.TRACKED):
            return None
        names = {rel.rsplit("/", 1)[1]: sha for rel, sha in receipt["outputs"].items()}
        # Its bindings are recoverable only while code-index.yaml is the one it was extracted from.
        names["code-index.yaml"] = receipt["inputs"][f"{COMMITTED_FOLDER}/code-index.yaml"]
        contents = _verified(folder, names)
        return contents and _generation(receipt, yaml.load(contents["code-index.yaml"], _YAML),
                                        yaml.load(contents["symbol-index.yaml"], _YAML))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, yaml.YAMLError):
        return None


def local_generation(root: Path) -> Generation | None:
    """The generation current.json names, if it is intact."""
    state = root / STATE
    try:
        for _attempt in range(2):  # Another caller may retire it between the two reads.
            pointer = json.loads((state / "current.json").read_bytes())
            key = pointer["generation"]
            if pointer["contract_version"] != 1 or not _KEY.fullmatch(key):
                return None
            folder = state / "generations" / key
            if any(p.is_symlink() for p in (state.parent, state, folder.parent, folder)):
                return None
            try:
                receipt = json.loads((folder / "receipt.json").read_bytes())
                if not contract.complete_receipt(receipt, LOCAL_OUTPUTS) or _key(receipt) != key:
                    return None
                contents = _verified(folder, receipt["outputs"])
            except FileNotFoundError:
                continue
            return contents and _generation(receipt, json.loads(contents["code-index.json"]),
                                            json.loads(contents["symbol-index.json"]))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass
    return None


def _key(receipt: dict) -> str:
    return contract.digest({"inputs": receipt["inputs"], "memberships": receipt["memberships"],
                            "bindings": receipt["outputs"]["code-index.json"],
                            "implementation": receipt["implementation"]})


def is_current(generation: Generation, snapshot: AuthoredSnapshot, root: Path) -> bool:
    try:
        return (generation.receipt["implementation"] == contract.implementation_identity()
                and binding_set(generation.bindings) == binding_set(snapshot.bindings)
                and not contract.changed_inputs(_without_projection(generation.receipt), root))
    except (OSError, ValueError, TypeError, contract.ExtractionError):
        return False


def _without_projection(receipt: dict) -> dict:
    """Authored bindings are compared directly, so the compiled code-index.yaml need not match."""
    return {**receipt, "inputs": {rel: sha for rel, sha in receipt["inputs"].items()
                                  if rel != f"{COMMITTED_FOLDER}/code-index.yaml"}}


# --------------------------------------------------------------------------- refresh

@contextmanager
def _opened(name: str | Path, parent: int | None = None) -> Iterator[int]:
    """A real folder held open: replacing its name with a link cannot redirect work done through it."""
    try:
        descriptor = contract.open_folder(name, parent)
    except OSError as exc:
        raise SourceProblem("refresh_failed", f"{STATE} and its folders must be real folders, not links") from exc
    try:
        yield descriptor
    finally:
        os.close(descriptor)


@contextmanager
def _created(name: str, parent: int) -> Iterator[int]:
    with suppress(FileExistsError):
        os.mkdir(name, 0o700, dir_fd=parent)
    with _opened(name, parent) as descriptor:
        yield descriptor


@contextmanager
def _cache(root: Path) -> Iterator[int]:
    """`.kg-state/explore`, created privately and held open. No component may be a link."""
    outer, inner = STATE.split("/")
    with _opened(root) as product, _created(outer, product) as state, _created(inner, state) as cache:
        yield cache


def state_folder(root: Path) -> Path:
    with _cache(root):
        return root / STATE


@contextmanager
def _locked(cache: int, deadline: float) -> Iterator[None]:
    descriptor = os.open("lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600, dir_fd=cache)
    try:
        while True:
            try:
                fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() > deadline:
                    raise SourceProblem("refresh_timeout", "another index refresh did not finish within the time limit")
                time.sleep(0.05)
        yield
    finally:
        os.close(descriptor)  # Also releases the lock.


def _extract(root: Path, staging: Path, deadline: float) -> None:
    """Run the extractor in its own process group, so node and dotnet children die with it."""
    process = subprocess.Popen(
        [sys.executable, str(Path(__file__).resolve().with_name("symbols.py")), "--staging-dir", str(staging)],
        cwd=root, env={**os.environ, "NEBULA_PRODUCT_ROOT": str(root), "PYTHONDONTWRITEBYTECODE": "1"},
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    try:
        code = process.wait(timeout=max(0.0, deadline - time.monotonic()))
    except subprocess.TimeoutExpired as exc:
        raise SourceProblem("refresh_timeout", "the index refresh did not finish within the time limit") from exc
    finally:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()
    if code == 3:
        raise SourceProblem("extractor_unavailable", "an extractor this product needs is not installed")
    if code:
        raise SourceProblem("refresh_failed", "the index refresh failed; bound source may not parse")


def _retire(generations: int, keep: str) -> None:
    """Delete old generations only: real folders named by a generation key. Anything else is left alone."""
    with os.scandir(generations) as entries:
        old = [(entry.stat(follow_symlinks=False).st_mtime, entry.name) for entry in entries
               if entry.name != keep and _KEY.fullmatch(entry.name) and entry.is_dir(follow_symlinks=False)]
    for _modified, name in sorted(old, reverse=True)[KEEP - 1:]:
        shutil.rmtree(name, ignore_errors=True, dir_fd=generations)


def _refresh(root: Path, cache: int, snapshot: AuthoredSnapshot, deadline: float) -> None:
    """Build, verify and publish one generation. The caller holds the lock.

    Every write, rename and deletion goes through an open folder, and rmtree refuses links. The
    extractor opens the staging folder the same way; if that is not this one, no receipt appears here.
    """
    with _created("generations", cache) as generations:
        for name in os.listdir(cache):
            if name.startswith("staging-"):
                shutil.rmtree(name, ignore_errors=True, dir_fd=cache)
        staging = f"staging-{secrets.token_hex(8)}"
        os.mkdir(staging, 0o700, dir_fd=cache)
        try:
            with _opened(staging, cache) as work:
                # Same order as the compiler: the first binding in ID order names a shared file's symbols.
                records = [{"id": node, "paths": snapshot.bindings[node].get("paths", {})}
                           for node in sorted(snapshot.bindings)]
                contract.write_new("code-index.json", work, json.dumps({"node_bindings": records}).encode())
                _extract(root, root / STATE / staging, deadline)
                receipt = json.loads(contract.read_file("receipt.json", work))
            if not contract.complete_receipt(receipt, LOCAL_OUTPUTS) or contract.changed_inputs(receipt, root):
                raise SourceProblem("refresh_failed", "source changed while the index was being refreshed")
            key = _key(receipt)
            with suppress(FileNotFoundError):  # Present with the same inputs, so it was judged damaged.
                shutil.rmtree(key, dir_fd=generations)
            os.rename(staging, key, src_dir_fd=cache, dst_dir_fd=generations)
            with suppress(FileNotFoundError):  # Left by a crash; the lock makes one name enough.
                os.unlink("current.tmp", dir_fd=cache)
            contract.write_new("current.tmp", cache, json.dumps({"contract_version": 1, "generation": key}).encode())
            os.replace("current.tmp", "current.json", src_dir_fd=cache, dst_dir_fd=cache)
            _retire(generations, key)
        finally:
            shutil.rmtree(staging, ignore_errors=True, dir_fd=cache)


def current_generation(root: Path, snapshot: AuthoredSnapshot, *, seconds: float = DEFAULT_SECONDS) -> GenerationResult:
    root = root.resolve()
    deadline = time.monotonic() + seconds
    committed = committed_generation(root)
    if committed and is_current(committed, snapshot, root):
        return GenerationResult("current", committed)
    local = local_generation(root)
    if local and is_current(local, snapshot, root):
        return GenerationResult("current", local)
    try:
        with _cache(root) as cache, _locked(cache, deadline):
            local = local_generation(root)  # Another caller may have refreshed while this one waited.
            if not (local and is_current(local, snapshot, root)):
                _refresh(root, cache, snapshot, deadline)
                local = local_generation(root)
        if local and is_current(local, snapshot, root):
            return GenerationResult("current", local)
        problem = SourceProblem("refresh_failed", "source changed while the index was being refreshed")
    except SourceProblem as exc:
        problem = exc
    except (OSError, ValueError, contract.ExtractionError):
        problem = SourceProblem("refresh_failed", "the local index cache could not be written or read")
    candidates = tuple(g for g in (local, committed) if g)
    return GenerationResult("stale" if candidates else "unavailable", None, candidates, problem)


# --------------------------------------------------------------------------- range trust

def _lines(symbol: dict, source: SourceFile) -> tuple[int, int] | None:
    start, end = symbol.get("line"), symbol.get("end_line")
    valid = type(start) is int and type(end) is int and 1 <= start <= end <= len(source.lines)
    return (start, end) if valid else None


def prove_range(generation: Generation, snapshot: AuthoredSnapshot, symbol: dict, source: SourceFile,
                root: Path) -> SymbolRange:
    """Reuse a stale generation's range, or raise range_untrusted naming the first unproven condition."""
    def require(condition: bool, why: str) -> None:
        if not condition:
            raise SourceProblem("range_untrusted", f"the indexed range cannot be reused: {why}")

    root = root.resolve()
    rel, node, language = symbol["file"], symbol["node"], symbol["language"]
    receipt = generation.receipt  # Loading it already proved its outputs intact.
    require(receipt["implementation"] == contract.implementation_identity(), "the extractor changed")
    require(source.path == rel and receipt["inputs"].get(rel) == source.file_sha256, "the file changed")
    owners = concepts_for_path(snapshot.bindings, rel)
    require(node in owners and owners == concepts_for_path(generation.bindings, rel), "the file's bindings changed")
    collision = _COLLISION.fullmatch(symbol["id"])
    require(not (collision and collision.group(1) in generation.symbols), "its ID depends on other symbols' order")
    try:
        changed = contract.changed_inputs(_without_projection(receipt), root)
    except (OSError, ValueError, TypeError, contract.ExtractionError):
        changed = None
    require(changed is not None, "its inputs cannot be checked")
    # Files that only the authored bindings select are additions the receipt could not have listed.
    visible = contract.git_visible_files(root)
    require(visible is not None, "its inputs cannot be checked")
    suffixes = {"python": (".py",), "csharp": (".cs",), "typescript": (".ts", ".tsx")}[language]
    changed |= {path for path in visible if path.endswith(contract.SOURCE_SUFFIXES) and path not in receipt["inputs"]
                and contract.is_visible(path, visible) and concepts_for_path(snapshot.bindings, path)}
    require(not any(node in concepts_for_path(index, path) for path in changed
                    for index in (snapshot.bindings, generation.bindings)), "another file of the same concept changed")
    if language != "python":  # Python ranges come from one file's syntax tree alone.
        roots = tuple(folder.rstrip("/") + "/" for folder in generation.compilation_roots.get(language, []))
        require(not any(path.endswith(suffixes) or path.startswith(roots) for path in changed),
                "a compilation input changed")
    lines = _lines(symbol, source)
    require(lines is not None, "the indexed lines are not valid")
    return SymbolRange(*lines, "validated_reuse", "reused_proven")


def symbol_range(result: GenerationResult, snapshot: AuthoredSnapshot, symbol: dict, source: SourceFile,
                 root: Path) -> SymbolRange:
    """The range of a symbol in exactly the bytes held by `source`."""
    if result.generation is None:
        owner = next((g for g in result.candidates if g.symbols.get(symbol["id"]) == symbol), None)
        if owner is None:
            raise SourceProblem("range_untrusted", "the indexed range cannot be reused: no intact index holds it")
        return prove_range(owner, snapshot, symbol, source, root)
    lines = _lines(symbol, source)
    if lines is None or result.generation.receipt["inputs"].get(symbol["file"]) != source.file_sha256:
        raise SourceProblem("source_drift", "the source changed after the index was read")
    return SymbolRange(*lines, "current_extraction", "current")
