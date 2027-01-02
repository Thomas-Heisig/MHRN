import pathlib,subprocess,sys,json,datetime,os,hashlib,shutil,urllib.request
from xml.etree import ElementTree as ET
import psutil
r=pathlib.Path(sys.argv[1]);q=pathlib.Path(sys.argv[2]);head='ca51831b82109b7c05ff20e21927e3e74d128d72';log=q/'d01-v8-local-queue-ca51831b.jsonl';junit=q/'pytest-d01-v8-ca51831b.junit.xml';freeze=q/'d01-v8-frozen-ca51831b.json';out=q/'EXP-LOCAL-D01V8-AVAILABILITY-NORMALIZATION-20270102';seed=q/'D01V8-CPU-SEED-COLLISION-CHECK.json';env={**os.environ,'PYTHONUTF8':'1','PYTHONPATH':str(r)}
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
 prior=json.loads((q/'D01V7-RAW-RECOUNT-20270102.json').read_bytes());assert prior['complete_arms']==108 and not prior['all_primary_requirements_met'] and hashlib.sha256((q/'D01V7-RAW-RECOUNT-20270102.json').read_bytes()).hexdigest()=='6c8fcee3d50d5cdd7393f88c04f7d9bd09b8ee8c5be2621f48ed8674e3da2cf0';mark('prior-v7','passed')
 ind=q/'d01-v8-independent-recount-fullraw-20270102.py';ind_sha='27c13dcc836cf9ad420e03717cb4c6e05d07125588e8adfe4e4eabd16454cf39';assert hashlib.sha256(ind.read_bytes()).hexdigest()==ind_sha and hashlib.sha256(seed.read_bytes()).hexdigest()=='cbacb360df58fbc24bd9b2d2aa9dc81948d20659a3c5065ec8048264cdc96d59'
 check_server();assert psutil.virtual_memory().available>=4*1024**3 and shutil.disk_usage(q).free>=8*1024**3
 clean();assert not any(x.exists()for x in (junit,freeze,out));assert 'PYTEST_ADDOPTS' not in env and 'PYTEST_PLUGINS' not in env
 execute('pytest-d01-v8-ca51831b',['-m','pytest','-q','tests',f'--junitxml={junit}'],1000)
 suites=ET.parse(junit).getroot().findall('.//testsuite');counts={k:sum(int(x.get(k,'0')) for x in suites)for k in ('tests','errors','failures','skipped')};assert counts=={'tests':3094,'errors':0,'failures':0,'skipped':75},counts
 dirty=git('status','--porcelain').decode().splitlines()
 if dirty:
  assert all(x.strip()=='M tests/test_baseline.json' for x in dirty),dirty
  assert (r/'tests/test_baseline.json').read_bytes().replace(b'\r\n',b'\n')==git('show','HEAD:tests/test_baseline.json').replace(b'\r\n',b'\n');subprocess.run(['git','-C',str(r),'restore','--','tests/test_baseline.json'],check=True)
 clean();mark('source-bound-regression','passed',str(counts))
 for name,module,args in [('black','black',['--check','src','tests','scripts']),('ruff','ruff',['check','src','tests','scripts']),('mypy','mypy',['src']),('pyright','pyright',[])]:
  current=env['PYTHONPATH'];env['PYTHONPATH']=str(q/'lint-tooling');execute('d01-v8-ca51831b-'+name,['-m',module,*args],900);env['PYTHONPATH']=current
 execute('d01-v8-ca51831b-publication',['scripts/build_publication_edition.py','--check'],900);execute('d01-v8-ca51831b-governance',['scripts/audit_document_governance.py','--strict-review'],900)
 clean();execute('d01-v8-freeze-ca51831b',['-m','src.research.d01_v8_availability_normalization_runner','freeze','--junit',str(junit),'--commit',head,'--out',str(freeze),'--seed-check',str(seed)],900)
 sha=hashlib.sha256(freeze.read_bytes()).hexdigest();packet=json.loads(freeze.read_bytes());assert packet['protocol_sha256']=='e86657f538f3c64c0d79a3b237b8111116fd94bd48bf7d43996218ab05794538' and packet['verification']['commit']==head
 assert psutil.virtual_memory().available>=4*1024**3 and shutil.disk_usage(q).free>=8*1024**3;check_server();clean();mark('frozen','passed',sha)
 execute('d01-v8-run-ca51831b',['-m','src.research.d01_v8_availability_normalization_runner','run','--frozen',str(freeze),'--sha256',sha,'--output',str(out)],3000)
 result=json.loads((out/'analysis.json').read_bytes());assert len(result['raw_receipts'])==96 and result['evidence_promoted'] is False
 mark('experiment','complete',str(result['all_primary_requirements_met']))
 assert hashlib.sha256(ind.read_bytes()).hexdigest()==ind_sha
 execute('d01-v8-independent-recount-ca51831b',[str(ind),str(out),str(q/'D01V8-RAW-RECOUNT-20270102.json')],1600)
 assert hashlib.sha256(ind.read_bytes()).hexdigest()==ind_sha;mark('queue','complete','Native V8 and independent recount complete; no EVID or release.')
except BaseException as e:
 mark('queue','failed',repr(e));raise