import json,pathlib,subprocess,sys,hashlib,datetime,os
from xml.etree import ElementTree as ET
q=pathlib.Path(sys.argv[1]);develop=pathlib.Path(sys.argv[2]);research=pathlib.Path(sys.argv[3]);log=q/'branch-v4a-qa-queue.jsonl';jobs=[('develop',develop,'d17b47f5e258ba983771163c38cbcf7e7899052f'),('research',research,'dfad8318f73c6c3c997b0904c8bf95077d80a7c1')]
def mark(stage,status,detail=''):
 with log.open('a',encoding='utf-8') as f:f.write(json.dumps({'stage':stage,'status':status,'detail':detail,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
def git(root,*args):return subprocess.check_output(['git','-C',str(root),*args],stderr=subprocess.PIPE)
def command(stage,root,args,timeout=900):
 mark(stage,'started');p=q/stage
 with pathlib.Path(str(p)+'.out.log').open('xb') as stdout,pathlib.Path(str(p)+'.err.log').open('xb') as stderr:
  x=subprocess.run([sys.executable,*args],cwd=root,stdout=stdout,stderr=stderr,timeout=timeout,env={**os.environ,'PYTHONUTF8':'1','PYTHONPATH':str(root)})
 if x.returncode:raise RuntimeError(f'{stage} exit={x.returncode}')
 mark(stage,'passed')
try:
 for stage,root,head in jobs:
  assert git(root,'rev-parse','HEAD').decode().strip()==head and not git(root,'status','--porcelain').strip()
  prefix=('pytest-develop-' if stage=='develop' else 'gate-baseline-research-')+head[:8];junit=q/(prefix+'.junit.xml')
  if stage=='develop':command(prefix,root,['-m','pytest','-q','tests',f'--junitxml={junit}'])
  else:command(prefix,root,['scripts/generate_baseline.py','--junit-output',str(junit)])
  suites=ET.parse(junit).getroot().findall('.//testsuite');counts={k:sum(int(x.get(k,'0')) for x in suites) for k in ('tests','errors','failures','skipped')};assert counts=={'tests':3053,'errors':0,'failures':0,'skipped':75},counts
  if stage=='develop':
   dirty=git(root,'status','--porcelain').decode().splitlines()
   if dirty:
    assert all(x.strip()=='M tests/test_baseline.json' for x in dirty),dirty
    assert (root/'tests/test_baseline.json').read_bytes().replace(b'\r\n',b'\n')==git(root,'show','HEAD:tests/test_baseline.json').replace(b'\r\n',b'\n')
    subprocess.run(['git','-C',str(root),'restore','--','tests/test_baseline.json'],check=True)
   assert not git(root,'status','--porcelain').strip()
  else:
   baseline=json.loads((root/'tests/test_baseline.json').read_bytes());assert baseline['tested_commit']==head and baseline['source_unchanged_during_run'] is True and baseline['full_suite']['status']=='passed' and baseline['full_suite']['passed']==2978 and baseline['full_suite']['skipped']==75 and hashlib.sha256(junit.read_bytes()).hexdigest()==baseline['node_receipt']['junit_sha256']
   for name,args in [('determinism',['scripts/generate_determinism_artifact.py']),('doc-consistency',['scripts/check_doc_consistency.py','--check-tests']),('scientific-maturity',['scripts/check_scientific_maturity_integrity.py']),('connectome-integrity',['scripts/check_connectome_integrity.py'])]:command(name+'-'+head[:8],root,args)
  assert git(root,'rev-parse','HEAD').decode().strip()==head;mark(stage+'-complete','passed',head)
 mark('queue','complete')
except BaseException as e:
 mark('queue','failed',repr(e));raise