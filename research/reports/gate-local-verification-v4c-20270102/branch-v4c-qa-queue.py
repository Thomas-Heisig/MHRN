import sys,pathlib,subprocess,json,datetime,os,hashlib,psutil
from xml.etree import ElementTree as ET
q,m,d,r=map(pathlib.Path,sys.argv[1:]);log=q/'branch-v4c-qa-queue.jsonl';jobs=[('main',m,'49b1c099558a1e083b2e693e9c24a072fe8606ec'),('develop',d,'2b9b7fb2204d0bbb5b6dbff0888be0e967de1aa3'),('research',r,'d70c67599956d63459b915ad5289e60ef87c39db')]
def mark(stage,status,detail=''):
 with log.open('a',encoding='utf-8') as f:f.write(json.dumps({'stage':stage,'status':status,'detail':detail,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
def git(root,*args):return subprocess.check_output(['git','-C',str(root),*args],stderr=subprocess.PIPE)
def execute(name,root,args,timeout=900,lint=False):
 mark(name,'started');p=q/name
 with pathlib.Path(str(p)+'.out.log').open('xb') as stdout,pathlib.Path(str(p)+'.err.log').open('xb') as stderr:
  x=subprocess.run([sys.executable,*args],cwd=root,stdout=stdout,stderr=stderr,timeout=timeout,env={**os.environ,'PYTHONUTF8':'1','PYTHONPATH':str(q/'lint-tooling' if lint else root)})
 if x.returncode:raise RuntimeError(f'{name} exit={x.returncode}')
 mark(name,'passed')
try:
 mark('V4C0-QA-calibration','waiting','PID15412')
 if psutil.pid_exists(15412):
  p=psutil.Process(15412);assert 'python' in p.name().lower();p.wait(timeout=1800)
 prior=[json.loads(x) for x in (q/'d01v4c0-local-queue.jsonl').read_text(encoding='utf-8').splitlines()];assert prior[-1]['stage']=='queue' and prior[-1]['status']=='complete','V4c0 must finish successfully before branch integration'
 for stage,root,head in jobs:
  assert git(root,'rev-parse','HEAD').decode().strip()==head and not git(root,'status','--porcelain').strip()
  prefix=('gate-baseline-research-' if stage=='research' else 'pytest-'+stage+'-')+head[:8];junit=q/(prefix+'.junit.xml')
  if stage=='research':execute(prefix,root,['scripts/generate_baseline.py','--junit-output',str(junit)])
  else:execute(prefix,root,['-m','pytest','-q','tests',f'--junitxml={junit}'])
  suites=ET.parse(junit).getroot().findall('.//testsuite');counts={k:sum(int(x.get(k,'0')) for x in suites) for k in ('tests','errors','failures','skipped')};assert counts=={'tests':3059,'errors':0,'failures':0,'skipped':75},counts
  if stage!='research':
   dirty=git(root,'status','--porcelain').decode().splitlines()
   if dirty:
    assert all(x.strip()=='M tests/test_baseline.json' for x in dirty),dirty;assert (root/'tests/test_baseline.json').read_bytes().replace(b'\r\n',b'\n')==git(root,'show','HEAD:tests/test_baseline.json').replace(b'\r\n',b'\n');subprocess.run(['git','-C',str(root),'restore','--','tests/test_baseline.json'],check=True)
   assert not git(root,'status','--porcelain').strip()
  else:
   baseline=json.loads((root/'tests/test_baseline.json').read_bytes());assert baseline['tested_commit']==head and baseline['source_unchanged_during_run'] is True and baseline['full_suite']['status']=='passed' and baseline['full_suite']['passed']==2984 and baseline['full_suite']['skipped']==75 and hashlib.sha256(junit.read_bytes()).hexdigest()==baseline['node_receipt']['junit_sha256']
   for name,args in [('determinism',['scripts/generate_determinism_artifact.py']),('doc-consistency',['scripts/check_doc_consistency.py','--check-tests']),('scientific-maturity',['scripts/check_scientific_maturity_integrity.py']),('connectome-integrity',['scripts/check_connectome_integrity.py'])]:execute(name+'-'+head[:8],root,args)
  for name,module,args in [('black','black',['--check','src','tests','scripts']),('ruff','ruff',['check','src','tests','scripts']),('mypy','mypy',['src']),('pyright','pyright',[])]:execute(stage+'-'+name+'-'+head[:8],root,['-m',module,*args],lint=True)
  assert git(root,'rev-parse','HEAD').decode().strip()==head;mark(stage+'-complete','passed',head)
 mark('queue','complete')
except BaseException as e:
 mark('queue','failed',repr(e));raise
