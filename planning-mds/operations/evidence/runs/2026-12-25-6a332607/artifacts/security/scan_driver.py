"""Run the four scan classes in parallel over every file changed since main.

Usage: scan_driver.py <scanner bin directory> <new work directory>
Run from the nebula-agents checkout. Results are written beside this script.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

tools, work, out, root = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(__file__).resolve().parent, Path.cwd()
(work / "audit").mkdir(parents=True)
(work / "dast").mkdir()


def git(*arguments):
    return subprocess.run(["git", *arguments], check=True, capture_output=True, text=True).stdout.split("\0")


changed = sorted({p for p in git("diff", "--name-only", "-z", "--diff-filter=d", "main")
                  + git("ls-files", "-z", "--others", "--exclude-standard") if p})
own = out.relative_to(root).as_posix()
changed = [p for p in changed if not p.startswith(own)]
source = [p for p in changed if p.endswith(".py") and p.startswith(("scripts/", "agents/")) and "/tests/" not in p]
for name in ("package.json", "pnpm-lock.yaml", "pnpm-workspace.yaml"):
    if (root / "scripts/kg/ts-symbols" / name).is_file():
        shutil.copy2(root / "scripts/kg/ts-symbols" / name, work / "audit" / name)

commands = {
    "sast": ([tools / "bandit", "-q", "-f", "json", "--exit-zero", *source], root),
    "secrets": ([tools / "detect-secrets", "scan", "--all-files", "--no-verify", *changed], root),
    "dependency-python": ([tools / "pip-audit", "-r", root / "agents/scripts/requirements.txt",
                           "--format", "json", "--timeout", "15"], work),
    "dependency-pnpm": (["pnpm", "audit", "--json"], work / "audit"),
    "dast": ([sys.executable, "-B", out / "dast_probes.py", root, work / "dast"], root),
}
running = {}
for name, (argv, cwd) in commands.items():
    streams = [open(out / f"{name}.{kind}", "w") for kind in ("json", "stderr")]
    running[name] = subprocess.Popen([str(a) for a in argv], cwd=cwd, stdout=streams[0], stderr=streams[1])
exits = {name: process.wait(timeout=300) for name, process in running.items()}
(out / "scan-summary.json").write_text(json.dumps(
    {"exit_codes": exits, "sast_files": source, "secrets_files": len(changed)}, indent=1) + "\n")
print(exits)
