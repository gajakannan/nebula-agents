"""Run the frozen S0001 offline cases and task selectors through the real explore.py CLI on pinned clones.

Usage: score_explore.py <nebula-agents checkout> <directory holding the repositories> <empty work directory>
"""
from concurrent.futures import ThreadPoolExecutor
import hashlib, json, re, shutil, subprocess, sys, time
from pathlib import Path
tool, repos, work = (Path(a).resolve() for a in sys.argv[1:4])
here = Path(__file__).resolve().parent.parent / "s0001"
tasks = json.loads((here / "tasks.json").read_text()); key = json.loads((here / "answer-key.json").read_text())
def clone(repo, name, revision):
    out = work / name
    subprocess.run(["git", "clone", "-q", "--no-hardlinks", "--no-checkout", str(repos / repo), str(out)], check=True)
    subprocess.run(["git", "-C", str(out), "checkout", "-q", revision], check=True)
    for d in ("ts-symbols/node_modules", "csharp-symbols/bin", "csharp-symbols/obj"):  # ignored toolchain output
        if (repos / repo / "scripts/kg" / d).exists(): shutil.copytree(repos / repo / "scripts/kg" / d, out / "scripts/kg" / d, symlinks=True)
    cli(out, "--enable"); return out
def cli(root, *args):
    t = time.monotonic()
    done = subprocess.run([sys.executable, str(tool / "scripts/kg/explore.py"), "--product-root", str(root), *args], cwd=work, capture_output=True, text=True)
    p = json.loads(done.stdout); p["_seconds"], p["_bytes"] = round(time.monotonic() - t, 2), len(done.stdout.encode()) - 1; return p
short = lambda rows: sorted("ADR-" + re.match(r"adr:0*(\d+)", r["id"]).group(1).zfill(3) for r in rows)
refs = lambda p: (short(p["references"]["items"]), short(p["related_decisions"]))
def exact(p, src, root):
    data = (root / src["path"]).read_bytes()
    text = "".join(data.decode().splitlines(True)[src["line"] - 1:src["end_line"]])
    return hashlib.sha256(data).hexdigest() == src["file_sha256"] and any(
        s["path"] == src["path"] and s["text"] == text and s["range"] == {"start": src["line"], "end": src["end_line"]} for s in p["snippets"])
def row(name, p, ok, **more):
    return {"case": name, "status": p["status"], "seconds": p["_seconds"], "bytes": p["_bytes"], "pass": bool(ok), **more}
def agents():
    pin = tasks["snapshots"]["nebula-agents"]; root = clone("nebula-agents", "agents", pin); out = []; case = key["cases"]
    p = cli(root, "--scope", "F0010", "--symbol", "verify_generation")
    out.append(row("exact-symbol", p, p["status"] == "ok" and exact(p, case["exact-symbol"]["sources"][0], root) and refs(p)[0] == ["ADR-010"], cold=True))
    p = cli(root, "--scope", "F0011"); out.append(row("f0011-to-adr-010", p, refs(p)[0] == ["ADR-010", "ADR-011"]))
    a = clone("nebula-agents", "phase-a", "de2a58d"); p = cli(a, "--scope", "F0011")
    out.append(row("f0011-to-adr-010 (excluded, Phase A)", p, refs(p)[0] == ["ADR-010"] and p["references"]["verdict"] == "complete"))
    src = case["unbound-source"]["sources"][0]; p = cli(root, "--path", f"{src['path']}:{src['line']}-{src['end_line']}")
    out.append(row("unbound-source", p, p["scope"]["resolution"] == "unmapped" and p["references"]["verdict"] == "incomplete" and exact(p, src, root)))
    src = case["shared-source"]["sources"][0]; p = cli(root, "--path", f"{src['path']}:{src['line']}-{src['end_line']}")
    out.append(row("shared-source", p, p["scope"]["alternatives"] == ["F0006", "F0010", "F0011"] and p["references"]["verdict"] == "incomplete" and exact(p, src, root)))
    for t in tasks["tasks"]:
        if t["repository"] == "nebula-agents": out += task(t, root)
    src = case["source-drift"]["sources"][0]; f = root / src["path"]; lines = f.read_text().splitlines(True)
    f.write_text("".join([*lines[:src["line"] - 1], "\n", "\n", *lines[src["line"] - 1:]]))
    p = cli(root, "--scope", "F0010", "--symbol", "is_test_path")
    out.append(row("source-drift", p, [s["range"] for s in p["snippets"]] == [{"start": src["line"] + 2, "end": src["end_line"] + 2}] and p["snippets"][0]["text"].startswith("def is_test_path"), cold=True))
    f = root / "planning-mds/kg-source/features/F0010.yaml"; s = f.read_text(); old = "governed_by:\n- adr:010-kg-reliability-and-bounded-retrieval\n"; assert old in s
    f.write_text(s.replace(old, old + "- adr:011-governed-source-backed-exploration\n", 1))
    p = cli(root, "--scope", "F0010"); out.append(row("reference-drift", p, refs(p)[0] == ["ADR-010", "ADR-011"])); return out
def crm():
    root = clone("nebula-insurance-crm", "crm", tasks["snapshots"]["nebula-insurance-crm"]); case = key["cases"]["legacy-dispatch"]
    p = cli(root, "--symbol", case["request"]["symbol"]); s = p["symbols"]
    out = [row("legacy-dispatch", p, len(s) == 1 and s[0]["file"] == case["sources"][0]["path"] and (s[0]["evidence"], s[0]["callsite"], s[0]["dispatch"]) == ("legacy_unverified", "unknown", "unknown")
               and p["completeness"]["traversal"] == "not_performed" and exact(p, case["sources"][0], root), cold=True)]
    p = cli(root, "--scope", "F0038-S0005")
    via = {r["via"] for i in p["references"]["items"] if "028" in i["id"] for r in i["reasons"]}
    out.append(row("consumer-rationale", p, refs(p) == (["ADR-027", "ADR-028"], ["ADR-020"]) and {"feature:F0038", "story:F0038-S0005", "capability:neuron-outreach-drafter"} <= via))
    for t in tasks["tasks"]:
        if t["repository"] == "nebula-insurance-crm": out += task(t, root)
    return out
def task(t, root):
    k = key["tasks"][t["id"]]; out = []; scope = ["--scope", t["scope"]] if t.get("scope") else []
    if t["cohort"] == "feature-first":
        p = cli(root, *scope); names = [r["file"] for r in p["routes"]]
        wide = [r["file"] for r in cli(root, *scope, "--max-items", "10000", "--max-output-bytes", "1048576")["routes"]]
        want = [s["path"] for s in k["sources"]]
        out.append(row(f"{t['id']} routes", p, refs(p) == (k["mandatory_references"], k["related_decisions"]),
                       # Informational: the order is F0010's, and the answer key makes no claim about routes.
                       route_positions={w: wide.index(w) + 1 if w in wide else None for w in want}, routed=len(wide),
                       in_default_packet=[w for w in want if w in names]))
    for s in k["sources"]:
        p = cli(root, *scope, "--path", f"{s['path']}:{s['line']}-{s['end_line']}")
        # A file can belong to concepts outside the scope: that may add related decisions, never mandatory ones,
        # and a file wholly outside the scope must say so instead of claiming a complete answer.
        extra = sorted(set(refs(p)[1]) - set(k["related_decisions"]))
        outside = k["mandatory_references"] is None or p["scope"]["resolution"] == "mismatch"
        good = p["references"]["verdict"] == "incomplete" if outside else refs(p)[0] == k["mandatory_references"] and set(k["related_decisions"]) <= set(refs(p)[1])
        out.append(row(f"{t['id']} {s['symbol']} by path", p, good and exact(p, s, root), scope=p["scope"]["resolution"], extra_related=extra))
        q = cli(root, *scope, "--symbol", s["symbol"])
        found = exact(q, s, root) or any(d["code"] == "symbol_ambiguous" for d in q["diagnostics"])
        out.append(row(f"{t['id']} {s['symbol']} by name", q, found, outcome="exact" if exact(q, s, root) else [d["code"] for d in q["diagnostics"]]))
    return out
with ThreadPoolExecutor(2) as pool: rows = [r for f in [pool.submit(agents), pool.submit(crm)] for r in f.result()]
warm = [r["seconds"] for r in rows if not r.get("cold")]
print(json.dumps({"passed": sum(r["pass"] for r in rows), "total": len(rows), "slowest_warm_seconds": max(warm), "slowest_cold_seconds": max(r["seconds"] for r in rows if r.get("cold")), "largest_packet_bytes": max(r["bytes"] for r in rows), "cases": rows}, indent=1))
sys.exit(not all(r["pass"] for r in rows))
