import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import jsonschema
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import explore as X
import index_cache as I
import kg_common as kg
import mcp_server
import references as R
import routing
import source_snippets as S

REPO = Path(__file__).resolve().parents[3]
FIXTURE = Path(__file__).parent / "fixtures/explore"
CASES = json.loads((FIXTURE / "expected.json").read_text())["cases"]
SCHEMA = json.loads((REPO / "planning-mds/schemas/kg-explore-v1.schema.json").read_text())
SHARDS = "planning-mds/kg-source"
LONG = "".join(f"        x{n} = {n}  # é\n" for n in range(400))


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    """One product with a current local index, copied for each test."""
    root = tmp_path_factory.mktemp("built") / "product"
    shutil.copytree(FIXTURE, root)
    shutil.copytree(REPO / "planning-mds/schemas/kg-source", root / "planning-mds/schemas/kg-source")
    (root / ".gitignore").write_text(".kg-state/\n")
    (root / "src/shared/long.py").write_text(f"class Long:\n    def body(self):\n{LONG}        return 1\n")
    (root / "src/shared/twin_a.py").write_text("def twin():\n    return 'a'\n")
    (root / "src/shared/twin_b.py").write_text("def twin():\n    return 'b'\n")
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    snapshot = R.load_snapshot(root, deadline=X.time.monotonic() + 10)
    assert I.current_generation(root, snapshot).status == "current"
    return root


@pytest.fixture
def product(built, tmp_path):
    root = tmp_path / "product"
    shutil.copytree(built, root, symlinks=True)
    return root


def ask(root, **request):
    response = X.explore({"contract_version": 1, **request}, root=root)
    check(response, request)
    return response


def items(p):
    return (len(p["scope"]["alternatives"]) + len(p["references"]["items"]) + len(p["related_decisions"])
            + len(p["symbols"]) + len(p["snippets"]) + len(p["routes"]))


def check(response, request):
    """What must hold for every response, whatever was asked."""
    jsonschema.Draft202012Validator(SCHEMA).validate(response)
    if response["status"] == "error":
        return
    assert len(routing._encode(response)) <= request.get("max_output_bytes", 16384)
    assert items(response) <= request.get("max_items", 100)
    assert (response["completeness"]["output"] == "truncated") == bool(response["omitted"])
    for snippet in response["snippets"]:
        assert snippet["sha256"] == X.references.hashlib.sha256(snippet["text"].encode()).hexdigest()
        assert snippet["text"].count("\n") in (snippet["range"]["end"] - snippet["range"]["start"] + 1,
                                              snippet["range"]["end"] - snippet["range"]["start"])


def codes(p):
    return [d["code"] for d in p["diagnostics"]]


def ids(rows):
    return [r["id"] for r in rows]


# --------------------------------------------------------------------------- selection

def test_scope_and_symbol_arrive_together(product):
    p = ask(product, scope="F0007", symbol="eta")
    assert p["status"] == "ok" and ids(p["references"]["items"]) == ["adr:001"] and ids(p["related_decisions"]) == ["adr:004"]
    snippet = p["snippets"][0]
    assert (snippet["path"], snippet["text"]) == ("src/eta.py", "def eta():\n    return 1\n")
    assert (snippet["range_origin"], snippet["range_trust"]) == ("current_extraction", "current")
    assert p["completeness"] == {"extraction": "current", "relationships": "legacy_unverified", "output": "complete",
                                 "traversal": "not_performed"}
    assert "BODY-SENTINEL" not in json.dumps(p)


def test_story_and_path_range(product):
    p = ask(product, scope="F0001-S0001", path="src/alpha.py", lines={"start": 2, "end": 2})
    assert p["status"] == "ok" and ids(p["references"]["items"]) == ["adr:001", "adr:002"]
    assert p["snippets"][0]["text"] == "    return 1\n" and p["snippets"][0]["range_trust"] == "unavailable"
    assert p["completeness"]["extraction"] == "not_needed" and p["snapshot"]["extraction_id"] is None


@pytest.mark.parametrize("case", [c for c in CASES if c["verdict"] != "blocked"], ids=lambda c: c["name"])
def test_the_packet_reports_the_same_answers_as_discovery(product, case):
    request = {k: case[k] for k in ("scope", "path") if case.get(k)}
    p = ask(product, **request)
    assert (p["scope"]["resolution"], p["references"]["verdict"]) == (case["resolution"], case["verdict"])
    assert ids(p["references"]["items"]) == case["mandatory"] and ids(p["related_decisions"]) == case["related"]
    assert p["scope"]["alternatives"] == case.get("alternatives", [])
    if case["verdict"] == "incomplete":
        assert p["status"] == "partial"
        if case["resolution"] != "not_found":
            assert p["snippets"], "explicitly requested source is still served"


def test_a_scope_alone_lists_files_and_says_source_is_a_next_step(product):
    p = ask(product, scope="F0001")
    assert p["status"] == "ok" and not p["snippets"] and not p["symbols"]
    assert {r["file"] for r in p["routes"]} >= {"src/alpha.py", "src/shared/top.py"}
    assert [f["reason"] for f in p["follow_ups"]] == ["select_source"]
    assert [r["file"] for r in ask(product, scope="F0001-S0002")["routes"]] == [r["file"] for r in p["routes"]]


def test_routes_skip_files_that_may_not_be_read(product):
    (product / ".agentignore").write_text("/src/alpha.py\n")
    assert "src/alpha.py" not in {r["file"] for r in ask(product, scope="F0001")["routes"]}


@pytest.mark.parametrize("target", ["F0010", "F0006", "F0011", "F0010-S0003"])
def test_routes_keep_the_order_routing_already_uses(target):
    bundle = kg.load_bundle()
    snapshot = R.load_snapshot(REPO, deadline=X.time.monotonic() + 10)
    ours = X._routes(snapshot, R.resolve_scope(snapshot, target, None), REPO)
    expected = [r["file"] for r in routing.build_routes(target, bundle, max_items=None)["routes"]]
    hidden = S.refusals(REPO, expected)
    assert expected and [r["file"] for r in ours] == [f for f in expected if f not in hidden]


def test_same_name_symbols_are_listed_not_chosen(product):
    p = ask(product, scope="F0001", symbol="twin")
    assert p["status"] == "partial" and codes(p) == ["symbol_ambiguous"] and not p["snippets"] and len(p["symbols"]) == 2
    chosen = ask(product, scope="F0001", symbol=p["symbols"][1]["id"])
    assert chosen["status"] == "ok" and chosen["snippets"][0]["path"] == p["symbols"][1]["file"]
    assert ask(product, scope="F0001", symbol="Long.body")["symbols"][0]["name"] == "body"


def test_an_unknown_symbol_is_reported(product):
    for request in [{"symbol": "tw"}, {"symbol": "tw", "scope": "F0001"}]:
        p = ask(product, **request)
        assert p["status"] == "partial" and codes(p) == ["symbol_not_found"] and not p["symbols"]
    assert p["references"]["verdict"] == "complete"


def test_symbols_never_claim_more_than_legacy_evidence(product):
    assert {(s["evidence"], s["callsite"], s["dispatch"]) for s in ask(product, symbol="twin")["symbols"]} == {
        ("legacy_unverified", "unknown", "unknown")}


# --------------------------------------------------------------------------- limits

@pytest.mark.parametrize("request_", [
    {"scope": "F0007", "symbol": "eta"}, {"scope": "F0001", "path": "src/shared/long.py"}, {"scope": "F0001"},
    {"path": "src/shared/long.py"}, {"symbol": "twin"}, {"scope": "F0004", "symbol": "body"}, {"scope": "F9999"}])
def test_every_budget_gives_a_valid_packet_or_a_bounded_error(product, request_):
    previous = -1
    for size in [*range(1024, 6000, 311), 8192, 16384, 1048576]:
        p = ask(product, **request_, max_output_bytes=size)
        if p["status"] == "error":
            assert p["error"]["code"] == "budget_too_small" and previous == -1
            continue
        text = sum(len(s["text"]) for s in p["snippets"])
        assert p["status"] == "blocked" or text >= previous, "a larger budget never returns less source"
        previous = max(previous, text)
    assert "byte_limit" not in json.dumps(p)


@pytest.mark.parametrize("count", [1, 2, 3, 5, 8, 10000])
def test_item_limits_count_everything_and_name_the_reason(product, count):
    for request in [{"scope": "F0007", "symbol": "eta"}, {"scope": "F0001"}, {"symbol": "twin"}, {"path": "src/shared/top.py"}]:
        p = ask(product, **request, max_items=count)
        assert all(row["reason"] == "item_limit" for row in p["omitted"])
        assert bool(p["omitted"]) == (items(p) < items(ask(product, **request)))


def test_a_long_symbol_returns_whole_leading_lines_and_the_rest_can_be_read(product):
    p = ask(product, scope="F0001", symbol="body", max_output_bytes=4000)
    first = p["snippets"][0]
    rest = first["omitted_range"]
    assert p["status"] == "partial" and rest["start"] == first["range"]["end"] + 1
    assert p["omitted"] == [{"category": "snippet_lines", "count": rest["end"] - rest["start"] + 1, "reason": "byte_limit"}]
    assert f":{rest['start']}-{rest['end']}" in p["follow_ups"][0]["command"]
    text = first["text"] + ask(product, scope="F0001", path=first["path"], lines=rest, max_output_bytes=100000)["snippets"][0]["text"]
    assert text == ask(product, scope="F0001", symbol="body", max_output_bytes=100000)["snippets"][0]["text"]


def test_one_line_that_cannot_fit_is_never_cut(product):
    (product / "src/eta.py").write_text("x = '" + "é" * 9000 + "'\ny = 1\n")
    p = ask(product, scope="F0007", path="src/eta.py")
    assert codes(p) == ["line_too_long"] and not p["snippets"] and p["omitted"][0]["category"] == "snippets"


def test_mandatory_references_that_do_not_fit_block_and_name_a_limit_that_works(product):
    for request in [{"scope": "F0004"}, {"scope": "F0004", "path": "src/delta.py"}]:
        blocked = 0
        for limits in [{"max_items": 1}, *({"max_output_bytes": size} for size in range(1024, 2000, 23))]:
            p = ask(product, **request, **limits)
            if p["status"] == "error" or p["references"]["verdict"] == "complete":
                continue
            blocked += 1
            assert p["status"] == p["references"]["verdict"] == "blocked" and codes(p)[0] == "reference_budget_exceeded"
            assert p["references"]["mandatory_total"] == 2 and not p["references"]["items"] and not p["snippets"]
            assert p["omitted"][0]["category"] == "mandatory_references"
            again = ask(product, **request, **p["references"]["required_limits"])
            assert again["references"]["verdict"] == "complete" and len(again["references"]["items"]) == 2
        assert blocked > 1


def test_many_references_and_alternatives_are_never_silently_cut(product):
    shard = (product / f"{SHARDS}/features/F0007.yaml").read_text()
    for n in range(100, 140):
        (product / f"{SHARDS}/features/F0{n}.yaml").write_text(shard.replace("F0007", f"F0{n}"))
    p = ask(product, path="src/eta.py", max_items=10)
    shown = len(p["scope"]["alternatives"])
    assert shown == 10 and {"category": "scope_alternatives", "count": 41 - shown, "reason": "item_limit"} in p["omitted"]
    assert "41 feature families" in p["diagnostics"][0]["message"]


def test_identical_requests_give_identical_bytes(product):
    for request in [{"scope": "F0007", "symbol": "eta"}, {"scope": "F0001"}, {"symbol": "twin"}]:
        assert routing._encode(ask(product, **request)) == routing._encode(ask(product, **request))


# --------------------------------------------------------------------------- trust and drift

def test_a_blocked_answer_carries_no_source(product):
    (product / "planning-mds/architecture/decisions/ADR-001.md").unlink()
    p = ask(product, scope="F0007", symbol="eta")
    assert p["status"] == "blocked" and not p["snippets"] and not p["symbols"] and "return 1" not in json.dumps(p)
    assert p["omitted"] == [{"category": "snippets", "count": 1, "reason": "blocked"}]
    (product / f"{SHARDS}/features/F0001.yaml").write_text("id: [")
    for request in [{"scope": "F0007", "symbol": "eta"}, {"scope": "F0007"}, {"symbol": "eta"}, {"path": "src/eta.py"}]:
        p = ask(product, **request)
        assert p["status"] == "blocked" and codes(p) == ["authored_invalid"] and p["references"]["freshness"] == "unverified"


def test_an_edit_is_reflected_in_the_next_answer(product):
    (product / "src/eta.py").write_text("\n\ndef eta():\n    return 1\n")
    p = ask(product, scope="F0007", symbol="eta")
    assert p["status"] == "ok" and p["snippets"][0]["range"] == {"start": 3, "end": 4}


def test_a_failed_refresh_never_uses_old_lines_and_offers_a_raw_read(product):
    (product / "src/eta.py").write_text("\n\ndef eta():\n    return (\n")
    p = ask(product, scope="F0007", symbol="eta")
    assert codes(p) == ["refresh_failed", "range_untrusted"] and not p["snippets"]
    assert p["completeness"]["extraction"] == p["completeness"]["relationships"] == "stale"
    assert p["follow_ups"][0] == {"reason": "raw_range", "command": "python3 scripts/kg/explore.py --scope F0007 --path src/eta.py"}
    raw = ask(product, scope="F0007", path="src/eta.py")
    assert raw["status"] == "ok" and raw["snippets"][0]["range_trust"] == "unavailable"


def test_an_unrelated_broken_file_still_allows_a_proven_range(product):
    (product / "src/beta.py").write_text("def broken(\n")
    p = ask(product, scope="F0007", symbol="eta")
    assert p["status"] == "partial" and p["snippets"][0]["range_trust"] == "reused_proven"
    assert p["completeness"]["relationships"] == "stale" and codes(p) == ["refresh_failed"]


@pytest.mark.parametrize("times,status", [(1, "ok"), (9, "blocked")])
@pytest.mark.parametrize("target", ["src/eta.py", f"{SHARDS}/projections-meta.yaml", "planning-mds/architecture/decisions/ADR-001.md"])
def test_changes_during_a_request_are_retried_once_then_blocked(product, monkeypatch, target, times, status):
    compose, runs = X._Composer.compose, []

    def racing(self):
        packet = compose(self)
        if len(runs) < times:
            path = product / target
            path.write_text(path.read_text() + "\n")
        runs.append(1)
        return packet
    monkeypatch.setattr(X._Composer, "compose", racing)
    p = ask(product, scope="F0007", path="src/eta.py")
    assert p["status"] == status
    if status == "blocked":
        assert codes(p) == ["source_drift"] and not p["snippets"] and not p["references"]["items"]
    else:
        assert p["snippets"][0]["text"] == (product / "src/eta.py").read_text()


# --------------------------------------------------------------------------- requests, paths, receipts

@pytest.mark.parametrize("request_", [
    None, [], {}, {"contract_version": 1}, {"scope": "F0001"}, {"contract_version": 2, "scope": "F0001"},
    {"contract_version": True, "scope": "F0001"}, *({"contract_version": 1, **r} for r in [
        {"scope": "f1"}, {"scope": "F0001\n"}, {"scope": 1}, {"symbol": ""}, {"symbol": "a", "path": "b"}, {"scope": "F0001", "x": 1},
        {"scope": "F0001", "lines": {"start": 1, "end": 2}}, {"path": "a", "lines": {"start": 2, "end": 1}},
        {"path": "a", "lines": {"start": 0, "end": 1}}, {"path": "a", "lines": {"start": 1}}, {"path": "a", "lines": {"start": True, "end": 1}},
        {"scope": "F0001", "max_items": 0}, {"scope": "F0001", "max_items": 10001}, {"scope": "F0001", "max_output_bytes": 1023},
        {"scope": "F0001", "max_output_bytes": 1048577}, {"scope": "F0001", "max_items": 5.0}, {"scope": "F0001", "max_items": None}])])
def test_malformed_requests_are_refused(product, request_):
    response = X.explore(request_, root=product)
    assert response["error"]["code"] == "invalid_request"
    # JSON Schema cannot order two numbers, treats 5.0 as an integer, and Python's `$` allows a final newline.
    beyond_schema = isinstance(request_, dict) and (request_.get("max_items") == 5.0 or request_.get("scope") == "F0001\n"
                                                    or request_.get("lines") == {"start": 2, "end": 1})
    if isinstance(request_, dict) and not beyond_schema:
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.Draft202012Validator({**SCHEMA, "oneOf": [{"$ref": "#/$defs/request"}]}).validate(request_)


@pytest.mark.parametrize("path", ["../x", "/etc/passwd", ".env", ".git/config", ".kg-state/explore/current.json", "src", "src/../.env"])
def test_forbidden_paths_give_one_error(product, path):
    (product / ".env").write_text("SECRET")
    for request in [{"path": path}, {"path": path, "scope": "F0001"}]:
        response = ask(product, **request)
        assert response == {"contract_version": 1, "status": "error", "error": {"code": "path_forbidden", "message": S.FORBIDDEN}}


@pytest.mark.parametrize("content,lines,code", [
    (b"\xff", None, "not_text"), (b"", None, "range_invalid"), (b"a\n", {"start": 5, "end": 6}, "range_invalid"), (None, None, "path_not_found")])
def test_unusable_source_still_returns_the_references(product, content, lines, code):
    path = product / "src/eta.py"
    path.unlink() if content is None else path.write_bytes(content)
    p = ask(product, scope="F0007", path="src/eta.py", **({"lines": lines} if lines else {}))
    assert p["status"] == "partial" and codes(p) == [code] and p["references"]["verdict"] == "complete" and not p["snippets"]


def events(root):
    return [json.loads(line) for line in (root / ".kg-state/telemetry.jsonl").read_text().splitlines()]


def test_the_receipt_describes_the_answer_without_source_or_documents(product):
    p = ask(product, scope="F0007", symbol="eta")
    event = events(product)[-1]
    body = event["payload"]["receipt"]
    assert p["receipt"] == {"id": X.digest(body), "recorded": True} and event["payload"]["receipt_id"] == p["receipt"]["id"]
    assert body["snippets"][0]["sha256"] == p["snippets"][0]["sha256"] and body["snapshot"] == p["snapshot"]
    assert body["scope"] == p["scope"] and body["references"]["verdict"] == "complete" and event["feature_id"] == "F0007"
    text = json.dumps(event)
    assert "return 1" not in text and "BODY-SENTINEL" not in text and "def eta" not in text
    ask(product, path=".env")
    assert events(product)[-1]["payload"] == {"outcome": "refused", "diagnostic_code": "path_forbidden"}


def test_an_unwritable_receipt_is_admitted(product, tmp_path):
    (product / ".kg-state/telemetry.jsonl").unlink(missing_ok=True)
    (product / ".kg-state/telemetry.jsonl").symlink_to(tmp_path / "elsewhere")
    p = ask(product, scope="F0007")
    assert p["status"] == "ok" and p["receipt"]["recorded"] is False and not (tmp_path / "elsewhere").exists()


def test_unexpected_failures_do_not_leak_detail(product, monkeypatch):
    monkeypatch.setattr(X, "_gather", lambda *a: (_ for _ in ()).throw(RuntimeError("secret detail")))
    assert ask(product, scope="F0007")["error"] == {"code": "internal_error", "message": "exploration failed (RuntimeError)"}


def test_a_request_writes_only_local_state(product):
    snap = lambda: {p: p.read_bytes() for p in product.rglob("*") if p.is_file() and ".kg-state" not in p.parts}
    before = snap()
    for request in [{"scope": "F0007", "symbol": "eta"}, {"scope": "F0001"}, {"path": "src/eta.py"}]:
        ask(product, **request)
    assert snap() == before


def test_the_installed_schema_is_the_approved_contract():
    approved = next((REPO / "planning-mds/features").rglob("contracts/kg-explore-v1.schema.json"), None)
    if approved is None:
        pytest.skip("the approved contract exists only in nebula-agents")
    assert json.loads(approved.read_text()) == SCHEMA


# --------------------------------------------------------------------------- transports and opt-in

def cli(root, *args, cwd=None, env=None):
    done = subprocess.run([sys.executable, str(REPO / "scripts/kg/explore.py"), *args], cwd=cwd or root, capture_output=True,
                          env={**os.environ, "NEBULA_PRODUCT_ROOT": str(root), **(env or {})})
    return done.returncode, json.loads(done.stdout)


def mcp(root, *messages):
    lines = "".join(json.dumps({"jsonrpc": "2.0", "id": n, **m}) + "\n" for n, m in enumerate(messages))
    done = subprocess.run([sys.executable, str(REPO / "scripts/kg/mcp_server.py")], cwd=root, capture_output=True, text=True,
                          input=lines, env={**os.environ, "NEBULA_PRODUCT_ROOT": str(root)})
    assert done.returncode == 0, done.stderr
    return [json.loads(line)["result"] for line in done.stdout.splitlines()]


def call(**arguments):
    return {"method": "tools/call", "params": {"name": "kg_explore", "arguments": arguments}}


def test_cli_and_mcp_answer_identically(product):
    X.set_enabled(product, True)
    cases = [
        (["--scope", "F0007", "--symbol", "eta"], {"scope": "F0007", "symbol": "eta"}, 0),
        (["--scope", "F0001-S0001", "--path", "src/alpha.py:1-1"], {"scope": "F0001-S0001", "path": "src/alpha.py", "lines": {"start": 1, "end": 1}}, 0),
        (["--scope", "F0001"], {"scope": "F0001"}, 0), (["--path", "src/eta.py"], {"path": "src/eta.py"}, 0),
        (["--path", "src/shared/top.py"], {"path": "src/shared/top.py"}, 0),
        (["--scope", "F0002", "--path", "src/alpha.py"], {"scope": "F0002", "path": "src/alpha.py"}, 0),
        (["--scope", "F0004", "--max-items", "1"], {"scope": "F0004", "max_items": 1}, 3),
        (["--scope", "bad"], {"scope": "bad"}, 2), (["--path", ".env"], {"path": ".env"}, 2),
        (["--scope", "F0007", "--max-output-bytes", "1024"], {"scope": "F0007", "max_output_bytes": 1024}, None)]
    answers = mcp(product, *(call(contract_version=1, **request) for _a, request, _c in cases))
    for (arguments, _request, code), answer in zip(cases, answers):
        returned, response = cli(product, *arguments)
        assert response == json.loads(answer["content"][0]["text"])
        assert returned == (X.exit_code(response) if code is None else code)
        assert answer.get("isError", False) == (response["status"] == "error")


def test_the_tool_exists_only_while_opted_in(product):
    before = mcp(product, {"method": "tools/list"}, call(contract_version=1, scope="F0001"))
    assert "kg_explore" not in {t["name"] for t in before[0]["tools"]} and before[1]["isError"]
    assert json.loads(before[1]["content"][0]["text"])["error"]["code"] == "disabled"
    assert cli(product, "--scope", "F0001") == (2, json.loads(before[1]["content"][0]["text"]))
    assert cli(product, "--enable") == (0, {"contract_version": 1, "enabled": True})
    assert cli(product, "--status") == (0, {"contract_version": 1, "enabled": True})  # A new process sees it.
    after = mcp(product, {"method": "tools/list"})[0]["tools"]
    assert [t for t in after if t["name"] != "kg_explore"] == before[0]["tools"] and len(after) == len(before[0]["tools"]) + 1
    assert cli(product, "--disable")[1]["enabled"] is False and cli(product, "--scope", "F0001")[0] == 2
    assert [e["payload"]["enabled"] for e in events(product) if e["payload"].get("event") == "opt_in_changed"] == [True, False]


@pytest.mark.parametrize("text", ["", "{", "[]", "{}", '{"contract_version": 2, "enabled": true}', '{"contract_version": true, "enabled": true}',
                                  '{"contract_version": 1, "enabled": "true"}', '{"enabled": true}'])
def test_any_doubtful_setting_means_disabled(product, text):
    (product / X.CONFIG).write_text(text)
    assert not X.enabled(product)


def test_a_redirected_setting_means_disabled(product, tmp_path):
    (tmp_path / "config.json").write_text('{"contract_version": 1, "enabled": true}')
    (product / X.CONFIG).symlink_to(tmp_path / "config.json")
    assert not X.enabled(product)


def test_another_product_is_never_selected_by_accident(product, tmp_path):
    code, response = cli(product, "--scope", "F0011", cwd=REPO)
    assert code == 2 and response["error"]["code"] == "product_mismatch"
    code, response = cli(product, "--status", "--product-root", str(product), cwd=REPO)
    assert code == 0
    assert cli(product, "--status", "--product-root", str(tmp_path))[1]["error"]["code"] == "product_mismatch"


def test_a_product_without_shard_schemas_is_blocked_and_the_server_survives(product):
    X.set_enabled(product, True)
    shutil.rmtree(product / "planning-mds/schemas")
    answers = mcp(product, call(contract_version=1, scope="F0001"), {"method": "ping"})
    p = json.loads(answers[0]["content"][0]["text"])
    assert p["status"] == "blocked" and codes(p) == ["authored_invalid"] and answers[1] == {}


def test_product_root_selects_that_products_own_rules(product):
    schema = product / "planning-mds/schemas/kg-source/feature.schema.json"
    schema.write_text("{")
    X.set_enabled(product, True)
    for arguments in [["--product-root", str(product)], [f"--product-root={product}"]]:
        code, p = cli(product, "--scope", "F0001", *arguments, cwd=REPO, env={"NEBULA_PRODUCT_ROOT": str(REPO)})
        assert code == 3 and codes(p) == ["authored_invalid"]


def test_bad_command_lines_use_the_contract_error(product):
    for arguments in [["--max-items", "x", "--scope", "F0001"], ["--symbol", "a", "--path", "b"], ["--nope"]]:
        code, response = cli(product, *arguments)
        assert code == 2 and response["error"]["code"] == "invalid_request"


def test_existing_tools_are_unchanged():
    assert list(mcp_server.TOOLS) == ["kg_context", "kg_hint", "kg_blast", "kg_validate", "kg_workstate"]
