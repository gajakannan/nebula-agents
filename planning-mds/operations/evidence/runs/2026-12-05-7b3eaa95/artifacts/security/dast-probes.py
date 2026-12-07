#!/usr/bin/env python3
"""Independent local dynamic security probes; only temporary product fixtures mutate."""
from pathlib import Path
import contextlib, datetime, hashlib, importlib.util, io, json, os, subprocess, sys, tempfile
from types import SimpleNamespace
REPO=Path('/home/gajap/uSandbox/repos/nebula/nebula-agents')
os.environ['NEBULA_PRODUCT_ROOT']=str(REPO)
sys.path[:0]=[str(REPO/'scripts/kg'),str(REPO/'agents/scripts')]
import extraction_contract as contract
import routing,kg_common as kg,symbols,kg_generation_receipts as receipts
RESULTS=[]
def probe(name,fn):
 try:fn();RESULTS.append({'probe':name,'passed':True})
 except Exception as exc:RESULTS.append({'probe':name,'passed':False,'error_type':type(exc).__name__,'detail':str(exc)[:400]})
def reject(fn):
 try:fn()
 except (contract.ExtractionError,ValueError,OSError):return
 raise AssertionError('unsafe operation was accepted')
def fixture():
 context=tempfile.TemporaryDirectory(prefix='f0010-security-probe-');root=Path(context.name)/'repo';root.mkdir()
 return context,root

def lock_escape():
 ctx,root=fixture()
 with ctx:
  outside=root.parent/'outside';outside.mkdir();(root/'.kg-state').symlink_to(outside,target_is_directory=True)
  def attempt():
   with contract.publication_lock(root/'.kg-state'):pass
  reject(attempt);assert not list(outside.iterdir())

def lock_leaf_escape():
 ctx,root=fixture()
 with ctx:
  outside=root.parent/'outside';outside.write_text('unchanged');state=root/'.kg-state';state.mkdir();(state/'extraction.lock').symlink_to(outside)
  def attempt():
   with contract.publication_lock(state):pass
  reject(attempt);assert outside.read_text()=='unchanged'

def recovery_source_write():
 ctx,root=fixture()
 with ctx:
  outputs={root/rel:b'original' for rel in contract.TRACKED};manifest=root/contract.MANIFEST
  contract.publish_generation(outputs,manifest,root)
  victim=root/'agents/scripts/approve.py';victim.parent.mkdir(parents=True);victim.write_text('original source')
  marker=root/'.kg-state/extraction-pending.json';marker.write_text(json.dumps({next(iter(contract.TRACKED)):b'changed'.hex(),'agents/scripts/approve.py':b'injected'.hex()}))
  reject(lambda:contract.recover_generation(manifest,root));assert victim.read_text()=='original source';assert all(p.read_bytes()==b'original' for p in outputs)

def output_escape():
 ctx,root=fixture()
 with ctx:
  outside=root.parent/'outside';outside.mkdir();(root/'.kg-state').symlink_to(outside,target_is_directory=True)
  outputs={root/rel:b'original' for rel in contract.TRACKED};outputs[root/'.kg-state/symbols-cache.json']=b'{}'
  reject(lambda:contract.publish_generation(outputs,root/contract.MANIFEST,root));assert not list(outside.iterdir())

def unrelated_manifest():
 ctx,root=fixture()
 with ctx:
  p=root/contract.MANIFEST;p.parent.mkdir(parents=True);(root/'README.md').write_text('x')
  p.write_text(json.dumps({'contract_version':1,'status':'complete','outputs':{'README.md':hashlib.sha256(b'x').hexdigest()}}))
  assert contract.verify_generation(p,root)

def malformed_manifest():
 ctx,root=fixture()
 with ctx:
  p=root/contract.MANIFEST;p.parent.mkdir(parents=True)
  for doc in [[],None,{'contract_version':1,'status':'complete','outputs':17},{'contract_version':1,'status':'complete','outputs':list(contract.TRACKED)}]:
   p.write_text(json.dumps(doc));assert contract.verify_generation(p,root)

def export_alias():
 ctx,root=fixture();old=kg.REPO_ROOT;kg.REPO_ROOT=root
 try:
  with ctx:
   victim=root/'agents/scripts/approve.py';victim.parent.mkdir(parents=True);victim.write_text('original');(root/'.kg-state').mkdir();(root/'.kg-state/exports').symlink_to(victim.parent,target_is_directory=True)
   reject(lambda:routing.export(Path('.kg-state/exports/approve.py'),{'injected':True}));assert victim.read_text()=='original'
 finally:kg.REPO_ROOT=old

def export_escape():
 ctx,root=fixture();old=kg.REPO_ROOT;kg.REPO_ROOT=root
 try:
  with ctx:
   outside=root.parent/'outside';outside.mkdir();(root/'.kg-state').symlink_to(outside,target_is_directory=True)
   reject(lambda:routing.export(Path('.kg-state/exports/result.json'),{}));assert not list(outside.iterdir())
 finally:kg.REPO_ROOT=old

def source_escape():
 ctx,root=fixture();old=symbols.REPO_ROOT;oldexpand=symbols.expand_declared_pattern;symbols.REPO_ROOT=root;symbols.expand_declared_pattern=lambda _:['bound.py']
 try:
  with ctx:
   external=root.parent/'private.py';external.write_text('def OUTSIDE_PRIVATE():\n pass\n');(root/'bound.py').symlink_to(external)
   reject(lambda:symbols.resolve_files_for_binding({'declared_paths':[{'pattern':'bound.py'}]}))
 finally:symbols.REPO_ROOT=old;symbols.expand_declared_pattern=oldexpand

def stderr_privacy():
 ctx,root=fixture();oldroot=symbols.REPO_ROOT;oldcache=symbols.CACHE_DIR;symbols.REPO_ROOT=root;symbols.CACHE_DIR=root/'.kg-state'
 try:
  with ctx:
   source=root/'bound.ts';source.write_text('// intentionally empty\n')
   fake=root/'fake.py';fake.write_text("import sys,json\nfrom pathlib import Path\nf=json.loads(sys.stdin.read())\nPath(sys.argv[sys.argv.index('--receipt')+1]).write_text(json.dumps({'contract_version':1,'parsed_files':f}))\nsys.stderr.write('PRIVATE_SOURCE_BODY_MARKER'*5000)\nprint('[]')\n")
   ex=symbols.SubprocessExtractor();ex.language='typescript';ex.command=[sys.executable,str(fake)]
   err=io.StringIO()
   with contextlib.redirect_stderr(err):assert ex.extract([source],{'bound.ts':'entity:test'})==[]
   assert 'PRIVATE_SOURCE_BODY_MARKER' not in err.getvalue();assert len(err.getvalue().encode())<300
 finally:symbols.REPO_ROOT=oldroot;symbols.CACHE_DIR=oldcache

def route_bounds():
 payload={'contract_version':1,'target':'F0001','routes':[{'file':'src/'+('語'*50)+str(i),'symbols':[{'id':'x'*50,'line':1,'end_line':2}]} for i in range(100)],'source_refs':[],'omitted':{'routes':0,'symbols':0,'source_refs':0},'complete':True,'status':'complete'}
 encoded=routing.serialize_bounded(payload,max_output_bytes=1024);doc=json.loads(encoded);assert len(encoded)<=1024;assert not doc['complete'];assert any(doc['omitted'].values());assert doc['continuation']
 for value in [True,0,-1,1048577,'1024']:reject(lambda:routing.serialize_bounded(payload,max_output_bytes=value))

def portable_malformed():
 ctx,root=fixture()
 with ctx:
  p=root/'planning-mds/knowledge-graph';p.mkdir(parents=True);(p/'code-index.yaml').write_text('node_bindings: [\n  PRIVATE_BODY_MARKER: @\n')
  result=subprocess.run([sys.executable,str(REPO/'scripts/kg/portable.py'),'--product-root',str(root)],capture_output=True,text=True,env=dict(os.environ,NEBULA_PRODUCT_ROOT=str(root)))
  assert result.returncode!=0;assert 'PRIVATE_BODY_MARKER' not in result.stderr;assert len(result.stderr.encode())<=512;assert 'Traceback' not in result.stderr

def forged_compile_receipt():
 ctx,root=fixture();old=receipts.compile_fingerprint;receipts.compile_fingerprint=lambda *_:('f'*64,{'output':'a'*64})
 try:
  with ctx:
   run=root/'planning-mds/operations/evidence/runs/run';p=run/'artifacts/kg-generation-receipts.jsonl';p.parent.mkdir(parents=True);p.write_text(json.dumps({'run_id':'r','stage':'G2','operation':'kg-compile','ok':True,'fingerprint':'f'*64,'outputs':{'output':'a'*64}})+'\n')
   called=[]
   result=receipts.run_compile({'run':{'id':'kg-compile'}},root=root,run_folder=run,stage='G2',run_id='r',argv=[sys.executable,str(root/'scripts/kg/compile.py')],execute=lambda:(called.append(1) or {'ok':True,'exit_code':0}))
   assert called==[1] and not result.get('reused')
 finally:receipts.compile_fingerprint=old

def receipt_log_escape():
 ctx,root=fixture();old=receipts.compile_fingerprint;receipts.compile_fingerprint=lambda *_:('f'*64,{'output':'a'*64})
 try:
  with ctx:
   run=root/'planning-mds/operations/evidence/runs/run';run.mkdir(parents=True);external=root.parent/'victim';external.write_text('original');(run/'commands.log').symlink_to(external)
   def attempt():
    for _ in range(2):receipts.run_compile({'run':{'id':'kg-compile'}},root=root,run_folder=run,stage='G2',run_id='r',argv=[sys.executable,str(root/'scripts/kg/compile.py')],execute=lambda:{'ok':True,'exit_code':0})
   try:attempt()
   except (ValueError,OSError):pass
   assert external.read_text()=='original'
 finally:receipts.compile_fingerprint=old


def default_telemetry_escape():
 ctx,root=fixture()
 with ctx:
  outside=root.parent/'outside';outside.mkdir();victim=outside/'telemetry.jsonl';victim.write_text('original\n');(root/'.kg-state').symlink_to(outside,target_is_directory=True)
  with kg.selected_root(root):kg.emit_telemetry(None,'r','lookup',{'query_kind':'routing','outcome':'partial'})
  assert victim.read_text()=='original\n'

def mcp_routing_invalid_inputs():
 import mcp_server
 bundle={'all_nodes':{},'bindings':{},'symbols':{},'symbols_by_file':{}}
 for extra in [{'max_output_bytes':True},{'max_output_bytes':-1},{'max_items':False},{'max_items':{}},{'include':['source']}]:
  try:mcp_server.build_context({'target':'F0001','view':'routing',**extra},bundle)
  except mcp_server.McpToolError as exc:
   assert len(str(exc).encode())<300
  else:raise AssertionError('invalid MCP routing input accepted')

for name,fn in [('default-telemetry-symlink',default_telemetry_escape),('mcp-invalid-routing-inputs',mcp_routing_invalid_inputs),('lock-directory-symlink',lock_escape),('lock-leaf-symlink',lock_leaf_escape),('recovery-full-record-validation',recovery_source_write),('publication-output-symlink',output_escape),('manifest-expected-output-set',unrelated_manifest),('malformed-completion-records',malformed_manifest),('export-inside-root-alias',export_alias),('export-outside-root-alias',export_escape),('bound-source-symlink',source_escape),('stderr-source-privacy',stderr_privacy),('utf8-budget-and-invalid-budgets',route_bounds),('portable-malformed-yaml-privacy',portable_malformed),('forged-disk-compile-receipt',forged_compile_receipt),('receipt-command-log-symlink',receipt_log_escape)]:probe(name,fn)
print(json.dumps({'scope':'local CLI/helper dynamic attack probes; no HTTP application in scope','created':datetime.datetime.now(datetime.timezone.utc).isoformat(),'passed':sum(x['passed'] for x in RESULTS),'failed':sum(not x['passed'] for x in RESULTS),'results':RESULTS},indent=2))
raise SystemExit(1 if any(not x['passed'] for x in RESULTS) else 0)
