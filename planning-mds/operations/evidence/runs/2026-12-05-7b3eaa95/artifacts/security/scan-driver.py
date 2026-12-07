from pathlib import Path
import subprocess,json,datetime,hashlib,os
root=Path('/home/gajap/uSandbox/repos/nebula/nebula-agents')
out=root/'planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/artifacts/security'
out.mkdir(parents=True,exist_ok=True)
env=dict(os.environ,NEBULA_PRODUCT_ROOT=str(root),PYTHONDONTWRITEBYTECODE='1')
changed=set(subprocess.check_output(['git','diff','--name-only','-z'],cwd=root).decode().split('\0'))
changed.update(subprocess.check_output(['git','ls-files','--others','--exclude-standard','-z'],cwd=root).decode().split('\0'))
files=sorted(p for p in changed if p and (root/p).is_file() and not p.startswith('planning-mds/operations/evidence/'))
source=[p for p in files if p.endswith('.py') and '/tests/' not in p]
(out/'scope.json').write_text(json.dumps({'created':datetime.datetime.now(datetime.timezone.utc).isoformat(),'root':str(root),'excluded':['planning-mds/operations/evidence/** (generated/evidence archives)'],'changed_files':{p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files},'sast_files':source},indent=2)+'\n')
records=[]
def run(kind,argv,timeout=180):
 started=datetime.datetime.now(datetime.timezone.utc).isoformat()
 try:
  r=subprocess.run(argv,cwd=root,env=env,text=True,capture_output=True,timeout=timeout)
  stdout,stderr,rc=r.stdout,r.stderr,r.returncode
 except subprocess.TimeoutExpired as e:
  stdout=e.stdout or '';stderr=e.stderr or '';rc=124
  if isinstance(stdout,bytes):stdout=stdout.decode(errors='replace')
  if isinstance(stderr,bytes):stderr=stderr.decode(errors='replace')
 (out/(kind+'.stdout')).write_text(stdout)
 (out/(kind+'.stderr')).write_text(stderr)
 record={'class':kind,'started':started,'argv':argv,'exit_code':rc,'stdout':kind+'.stdout','stderr':kind+'.stderr'}
 records.append(record)
 (out/'scan-commands.json').write_text(json.dumps(records,indent=2)+'\n')
 print(kind,rc,flush=True)
run('sast',['/tmp/f0010-security-venv/bin/bandit','-f','json','--exit-zero',*source])
run('secrets',['/tmp/f0010-security-venv/bin/detect-secrets','scan','--all-files','--no-verify',*files])
