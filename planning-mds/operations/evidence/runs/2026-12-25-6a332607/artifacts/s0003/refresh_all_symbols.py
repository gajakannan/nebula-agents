"""Refresh one repository in a scratch clone, then resolve every indexed symbol against the bytes on disk.

Usage: refresh_all_symbols.py <repository name> <empty work directory> <nebula-agents checkout> <directory holding the repositories>
"""
import sys,time,subprocess,json,shutil
from pathlib import Path
tool=Path(sys.argv[3]).resolve()/"scripts/kg"; sys.path.insert(0,str(tool))
import extraction_contract as ec, index_cache as I, references as R, source_snippets as S
name=sys.argv[1]; src=Path(sys.argv[4]).resolve()/name; root=Path(sys.argv[2])/name
subprocess.run(["git","clone","-q","--no-hardlinks",str(src),str(root)],check=True)
# extractor dependencies are ignored build output, copied so the scratch clone can extract
for d in ["ts-symbols/node_modules","csharp-symbols/bin","csharp-symbols/obj"]:
    if (src/"scripts/kg"/d).exists(): shutil.copytree(src/"scripts/kg"/d,root/"scripts/kg"/d,symlinks=True)
out={"repo":name}
def timed(k,f):
    t=time.monotonic(); r=f(); out[k]=round(time.monotonic()-t,2); return r
snap=lambda: R.load_snapshot(root,deadline=time.monotonic()+30)
e=timed("check_s",lambda: ec.verify_extraction_inputs(root/ec.MANIFEST,root)); out["check"]=[len(e),e[:2]]
r=timed("first_s",lambda: I.current_generation(root,snap())); out["first"]=[r.status,r.problem and r.problem.code]
r=timed("warm_s",lambda: I.current_generation(root,snap())); out["warm"]=r.status
if r.generation:
    bad=0; n=0; cache={}
    for s in r.generation.symbols.values():
        f=cache.get(s["file"])
        if f is None:
            try: f=cache[s["file"]]=S.load_source(root,s["file"])
            except S.SourceProblem as x: f=cache[s["file"]]=x.code
        n+=1
        if isinstance(f,str): bad+=1; out.setdefault("unreadable",{}).setdefault(f,set()).add(s["file"]); continue
        try: I.symbol_range(r,None,s,f,root)
        except S.SourceProblem as x: bad+=1; out.setdefault("badrange",[]).append((s["id"],s["line"],s["end_line"],len(f.lines)))
    out["symbols"]=n; out["unserved"]=bad; out["unreadable"]={k:sorted(v)[:4] for k,v in out.get("unreadable",{}).items()}; out["badrange"]=out.get("badrange",[])[:4]
print(json.dumps(out)); shutil.rmtree(root)
