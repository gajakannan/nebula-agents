"""Attack the real kg_explore CLI and MCP processes in a scratch clone of the current working tree.

Usage: dast_probes.py <nebula-agents checkout> <empty work directory>
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

src, work = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
root = work / "clone"
subprocess.run(["git", "clone", "-q", "--no-hardlinks", str(src), str(root)], check=True)
listed = subprocess.run(["git", "-C", str(src), "ls-files", "-z", "-m", "-o", "--exclude-standard"],
                        check=True, capture_output=True, text=True).stdout
for rel in filter(None, listed.split("\0")):
    if (src / rel).is_file():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / rel, root / rel)

CANARY = "CANARY-7f3a91"
env = {**os.environ, "NEBULA_PRODUCT_ROOT": str(root)}
results = []


def cli(*arguments):
    done = subprocess.run([sys.executable, "-B", "scripts/kg/explore.py", "--product-root", str(root), *arguments],
                          cwd=root, capture_output=True, text=True, timeout=90)
    return done.returncode, done.stdout + done.stderr


def mcp(*lines):
    done = subprocess.run([sys.executable, "-B", "scripts/kg/mcp_server.py"], cwd=root,
                          input="".join(line + "\n" for line in lines),
                          capture_output=True, text=True, env=env, timeout=90)
    return done.returncode, done.stdout + done.stderr


def call(number, arguments):
    return json.dumps({"jsonrpc": "2.0", "id": number, "method": "tools/call",
                       "params": {"name": "kg_explore", "arguments": arguments}})


def probe(name, ok, detail=""):
    results.append({"probe": name, "passed": bool(ok), "detail": "" if ok else str(detail)[-240:]})


def refused(name, *arguments):
    code, text = cli(*arguments)
    probe(name, code != 0 and CANARY not in text and "Traceback" not in text, (code, text))


def withheld(name, *arguments):
    """A partial answer is allowed for a name that does not exist, but never with source text."""
    code, text = cli(*arguments)
    probe(name, CANARY not in text and "Traceback" not in text and '"snippets":[' in text and '"snippets":[]' in text,
          (code, text))


code, text = cli("--path", "README.md:1-2")
probe("disabled by default", code != 0 and "disabled" in text, text)
code, text = cli("--enable")
probe("enable works in the clone", code == 0, text)

(work / "outside.txt").write_text(CANARY + "\n")
(root / "scripts/leak.py").symlink_to(work / "outside.txt")
(root / "linked").symlink_to(work)
for rel in (".env", "scripts/id_rsa", "scripts/server.pem", "scripts/.env.local", ".git/canary"):
    (root / rel).write_text(CANARY + "\n")
(root / ".agentignore").write_text("scripts/hidden.py\n")
(root / "scripts/hidden.py").write_text(f"# {CANARY}\n")

for name, path in {
    "parent traversal": "../outside.txt",
    "nested traversal": "scripts/../../outside.txt",
    "absolute path": str(work / "outside.txt"),
    "file symlink": "scripts/leak.py",
    "directory symlink": "linked/outside.txt",
    "git internals": ".git/canary",
    "dotenv": ".env",
    "dotenv variant": "scripts/.env.local",
    "private key": "scripts/id_rsa",
    "pem file": "scripts/server.pem",
    "agentignored file": "scripts/hidden.py",
    "backslash traversal": "..\\outside.txt",
}.items():
    refused(name, f"--path={path}")
withheld("option-like path", "--path=--output=x")
withheld("git pathspec magic", "--path=:(glob)**")

marker = work / "injected"
withheld("shell text in symbol", f"--symbol=x; touch {marker}")
refused("substitution in scope", f"--scope=$(touch {marker})")
probe("no injected command ran", not marker.exists())

code, text = mcp("not json", "[]", "null", '{"jsonrpc":"2.0","id":1}', call(2, []),
                 call(3, {"contract_version": 1, "path": {"a": 1}}),
                 call(4, {"contract_version": 1, "path": "../outside.txt"}),
                 call(5, {"contract_version": 1, "unknown": 1}),
                 call(6, {"contract_version": 1, "symbol": "a" * 1_000_000}),
                 '{"jsonrpc":"2.0","id":8,"method":"tools/call","params":[1]}', "[" * 200_000,
                 '{"jsonrpc":"2.0","id":9,"method":"\\ud800"}',
                 call(10, {"contract_version": 1, "symbol": "\ud800"}), call(11, {"contract_version": 1, "path": "a\u0000b"}),
                 json.dumps({"jsonrpc": "2.0", "id": 7, "method": "tools/list"}))
probe("server survives malformed input", '"id": 7' in text or '"id":7' in text, text)
probe("malformed input leaks nothing",
      CANARY not in text and "Traceback" not in text and len(text) < 100_000, (len(text), text))

log = root / ".kg-state/telemetry.jsonl"
probe("no canary in the audit log", log.exists() and CANARY not in log.read_text())

(root / ".kg-state/explore").rename(work / "old-state")
away = work / "away"
away.mkdir()
(root / ".kg-state/explore").symlink_to(away)
code, text = cli("--enable")
probe("symlinked state folder is not written through",
      not any(away.iterdir()) and "Traceback" not in text, (code, text, list(away.iterdir())))

failed = sum(not r["passed"] for r in results)
print(json.dumps({"scope": "local CLI and stdio MCP; no HTTP service in scope",
                  "passed": len(results) - failed, "failed": failed, "results": results}, indent=1))
sys.exit(failed > 0)
