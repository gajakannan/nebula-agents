"""Score reference discovery against the frozen S0001 answer key on pinned exports of the real repositories.

Usage: score_references.py <nebula-agents checkout> <directory holding the repositories> <empty work directory>
"""
import json, re, subprocess, sys, time
from pathlib import Path
tool, repos, work = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
sys.path.insert(0, str(tool / "scripts/kg"))
import references as R
here = Path(__file__).resolve().parent.parent / "s0001"
tasks = json.loads((here / "tasks.json").read_text()); key = json.loads((here / "answer-key.json").read_text())["tasks"]
def export(repo, revision, name):
    out = work / name; out.mkdir()
    data = subprocess.run(["git", "-C", str(repos / repo), "archive", revision, "planning-mds/kg-source", "planning-mds/architecture"], check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", str(out)], input=data, check=True); subprocess.run(["git", "init", "-q", str(out)], check=True); return out
roots = {n: export(n, tasks["snapshots"][n], n) for n in ("nebula-agents", "nebula-insurance-crm")}
short = lambda items: sorted({"ADR-" + re.match(r"adr:0*(\d+)", i["id"]).group(1).zfill(3) for i in items})
rows = []
def case(name, root, scope, path, mandatory, related=None, verdict="complete", resolution="resolved"):
    t = time.monotonic(); _, sc, res = R.discover(root, scope, path); took = time.monotonic() - t
    ok = res.verdict == verdict and sc.resolution == resolution and short(res.mandatory) == (mandatory or []) and (related is None or short(res.related) == related)
    rows.append({"case": name, "verdict": res.verdict, "resolution": sc.resolution, "mandatory": short(res.mandatory), "related": short(res.related), "seconds": round(took, 3), "pass": ok})
sources = {"KS-1": "scripts/kg/extraction_contract.py", "KS-2": "scripts/kg/routing.py", "KS-3": "scripts/kg/routing.py"}
for t in tasks["tasks"]:
    k = key[t["id"]]; amb = k["mandatory_references"] is None
    case(t["id"], roots[t["repository"]], t["scope"], sources.get(t["id"]), k["mandatory_references"], k["related_decisions"], *(("incomplete", "ambiguous") if amb else ()))
a = roots["nebula-agents"]
case("f0011-to-adr-010", a, "F0011", None, ["ADR-010", "ADR-011"])
case("f0011-to-adr-010 (excluded, Phase A)", export("nebula-agents", "de2a58d", "phase-a"), "F0011", None, ["ADR-010"])
case("consumer-rationale", roots["nebula-insurance-crm"], "F0038-S0005", None, ["ADR-027", "ADR-028"], ["ADR-020"])
case("unbound-source", a, None, "agents/scripts/init-run.py", [], [], "incomplete", "unmapped")
case("shared-source", a, None, "scripts/kg/routing.py", [], [], "incomplete", "ambiguous")
drift = export("nebula-agents", tasks["snapshots"]["nebula-agents"], "drift"); p = drift / "planning-mds/kg-source/features/F0010.yaml"
s = p.read_text(); old = "governed_by:\n- adr:010-kg-reliability-and-bounded-retrieval\n"; assert old in s
p.write_text(s.replace(old, old + "- adr:011-governed-source-backed-exploration\n", 1))
case("reference-drift", drift, "F0010", None, ["ADR-010", "ADR-011"])
v = [r["verdict"] for r in rows]
print(json.dumps({"passed": sum(r["pass"] for r in rows), "total": len(rows), "verdicts": {k: v.count(k) for k in ("complete", "none_recorded", "incomplete", "blocked")}, "cases": rows}, indent=1))
sys.exit(not all(r["pass"] for r in rows))
