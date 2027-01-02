import pathlib,subprocess,sys,json,datetime,os,hashlib
from xml.etree import ElementTree as ET
q,m,d,r=map(pathlib.Path,sys.argv[1:]);log=q/'branch-local-gate-footer-queue.jsonl';expected=3037;mainhead='463816b415a60c3a1927723cf380c35e670fac49';base_main='9cf521312e8ada73950d803830cd06c57c3efef4';base_dev='7682a0750f50411bcecc5113fd640ecc5f7cc160';base_research='16cac0a0854908a480d8dbd500c8349f6002dc97';commits=['d5a16b078eb85cb21cf99ac7d7a68476adc10efc',mainhead];scopes={commits[0]:{'docs/08-roadmap/HOM002-NATIVE-SYNAPTIC-SCALING-128-20270102.md','src/research/hom2_scaling_plan.py','src/research/hom2_scaling_runner.py','tests/test_hom2_scaling.py'},commits[1]:{'docs/08-roadmap/HOM003-NATIVE-RECURRENT-SCALING-128-20270102.md','src/research/hom3_recurrent_plan.py','src/research/hom3_recurrent_runner.py','tests/test_hom3_recurrent.py'}}
def mark(stage,status,detail=''):
 with log.open('a',encoding='utf-8')as f:f.write(json.dumps({'stage':stage,'status':status,'detail':detail,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
def git(root,*args):return subprocess.check_output(['git','-C',str(root),*args],stderr=subprocess.PIPE)
def execute(name,root,args,timeout=1000,lint=False):
 mark(name,'started');p=q/name
 with pathlib.Path(str(p)+'.out.log').open('xb')as stdout,pathlib.Path(str(p)+'.err.log').open('xb')as stderr:
  x=subprocess.run([sys.executable,*args],cwd=root,stdout=stdout,stderr=stderr,timeout=timeout,env={**os.environ,'PYTHONUTF8':'1','PYTHONPATH':str(q/'lint-tooling' if lint else root)})
 if x.returncode:raise RuntimeError(f'{name} exit={x.returncode}')
 mark(name,'passed')
def parse(j):
 suites=ET.parse(j).getroot().findall('.//testsuite');return {k:sum(int(x.get(k,'0'))for x in suites)for k in('tests','errors','failures','skipped')}
def complete(name):
 rows=[json.loads(x)for x in(q/name).read_text(encoding='utf-8').splitlines()];return rows[-1]['stage']=='queue' and rows[-1]['status']=='complete'
try:
 assert complete('d01-v11-local-queue-e587701c.jsonl')
 candidates={}
 prior=json.loads((q/'branch-v11-source-ui-candidate-receipt.json').read_bytes());assert prior['all_finished'];footer='5164f97d71560d75c2f13ec20cacf32cdc5c5691';paths=set(git(m,'diff-tree','--no-commit-id','--name-only','-r',footer).decode().splitlines());assert len(paths)==8
 config=json.loads((q/'branch-local-gate-footer-input.json').read_bytes());assert set(config)=={'main','develop','research'}
 assert config['main']=={'base':'5c62e178528f755743a01af76ef8151fcd4c6939','head':footer} and config['develop']['base']=='9dc6fa320a0b0d10cb0a2bc31a7a8a9c13b46106'
 for name,root in [('research',r),('develop',d),('main',m)]:
  base=config[name]['base'];now=config[name]['head']
  assert git(root,'rev-parse','HEAD').decode().strip()==now and not git(root,'status','--porcelain').strip() and set(git(root,'diff','--name-only',base,now).decode().splitlines())==paths
  assert all(git(root,'show','HEAD:'+p)==git(m,'show','HEAD:'+p)for p in paths)
  candidates[name]={'base':base,'head':now,'changed_paths':{p:hashlib.sha256(git(root,'show','HEAD:'+p)).hexdigest()for p in sorted(paths)}};mark(name+'-integration','complete',now);prefix='local-gate-footer-'+name+'-'+now[:8];junit=q/(prefix+'.junit.xml')
  if name=='research':execute(prefix,root,['scripts/generate_baseline.py','--junit-output',str(junit)])
  else:execute(prefix,root,['-m','pytest','-q','tests',f'--junitxml={junit}'])
  counts=parse(junit);assert counts=={'tests':3112,'errors':0,'failures':0,'skipped':75},counts;candidates[name]['junit_sha256']=hashlib.sha256(junit.read_bytes()).hexdigest();candidates[name]['tests']=counts
  if name!='research':
   dirty=git(root,'status','--porcelain').decode().splitlines()
   if dirty:
    assert all(x.strip()=='M tests/test_baseline.json'for x in dirty),dirty;assert (root/'tests/test_baseline.json').read_bytes().replace(b'\r\n',b'\n')==git(root,'show','HEAD:tests/test_baseline.json').replace(b'\r\n',b'\n');subprocess.run(['git','-C',str(root),'restore','--','tests/test_baseline.json'],check=True)
   assert not git(root,'status','--porcelain').strip()
  else:
   baseline=json.loads((root/'tests/test_baseline.json').read_bytes());assert baseline['tested_commit']==now and baseline['source_unchanged_during_run'] and baseline['full_suite']['status']=='passed' and baseline['full_suite']['passed']==expected and baseline['full_suite']['skipped']==75 and hashlib.sha256(junit.read_bytes()).hexdigest()==baseline['node_receipt']['junit_sha256']
   for step,args in [('determinism',['scripts/generate_determinism_artifact.py']),('doc-consistency',['scripts/check_doc_consistency.py','--check-tests']),('scientific-maturity',['scripts/check_scientific_maturity_integrity.py']),('connectome-integrity',['scripts/check_connectome_integrity.py'])]:execute('local-gate-footer-'+step+'-'+now[:8],root,args)
  for tool,module,args in [('black','black',['--check','src','tests','scripts']),('ruff','ruff',['check','src','tests','scripts']),('mypy','mypy',['src']),('pyright','pyright',[])]:execute(prefix+'-'+tool,root,['-m',module,*args],lint=True)
  execute(prefix+'-publication',root,['scripts/build_publication_edition.py','--check']);execute(prefix+'-governance',root,['scripts/audit_document_governance.py','--strict-review']);assert git(root,'rev-parse','HEAD').decode().strip()==now;mark(name+'-complete','passed',now);(q/'branch-local-gate-footer-candidate-receipt.json').write_text(json.dumps({'classification':'LOCAL_ENGINEERING_NOT_RELEASE','candidates':candidates,'all_finished':len(candidates)==3 and name=='main'},indent=2)+'\n',encoding='utf-8')
 mark('queue','complete')
except BaseException as e:
 mark('queue','failed',repr(e));raise

