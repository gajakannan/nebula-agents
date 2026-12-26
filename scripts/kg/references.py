#!/usr/bin/env python3
"""Governing-reference discovery from authored shards (F0011-S0002, ADR-011).

References are resolved from ``kg-source/**`` as it is on disk now, never from the
committed projection, which can be stale and drops the edges of excluded features.
Everything a result depends on is hashed, and `discover` rechecks those hashes
before returning. Nothing here writes, ranks or trims.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import os
from pathlib import Path, PurePosixPath
import time
from typing import Any, Literal

import yaml

import kg_common as kg
from compile import _records
import shard_validate
from source_snippets import SourceProblem, read_contained, refusals

SOURCE_DIR = "planning-mds/kg-source"
DEFAULT_SECONDS = 3.0


class ReferenceProblem(Exception):
    """Current reference evidence could not be established. Messages never quote file contents."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code, self.message = code, message


@dataclass(frozen=True)
class AuthoredSnapshot:
    input_id: str                      # digest of every (path, sha256), so membership counts too
    files: dict[str, str]
    features: dict[str, dict]          # excluded features included, with their edges
    stories: dict[str, dict]           # each with its owning "feature"
    nodes: dict[str, dict]
    bindings: dict[str, dict]


@dataclass(frozen=True)
class ScopeResult:
    requested: str | None
    effective: str | None
    basis: Literal["explicit", "inferred", "none"]
    resolution: Literal["resolved", "ambiguous", "mismatch", "unmapped", "not_found"]
    alternatives: tuple[str, ...] = ()
    concept_ids: tuple[str, ...] = ()  # concepts whose references apply


@dataclass(frozen=True)
class ReferenceResult:
    verdict: Literal["complete", "none_recorded", "incomplete", "blocked"]
    freshness: Literal["current", "unverified"]
    mandatory: tuple[dict, ...] = ()
    related: tuple[dict, ...] = ()
    diagnostics: tuple[dict, ...] = ()
    documents: dict[str, str] = field(default_factory=dict)
    mandatory_total: int = 0           # recorded, including any that could not be read


def _check_time(deadline: float) -> None:
    if time.monotonic() > deadline:
        raise ReferenceProblem("reference_timeout", "governing references were not resolved within the time limit")


def _read_shards(root: Path, deadline: float) -> dict[str, bytes]:
    """Every YAML file under kg-source, including the ontology, ledgers and projection header."""
    base = root / SOURCE_DIR
    found: list[str] = []

    def unreadable(error: OSError) -> None:
        raise error
    try:
        if base.is_symlink() or not base.is_dir():
            raise ReferenceProblem("authored_invalid", f"{SOURCE_DIR} is missing or is not a directory")
        for directory, folders, names in os.walk(base, onerror=unreadable):
            for name in [*folders, *(n for n in names if n.endswith((".yaml", ".yml")))]:
                path = Path(directory) / name
                if path.is_symlink():
                    raise ReferenceProblem("authored_invalid", "symlinks are not allowed in kg-source")
                if name in names:
                    found.append(path.relative_to(root).as_posix())
        contents = {}
        for rel in sorted(found):
            _check_time(deadline)
            contents[rel] = read_contained(root, rel)
        return contents
    except FileNotFoundError as exc:  # Listed, then removed before it was read.
        raise ReferenceProblem("reference_drift", "authored shards changed while they were being read") from exc
    except OSError as exc:
        raise ReferenceProblem("authored_invalid", "an authored shard cannot be read") from exc


def _hashes(contents: dict[str, bytes]) -> dict[str, str]:
    return {rel: hashlib.sha256(data).hexdigest() for rel, data in contents.items()}


def _input_id(files: dict[str, str]) -> str:
    return hashlib.sha256("".join(f"{rel}\0{sha}\n" for rel, sha in sorted(files.items())).encode()).hexdigest()


def load_snapshot(root: Path, *, deadline: float) -> AuthoredSnapshot:
    root = root.resolve()
    contents = _read_shards(root, deadline)
    report = shard_validate.Report()
    features: dict[str, dict] = {}
    stories: dict[str, dict] = {}
    nodes: dict[str, dict] = {}
    bindings: dict[str, dict] = {}

    def add(target: dict[str, dict], record: dict, rel: str) -> None:
        if record["id"] in target:
            raise ReferenceProblem("authored_invalid", f"duplicate authored id in {rel}"[:300])
        target[record["id"]] = record

    for rel, data in contents.items():
        _check_time(deadline)
        try:
            parsed = yaml.safe_load(data.decode("utf-8")) or {}
        except (yaml.YAMLError, UnicodeDecodeError) as exc:
            raise ReferenceProblem("authored_invalid", f"authored shard is not valid YAML: {rel}"[:300]) from exc
        if PurePosixPath(rel).name in shard_validate.NON_SHARD_BASENAMES:
            continue
        try:
            shard_validate.validate_shard_data(root / rel, parsed, report)
        except SystemExit as exc:  # Raised by the shared loader; it must not end a server.
            raise ReferenceProblem("authored_invalid", "the product's shard schemas are missing or invalid") from exc
        if report.errors:
            raise ReferenceProblem("authored_invalid", f"authored shard fails validation: {rel}"[:300])
        directory = shard_validate.classify_directory(root / rel).directory
        for record in _records(parsed) if directory != "ontology" else []:
            if directory == "features":
                add(features, record, rel)
                for story in record.get("story_mappings") or []:
                    add(stories, {**story, "feature": record["id"]}, rel)
            elif directory == "bindings":
                add(bindings, record, rel)
            elif directory != "exclusions":
                add(nodes, record, rel)
                for state in record.get("states") or []:
                    if isinstance(state, dict) and isinstance(state.get("id"), str):
                        add(nodes, state, rel)
    files = _hashes(contents)
    return AuthoredSnapshot(_input_id(files), files, features, stories, nodes,
                            kg.build_binding_index({"node_bindings": list(bindings.values())}))


# --------------------------------------------------------------------------- scope

def concepts_for_path(bindings: dict[str, dict], path: str) -> tuple[str, ...]:
    """Concepts whose bindings select this file, as index extraction selects them."""
    return tuple(sorted(concept for concept, binding in bindings.items()
                        if any(kg.pattern_selects(entry["pattern"], path) for entry in binding["declared_paths"])))


def _bare(scope_id: str) -> str:
    return scope_id.split(":", 1)[1]


def _affects(snapshot: AuthoredSnapshot, scope_id: str) -> set[str]:
    record = snapshot.stories.get(scope_id) or snapshot.features[scope_id]
    if scope_id in snapshot.stories and not record.get("affects"):
        record = snapshot.features[record["feature"]]
    return set(kg.edge_ref_ids(record.get("affects") or []))


def _mandatory_reasons(snapshot: AuthoredSnapshot, scope_id: str, concepts: set[str]) -> dict[str, set[str]]:
    """{reference id: ids of the records that declare it in governed_by}."""
    owners = [scope_id]
    if scope_id in snapshot.stories:
        owners.append(snapshot.stories[scope_id]["feature"])
    found: dict[str, set[str]] = {}
    for owner in [*owners, *concepts]:
        record = snapshot.stories.get(owner) or snapshot.features.get(owner) or snapshot.nodes.get(owner) or {}
        for ref in kg.edge_ref_ids(record.get("governed_by") or []):
            found.setdefault(ref, set()).add(owner)
    return found


def resolve_scope(snapshot: AuthoredSnapshot, scope: str | None, source_path: str | None) -> ScopeResult:
    bound = set(concepts_for_path(snapshot.bindings, source_path)) if source_path is not None else set()
    if scope is not None:
        scope_id = kg.normalize_target_id(scope)
        if scope_id not in snapshot.stories and scope_id not in snapshot.features:
            return ScopeResult(scope, None, "explicit", "not_found")
        affects = _affects(snapshot, scope_id)
        if source_path is not None and not bound & affects:
            return ScopeResult(scope, None, "explicit", "mismatch" if bound else "unmapped")
        return ScopeResult(scope, _bare(scope_id), "explicit", "resolved", (), tuple(sorted(affects | bound)))
    if source_path is None:
        raise ValueError("a scope or a source path is required")

    stories = [s for s in snapshot.stories if _affects(snapshot, s) & bound]
    families = {f for f in snapshot.features if _affects(snapshot, f) & bound}
    families |= {snapshot.stories[s]["feature"] for s in stories}
    if not families:
        return ScopeResult(None, None, "none", "unmapped")
    if len(families) > 1:
        return ScopeResult(None, None, "none", "ambiguous", tuple(sorted(map(_bare, families))))

    chosen = next(iter(families))
    if len(stories) == 1:
        chosen = stories[0]
    elif stories:
        rules = lambda s: frozenset(_mandatory_reasons(snapshot, s, _affects(snapshot, s) | bound))
        # The feature may stand in for its stories only when that loses no story rule.
        if {rules(s) for s in stories} != {rules(chosen)}:
            return ScopeResult(None, None, "none", "ambiguous", tuple(sorted(map(_bare, stories))))
    return ScopeResult(None, _bare(chosen), "inferred", "resolved", (),
                       tuple(sorted(_affects(snapshot, chosen) | bound)))


# --------------------------------------------------------------------------- references

def _diagnostic(code: str, message: str) -> dict:
    return {"code": code, "message": message[:300]}


_SCOPE_PROBLEMS = {
    "not_found": ("scope_not_found", "the requested feature or story is not in the authored graph"),
    "mismatch": ("scope_source_mismatch", "the source is bound only to concepts outside the requested scope"),
    "unmapped": ("source_unmapped", "no feature or story covers this source through an approved binding"),
}


def _with_successors(snapshot: AuthoredSnapshot, reasons: dict[str, set[tuple[str, str]]],
                     successors: dict[str, list[str]], tier_field: str) -> None:
    """Add every ADR that replaces one already in the tier; its reason names the ADR it replaces."""
    pending = sorted(reasons)
    visited: set[str] = set()
    while pending:
        current = pending.pop(0)
        if current in visited:
            continue
        visited.add(current)
        for successor in successors.get(current, []):
            reasons.setdefault(successor, set()).add((current, tier_field))
            pending.append(successor)


def resolve_references(snapshot: AuthoredSnapshot, scope: ScopeResult, root: Path, *,
                       deadline: float) -> ReferenceResult:
    if scope.resolution != "resolved":
        if scope.resolution == "ambiguous":
            kind = "stories with different rules" if "-S" in scope.alternatives[0] else "feature families"
            problem = _diagnostic("scope_ambiguous",
                                  f"{len(scope.alternatives)} {kind} own this source; select one with --scope")
        else:
            problem = _diagnostic(*_SCOPE_PROBLEMS[scope.resolution])
        return ReferenceResult("incomplete", "current", diagnostics=(problem,))

    root = root.resolve()
    scope_id = kg.normalize_target_id(scope.effective)
    concepts = set(scope.concept_ids)
    known = snapshot.nodes.keys() | snapshot.features.keys() | snapshot.stories.keys()
    diagnostics = [_diagnostic("reference_missing", f"concept {concept} is not in the authored graph")
                   for concept in sorted(concepts - known)]
    blocked = bool(diagnostics)  # An unreadable concept could itself carry a rule.

    mandatory = {ref: {(via, "governed_by") for via in owners}
                 for ref, owners in _mandatory_reasons(snapshot, scope_id, concepts).items()}
    related: dict[str, set[tuple[str, str]]] = {}
    for concept in concepts:
        entries = snapshot.nodes.get(concept, {}).get("rationale")
        for entry in entries if isinstance(entries, list) else []:
            if isinstance(entry, dict) and isinstance(entry.get("adr"), str):
                related.setdefault(entry["adr"], set()).add((concept, "rationale"))

    successors: dict[str, list[str]] = {}
    for node_id in sorted(snapshot.nodes):
        for old in kg.edge_ref_ids(snapshot.nodes[node_id].get("supersedes") or []):
            if old != node_id:
                successors.setdefault(old, []).append(node_id)
    _with_successors(snapshot, mandatory, successors, "governed_by")
    _with_successors(snapshot, related, successors, "rationale")

    paths = {ref: snapshot.nodes.get(ref, {}).get("path") for ref in sorted(mandatory.keys() | related.keys())}
    try:
        refused = refusals(root, [p for p in paths.values() if isinstance(p, str)])
    except SourceProblem:
        refused = {p: "path_forbidden" for p in paths.values() if isinstance(p, str)}
    documents: dict[str, str] = {}
    tiers: dict[str, list[dict]] = {"mandatory": [], "related": []}
    for ref, path in paths.items():
        _check_time(deadline)
        tier = "mandatory" if ref in mandatory else "related"
        try:
            if not isinstance(path, str) or refused.get(path) == "path_not_found":
                raise FileNotFoundError
            if path in refused:
                raise PermissionError
            documents[path] = hashlib.sha256(read_contained(root, path)).hexdigest()
        except OSError as exc:
            why = "is missing" if isinstance(exc, FileNotFoundError) else "is not a readable product file"
            diagnostics.append(_diagnostic("reference_missing", f"{tier} reference {ref} {why}"))
            blocked |= tier == "mandatory"
            continue
        reasons = mandatory.get(ref, set()) | related.get(ref, set())
        tiers[tier].append({"id": ref, "path": path, "sha256": documents[path], "tier": tier,
                            "reasons": [{"via": via, "field": name} for via, name in sorted(reasons)],
                            "superseded_by": next(iter(successors.get(ref, [])), None)})
    verdict = "blocked" if blocked else "complete" if mandatory else "none_recorded"
    return ReferenceResult(verdict, "current", tuple(tiers["mandatory"]), tuple(tiers["related"]),
                           tuple(diagnostics), documents, len(mandatory))


def unchanged(snapshot: AuthoredSnapshot, result: ReferenceResult, root: Path, *, deadline: float) -> bool:
    """Whether the shards (including which ones exist) and every hashed document are still the same."""
    root = root.resolve()
    if _hashes(_read_shards(root, deadline)) != snapshot.files:
        return False
    try:
        for path, expected in result.documents.items():
            _check_time(deadline)
            if hashlib.sha256(read_contained(root, path)).hexdigest() != expected:
                return False
    except OSError:
        return False
    return True


def discover(root: Path, scope: str | None = None, source_path: str | None = None, *,
             seconds: float = DEFAULT_SECONDS) -> tuple[AuthoredSnapshot | None, ScopeResult, ReferenceResult]:
    """One pinned answer. Drift restarts it once; anything still unproven is blocked, never complete."""
    deadline = time.monotonic() + seconds
    # Reported only when the shards cannot be read at all; the diagnostic carries the real cause.
    resolved = ScopeResult(scope, None, "explicit" if scope is not None else "none",
                           "not_found" if scope is not None else "unmapped")
    snapshot, problem = None, None
    for _attempt in range(2):
        try:
            snapshot = load_snapshot(root, deadline=deadline)
            resolved = resolve_scope(snapshot, scope, source_path)
            result = resolve_references(snapshot, resolved, root, deadline=deadline)
            if unchanged(snapshot, result, root, deadline=deadline):
                return snapshot, resolved, result
            problem = ReferenceProblem("reference_drift", "authored references kept changing during the request")
        except ReferenceProblem as exc:
            problem = exc
            if exc.code != "reference_drift":
                break
    return snapshot, resolved, ReferenceResult("blocked", "unverified",
                                               diagnostics=(_diagnostic(problem.code, problem.message),))
