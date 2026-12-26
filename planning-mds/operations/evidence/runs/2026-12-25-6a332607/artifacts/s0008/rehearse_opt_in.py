"""Rehearse enable, reload, use, disable and rollback in a scratch clone of the current working tree.

Usage: rehearse_opt_in.py <nebula-agents checkout> <empty work directory>
"""
import json, shutil, subprocess, sys
from pathlib import Path
src, root = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve() / "clone"
git = lambda *a: subprocess.run(["git", "-C", str(root), *a], check=True, capture_output=True, text=True).stdout
subprocess.run(["git", "clone", "-q", "--no-hardlinks", str(src), str(root)], check=True)
listed = subprocess.run(["git", "-C", str(src), "ls-files", "-z", "-m", "-o", "--exclude-standard"], check=True, capture_output=True, text=True).stdout
for rel in filter(None, listed.split("\0")):
    if (src / rel).is_file(): (root / rel).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src / rel, root / rel)
before = git("status", "--porcelain", "-uall")
def cli(*a):
    d = subprocess.run([sys.executable, "-B", "scripts/kg/explore.py", "--product-root", str(root), *a], cwd=root, capture_output=True, text=True); return d.returncode, json.loads(d.stdout)
def server():
    """A fresh MCP process, as after a restart."""
    ask = [{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "kg_explore", "arguments": {"contract_version": 1, "scope": "F0011", "symbol": "kg_explore_missing"}}}]
    import os
    d = subprocess.run([sys.executable, "-B", "scripts/kg/mcp_server.py"], cwd=root, input="".join(json.dumps(m) + "\n" for m in ask), capture_output=True, text=True, env={**os.environ, "NEBULA_PRODUCT_ROOT": str(root)})
    tools, call = [json.loads(x)["result"] for x in d.stdout.splitlines()]
    return [t["name"] for t in tools["tools"]], json.loads(call["content"][0]["text"])
steps = []; note = lambda name, ok, detail: steps.append({"step": name, "pass": bool(ok), "detail": detail})
code, r = cli("--status"); note("off by default", code == 0 and r["enabled"] is False, r)
names, r = server(); base = names; note("tool absent and call refused before opt-in", "kg_explore" not in names and r["error"]["code"] == "disabled", names)
code, r = cli("--enable"); note("enable", code == 0 and r["enabled"], r)
code, r = cli("--status"); note("setting survives a new process", r["enabled"], r)
names, r = server(); note("tool present after server restart", names == [*base, "kg_explore"] and r["status"] in ("ok", "partial"), names)
code, r = cli("--scope", "F0011-S0004", "--path", "scripts/kg/explore.py:1-5"); note("one scoped request", code == 0 and r["references"]["verdict"] == "complete" and len(r["snippets"]) == 1, r["status"])
code, r = cli("--disable"); note("disable", code == 0 and not r["enabled"], r)
names, r = server(); note("tool absent after disable and restart", names == base and r["error"]["code"] == "disabled", names)
d = subprocess.run([sys.executable, "-B", "scripts/kg/lookup.py", "F0010", "--view", "routing"], cwd=root, capture_output=True, text=True, env={**__import__("os").environ, "NEBULA_PRODUCT_ROOT": str(root)}); note("existing retrieval still works", d.returncode == 0 and json.loads(d.stdout)["routes"], d.returncode)
shutil.rmtree(root / ".kg-state/explore"); code, r = cli("--status"); note("rollback by deleting local state", r["enabled"] is False, r)
note("no tracked or authored file changed", git("status", "--porcelain", "-uall") == before, "git status is identical before and after")
events = [json.loads(x)["payload"] for x in (root / ".kg-state/telemetry.jsonl").read_text().splitlines()]
note("both setting changes are in the audit log", [e["enabled"] for e in events if e.get("event") == "opt_in_changed"] == [True, False], "telemetry.jsonl")
print(json.dumps({"passed": sum(s["pass"] for s in steps), "total": len(steps), "steps": steps}, indent=1)); sys.exit(not all(s["pass"] for s in steps))
