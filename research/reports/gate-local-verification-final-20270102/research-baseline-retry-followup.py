import json,pathlib,subprocess,sys,hashlib,time,os,datetime
from xml.etree import ElementTree as ET
import psutil
r=pathlib.Path(sys.argv[1]);q=pathlib.Path(sys.argv[2]);pid=int(sys.argv[3]);head='df899b65248c99761a5ef55b73e38617fc9b1329'; pfx=q/'gate-baseline-df899b65-retry';summary=q/'research-baseline-retry-followup.jsonl'
def log(stage,status,detail=''):
 with summary.open('a',encoding='utf-8') as f:f.write(json.dumps({'stage':stage,'status':status,'detail':detail,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
try:
 log('baseline','waiting',str(pid))
 if psutil.pid_exists(pid):
  p=psutil.Process(pid); assert 'python' in p.name().lower(); p.wait(timeout=1000)
 baseline=json.loads((r/'tests/test_baseline.json').read_bytes()); junit=pathlib.Path(str(pfx)+'.junit.xml'); assert baseline['tested_commit']==head and baseline['source_unchanged_during_run'] is True and baseline['full_suite']['status']=='passed' and baseline['full_suite']['exit_code']==0 and baseline['full_suite']['passed']==2974 and baseline['full_suite']['skipped']==75 and baseline['full_suite']['failed']==baseline['full_suite']['errors']==0
 assert hashlib.sha256(junit.read_bytes()).hexdigest()==baseline['node_receipt']['junit_sha256']; suites=ET.parse(junit).getroot().findall('.//testsuite'); assert sum(int(x.get('tests','0')) for x in suites)==3049 and sum(int(x.get('failures','0'))+int(x.get('errors','0')) for x in suites)==0
 assert subprocess.check_output(['git','-C',str(r),'rev-parse','HEAD'],text=True).strip()==head
 log('baseline','passed',baseline['tested_tree_digest'])
 for name,args in [('determinism',['scripts/generate_determinism_artifact.py']),('doc-consistency',['scripts/check_doc_consistency.py','--check-tests']),('scientific-maturity',['scripts/check_scientific_maturity_integrity.py']),('connectome-integrity',['scripts/check_connectome_integrity.py'])]:
  log(name,'started'); out=q/(name+'-df899b65-retry.log')
  with out.open('xb') as f: res=subprocess.run([sys.executable,*args],cwd=r,stdout=f,stderr=subprocess.STDOUT,env={**os.environ,'PYTHONUTF8':'1','PYTHONPATH':str(r)},timeout=900)
  if res.returncode!=0:raise RuntimeError(f'{name} exit={res.returncode}')
  log(name,'passed')
 log('queue','complete')
except BaseException as e:
 log('queue','failed',repr(e));raise