import pathlib,subprocess,sys,json,datetime,os,hashlib,shutil,urllib.request
from xml.etree import ElementTree as ET
import psutil
r=pathlib.Path(sys.argv[1]);q=pathlib.Path(sys.argv[2]);head='242fd5edb27d65ccc12438d2bfcae46e07f7d88d';log=q/'d01-v10-local-queue-242fd5ed.jsonl';junit=q/'pytest-d01-v10-242fd5ed.junit.xml';freeze=q/'d01-v10-frozen-242fd5ed.json';out=q/'EXP-LOCAL-D01V10-NATIVE-EVENT-GAIN-20270102';seed=q/'D01V10-CPU-SEED-COLLISION-CHECK.json';env={**os.environ,'PYTHONUTF8':'1','PYTHONPATH':str(r)}
def mark(stage,status,detail=''):
 with log.open('a',encoding='utf-8')as f:f.write(json.dumps({'stage':stage,'status':status,'detail':detail,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
def git(*args):return subprocess.check_output(['git','-C',str(r),*args],stderr=subprocess.PIPE)
def clean():assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain').strip()
def execute(name,args,timeout):
 mark(name,'started')
 with(q/(name+'.out.log')).open('xb')as stdout,(q/(name+'.err.log')).open('xb')as stderr:result=subprocess.run([sys.executable,*args],cwd=r,env=env,stdout=stdout,stderr=stderr,timeout=timeout)
 if result.returncode:raise RuntimeError(f'{name} exit={result.returncode}')
 mark(name,'passed')
def check_server():
 with urllib.request.urlopen('http://127.0.0.1:8767/api/status',timeout=10)as response:status=json.load(response)
 with urllib.request.urlopen('http://127.0.0.1:8767/api/experiment/resources',timeout=10)as response:resources=json.load(response)
 assert status['status']=='idle' and status['experiment']['active'] is False and status['experiment_state']['active_session'] is None and resources['status']=='idle' and not resources['active']
try:
 prior=json.loads((q/'D01V9-RAW-RECOUNT-20270102.json').read_bytes());assert prior['complete_arms']==96 and not prior['all_primary_requirements_met'] and hashlib.sha256((q/'D01V9-RAW-RECOUNT-20270102.json').read_bytes()).hexdigest()=='ddd1462b9174f5c49445935c2f518fef73174df8cfd4ff33adf91cea7f18476c';mark('prior-v9','passed')
 ind=q/'d01-v10-independent-recount-fullraw-20270102.py';ind_sha='3b6eb5ff062b7bfed15bf046c38d58e6ed7e75237105915e7039e178747ce439';assert hashlib.sha256(ind.read_bytes()).hexdigest()==ind_sha and hashlib.sha256(seed.read_bytes()).hexdigest()=='852ab90e752d95fb1db16da5bfd294816eddc6869760793925460bea1a0cf455'
 check_server();assert psutil.virtual_memory().available>=4*1024**3 and shutil.disk_usage(q).free>=8*1024**3
 clean();assert not any(x.exists()for x in (junit,freeze,out));assert 'PYTEST_ADDOPTS' not in env and 'PYTEST_PLUGINS' not in env
 execute('pytest-d01-v10-242fd5ed',['-m','pytest','-q','tests',f'--junitxml={junit}'],1000)
 suites=ET.parse(junit).getroot().findall('.//testsuite');counts={k:sum(int(x.get(k,'0')) for x in suites)for k in ('tests','errors','failures','skipped')};assert counts=={'tests':3106,'errors':0,'failures':0,'skipped':75},counts
 dirty=git('status','--porcelain').decode().splitlines()
 if dirty:
  assert all(x.strip()=='M tests/test_baseline.json' for x in dirty),dirty
  assert (r/'tests/test_baseline.json').read_bytes().replace(b'\r\n',b'\n')==git('show','HEAD:tests/test_baseline.json').replace(b'\r\n',b'\n');subprocess.run(['git','-C',str(r),'restore','--','tests/test_baseline.json'],check=True)
 clean();mark('source-bound-regression','passed',str(counts))
 for name,module,args in [('black','black',['--check','src','tests','scripts']),('ruff','ruff',['check','src','tests','scripts']),('mypy','mypy',['src']),('pyright','pyright',[])]:
  current=env['PYTHONPATH'];env['PYTHONPATH']=str(q/'lint-tooling');execute('d01-v10-242fd5ed-'+name,['-m',module,*args],900);env['PYTHONPATH']=current
 execute('d01-v10-242fd5ed-publication',['scripts/build_publication_edition.py','--check'],900);execute('d01-v10-242fd5ed-governance',['scripts/audit_document_governance.py','--strict-review'],900)
 clean();execute('d01-v10-freeze-242fd5ed',['-m','src.research.d01_v10_native_event_gain_runner','freeze','--junit',str(junit),'--commit',head,'--out',str(freeze),'--seed-check',str(seed)],900)
 sha=hashlib.sha256(freeze.read_bytes()).hexdigest();packet=json.loads(freeze.read_bytes());assert packet['protocol_sha256']=='f0b6d426920925b793da792143cf8af17b347605ced7872f32652cd6ab5ec54e' and packet['verification']['commit']==head
 assert psutil.virtual_memory().available>=4*1024**3 and shutil.disk_usage(q).free>=8*1024**3;check_server();clean();mark('frozen','passed',sha)
 execute('d01-v10-run-242fd5ed',['-m','src.research.d01_v10_native_event_gain_runner','run','--frozen',str(freeze),'--sha256',sha,'--output',str(out)],3000)
 result=json.loads((out/'analysis.json').read_bytes());assert len(result['raw_receipts'])==96 and result['evidence_promoted'] is False
 mark('experiment','complete',str(result['all_primary_requirements_met']))
 assert hashlib.sha256(ind.read_bytes()).hexdigest()==ind_sha
 execute('d01-v10-independent-recount-242fd5ed',[str(ind),str(out),str(q/'D01V10-RAW-RECOUNT-20270102.json')],1600)
 assert hashlib.sha256(ind.read_bytes()).hexdigest()==ind_sha;mark('queue','complete','Native V10 and independent recount complete; no EVID or release.')
except BaseException as e:
 mark('queue','failed',repr(e));raise