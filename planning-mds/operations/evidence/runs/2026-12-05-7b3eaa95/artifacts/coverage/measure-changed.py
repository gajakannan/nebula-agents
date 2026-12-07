"""Measure every changed production Python statement; missing files count uncovered."""
import argparse, json, re, subprocess
from pathlib import Path
from coverage.parser import PythonParser
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--coverage',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--base',required=True);a=p.parse_args();root=a.root.resolve();data=json.loads(a.coverage.read_text())
def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True)
paths=sorted(set(git('diff','--name-only',a.base).splitlines()+git('ls-files','--others','--exclude-standard').splitlines()));rows=[]
for rel in paths:
 if not rel.endswith('.py') or '/tests/' in rel or Path(rel).parts[0] not in {'agents','scripts'} or not (root/rel).is_file():continue
 diff=git('diff','--unified=0',a.base,'--',rel);changed=set()
 if git('ls-files','--',rel).strip():
  for m in re.finditer(r'(?m)^@@ -[^ ]+ \+(\d+)(?:,(\d+))? @@',diff):changed.update(range(int(m[1]),int(m[1])+int(m[2] or 1)))
 else:changed=set(range(1,len((root/rel).read_text().splitlines())+1))
 info=data['files'].get(rel)
 if info is None:
  parser=PythonParser(filename=str(root/rel));parser.parse_source();executed=set();statements=set(parser.statements)&changed
 else:executed=set(info['executed_lines']);statements=(executed|set(info['missing_lines']))&changed
 if statements:rows.append({'file':rel,'covered':len(statements&executed),'statements':len(statements),'missing_lines':sorted(statements-executed),'collected':info is not None})
c=sum(r['covered'] for r in rows);n=sum(r['statements'] for r in rows);result={'base_ref':git('rev-parse','--verify',a.base+'^{commit}').strip(),'method':'changed executable production Python statements; tests excluded; every changed file included, absent coverage counts uncovered','coverage_artifact':str(a.coverage),'covered':c,'statements':n,'percent':100*c/n if n else None,'floor':80,'passed':n>0 and 100*c/n>=80,'files':rows};a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='files'}));raise SystemExit(0 if result['passed'] else 1)
