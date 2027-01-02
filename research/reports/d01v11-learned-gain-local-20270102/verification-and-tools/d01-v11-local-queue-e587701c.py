import pathlib,subprocess,sys,json,datetime,os,hashlib,shutil,urllib.request
from xml.etree import ElementTree as ET
import psutil
r=pathlib.Path(sys.argv[1]);q=pathlib.Path(sys.argv[2]);head='e587701cc1bcd31dea76168183d70522437cca63';log=q/'d01-v11-local-queue-e587701c.jsonl';junit=q/'pytest-d01-v11-e587701c.junit.xml';freeze=q/'d01-v11-frozen-e587701c.json';out=q/'EXP-LOCAL-D01V11-LEARNED-GAIN-20270102';seed=q/'D01V11-CPU-SEED-COLLISION-CHECK.json';env={**os.environ,'PYTHONUTF8':'1','PYTHONPATH':str(r)}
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
 prior=json.loads((q/'D01V10-RAW-RECOUNT-20270102.json').read_bytes());assert prior['complete_arms']==96 and prior['all_primary_requirements_met'] and hashlib.sha256((q/'D01V10-RAW-RECOUNT-20270102.json').read_bytes()).hexdigest()=='87de0b5a5312d4b397e4a5c95434468ee2a3ad6cf10c16bec3dc4467d1e57c54';assert json.loads((q/'branch-v10-gatefix-candidate-receipt.json').read_bytes())['all_finished'];mark('prior-v10-and-branch-qa','passed')
 ind=q/'d01-v11-independent-recount-DRAFT-20270102.py';ind_sha='26530e05ac743d1458afab55574f7c764819db69cbc16216e413cdfdb51e8cd9';assert hashlib.sha256(ind.read_bytes()).hexdigest()==ind_sha and hashlib.sha256(seed.read_bytes()).hexdigest()=='34a6116f4f8a57d14b83bb6ee8f66879527b734bdb1b65549eb0788146b3afc6'
 check_server();assert psutil.virtual_memory().available>=4*1024**3 and shutil.disk_usage(q).free>=8*1024**3
 clean();assert not any(x.exists()for x in (junit,freeze,out));assert 'PYTEST_ADDOPTS' not in env and 'PYTEST_PLUGINS' not in env
 execute('pytest-d01-v11-e587701c',['-m','pytest','-q','tests',f'--junitxml={junit}'],1000)
 suites=ET.parse(junit).getroot().findall('.//testsuite');counts={k:sum(int(x.get(k,'0')) for x in suites)for k in ('tests','errors','failures','skipped')};assert counts=={'tests':3110,'errors':0,'failures':0,'skipped':75},counts
 dirty=git('status','--porcelain').decode().splitlines()
 if dirty:
  assert all(x.strip()=='M tests/test_baseline.json' for x in dirty),dirty
  assert (r/'tests/test_baseline.json').read_bytes().replace(b'\r\n',b'\n')==git('show','HEAD:tests/test_baseline.json').replace(b'\r\n',b'\n');subprocess.run(['git','-C',str(r),'restore','--','tests/test_baseline.json'],check=True)
 clean();mark('source-bound-regression','passed',str(counts))
 for name,module,args in [('black','black',['--check','src','tests','scripts']),('ruff','ruff',['check','src','tests','scripts']),('mypy','mypy',['src']),('pyright','pyright',[])]:
  current=env['PYTHONPATH'];env['PYTHONPATH']=str(q/'lint-tooling');execute('d01-v11-e587701c-'+name,['-m',module,*args],900);env['PYTHONPATH']=current
 execute('d01-v11-e587701c-publication',['scripts/build_publication_edition.py','--check'],900);execute('d01-v11-e587701c-governance',['scripts/audit_document_governance.py','--strict-review'],900)
 clean();execute('d01-v11-freeze-e587701c',['-m','src.research.d01_v11_learned_gain_runner','freeze','--junit',str(junit),'--commit',head,'--out',str(freeze),'--seed-check',str(seed)],900)
 sha=hashlib.sha256(freeze.read_bytes()).hexdigest();packet=json.loads(freeze.read_bytes());assert packet['protocol_sha256']=='a2ba19801aef8b4b1182180dc2de96a4676df7469594ab9e29818088c2a0df32' and packet['verification']['commit']==head
 assert psutil.virtual_memory().available>=4*1024**3 and shutil.disk_usage(q).free>=8*1024**3;check_server();clean();mark('frozen','passed',sha)
 execute('d01-v11-run-e587701c',['-m','src.research.d01_v11_learned_gain_runner','run','--frozen',str(freeze),'--sha256',sha,'--output',str(out)],3000)
 result=json.loads((out/'analysis.json').read_bytes());assert len(result['raw_receipts'])==12 and result['evidence_promoted'] is False
 mark('experiment','complete',str(result['all_primary_requirements_met']))
 assert hashlib.sha256(ind.read_bytes()).hexdigest()==ind_sha
 execute('d01-v11-independent-recount-e587701c',[str(ind),str(out),str(q/'D01V11-RAW-RECOUNT-20270102.json')],1600)
 assert hashlib.sha256(ind.read_bytes()).hexdigest()==ind_sha;mark('queue','complete','Native V11 and independent recount complete; no EVID or release.')
except BaseException as e:
 mark('queue','failed',repr(e));raise
