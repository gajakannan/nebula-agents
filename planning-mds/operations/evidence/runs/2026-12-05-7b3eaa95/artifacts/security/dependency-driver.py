from pathlib import Path
import subprocess,json,datetime,os,tempfile,shutil
root=Path('/home/gajap/uSandbox/repos/nebula/nebula-agents')
out=root/'planning-mds/operations/evidence/runs/2026-12-05-7b3eaa95/artifacts/security'
env=dict(os.environ,NEBULA_PRODUCT_ROOT=str(root),DOTNET_CLI_HOME='/tmp/f0010-dotnet-home',DOTNET_CLI_TELEMETRY_OPTOUT='1',DOTNET_SKIP_FIRST_TIME_EXPERIENCE='1',NUGET_PACKAGES='/tmp/f0010-nuget')
records=[]
def run(kind,argv,cwd,timeout=180):
 started=datetime.datetime.now(datetime.timezone.utc).isoformat()
 try:
  r=subprocess.run(argv,cwd=cwd,env=env,text=True,capture_output=True,timeout=timeout)
  stdout,stderr,rc=r.stdout,r.stderr,r.returncode
 except subprocess.TimeoutExpired as e:
  stdout=e.stdout or '';stderr=e.stderr or '';rc=124
  if isinstance(stdout,bytes):stdout=stdout.decode(errors='replace')
  if isinstance(stderr,bytes):stderr=stderr.decode(errors='replace')
 (out/(kind+'.stdout')).write_text(stdout);(out/(kind+'.stderr')).write_text(stderr)
 records.append({'class':kind,'started':started,'argv':argv,'cwd':str(cwd),'exit_code':rc,'stdout':kind+'.stdout','stderr':kind+'.stderr'})
 (out/'dependency-extra-commands.json').write_text(json.dumps(records,indent=2)+'\n')
 print(kind,rc,flush=True)
 return rc
with tempfile.TemporaryDirectory(prefix='f0010-audit-') as folder:
 tmp=Path(folder)
 for name in ['package.json','pnpm-lock.yaml','pnpm-workspace.yaml']:shutil.copyfile(root/'scripts/kg/ts-symbols'/name,tmp/name)
 run('dependency-pnpm',['pnpm','audit','--json'],tmp)
 run('dependency-node-engines',['npm','view','minimatch@11.0.8','engines','--json'],tmp)
 shutil.copyfile(root/'scripts/kg/csharp-symbols/CSharpSymbols.csproj',tmp/'CSharpSymbols.csproj')
 run('dependency-python-complete',['/tmp/f0010-security-venv/bin/pip-audit','-r',str(root/'agents/scripts/requirements.txt'),'--format','json','--timeout','15'],root)
 if run('dependency-dotnet-restore',['dotnet','restore',str(tmp/'CSharpSymbols.csproj')],tmp)==0:
  run('dependency-dotnet-inventory',['dotnet','list',str(tmp/'CSharpSymbols.csproj'),'package','--include-transitive','--format','json','--no-restore'],tmp)
  run('dependency-dotnet-complete',['dotnet','list',str(tmp/'CSharpSymbols.csproj'),'package','--vulnerable','--include-transitive','--format','json','--no-restore'],tmp)
