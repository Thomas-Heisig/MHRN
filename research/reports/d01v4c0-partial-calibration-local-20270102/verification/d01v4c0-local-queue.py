import pathlib,subprocess,sys,json,datetime,os,hashlib,shutil,urllib.request
from xml.etree import ElementTree as ET
import psutil
r=pathlib.Path(sys.argv[1]);q=pathlib.Path(sys.argv[2]);head='8ce907e42d4471526506632f3326d01dba183e35';log=q/'d01v4c0-local-queue.jsonl';junit=q/'pytest-d01v4c0-8ce907e4.junit.xml';freeze=q/'d01v4c0-frozen-8ce907e4.json';out=q/'EXP-LOCAL-D01V4C0-CALIBRATION-20270102';seed=q/'D01V4C-PROPOSED-SEED-COLLISION-CHECK.json';env={**os.environ,'PYTHONUTF8':'1','PYTHONPATH':str(r)}
def mark(stage,status,detail=''):
 with log.open('a',encoding='utf-8') as f:f.write(json.dumps({'stage':stage,'status':status,'detail':detail,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
def git(*args):return subprocess.check_output(['git','-C',str(r),*args],stderr=subprocess.PIPE)
def clean():assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain').strip()
def execute(name,args,timeout):
 mark(name,'started')
 with (q/(name+'.out.log')).open('xb') as stdout,(q/(name+'.err.log')).open('xb') as stderr:
  result=subprocess.run([sys.executable,*args],cwd=r,env=env,stdout=stdout,stderr=stderr,timeout=timeout)
 if result.returncode:raise RuntimeError(f'{name} exit={result.returncode}')
 mark(name,'passed')
try:
 prior=[json.loads(x) for x in (q/'d01v4b0-local-queue.jsonl').read_text(encoding='utf-8').splitlines()];assert prior[-1]['stage']=='queue' and prior[-1]['status']=='complete';mark('prior-calibration-complete','passed','NO_MATCH retained')
 clean();assert not any(x.exists() for x in (junit,freeze,out));assert 'PYTEST_ADDOPTS' not in env and 'PYTEST_PLUGINS' not in env
 execute('pytest-d01v4c0-8ce907e4',['-m','pytest','-q','tests',f'--junitxml={junit}'],900)
 suites=ET.parse(junit).getroot().findall('.//testsuite');counts={k:sum(int(x.get(k,'0')) for x in suites) for k in ('tests','errors','failures','skipped')};assert counts=={'tests':3059,'errors':0,'failures':0,'skipped':75},counts
 dirty=git('status','--porcelain').decode().splitlines()
 if dirty:
  assert all(x.strip()=='M tests/test_baseline.json' for x in dirty),dirty
  assert (r/'tests/test_baseline.json').read_bytes().replace(b'\r\n',b'\n')==git('show','HEAD:tests/test_baseline.json').replace(b'\r\n',b'\n')
  subprocess.run(['git','-C',str(r),'restore','--','tests/test_baseline.json'],check=True)
 clean();mark('source-bound-regression','passed',str(counts))
 for name,module,args in [('black','black',['--check','src','tests','scripts']),('ruff','ruff',['check','src','tests','scripts']),('mypy','mypy',['src']),('pyright','pyright',[])]:
  current=env['PYTHONPATH'];env['PYTHONPATH']=str(q/'lint-tooling');execute('v4c0-'+name,['-m',module,*args],900);env['PYTHONPATH']=current
 clean();execute('v4c0-freeze-8ce907e4',['-m','src.research.d01_partial_topology_calibration_runner','freeze','--junit',str(junit),'--commit',head,'--out',str(freeze),'--seed-check',str(seed)],900)
 sha=hashlib.sha256(freeze.read_bytes()).hexdigest();packet=json.loads(freeze.read_bytes());assert packet['protocol_sha256']=='08c4611cc082c887992a7c3060f026991a933f1466c123948e8c8f19f2976bc4' and packet['verification']['commit']==head
 assert psutil.virtual_memory().available>=4*1024**3 and shutil.disk_usage(q).free>=8*1024**3
 with urllib.request.urlopen('http://127.0.0.1:8767/api/status',timeout=10) as response: status=json.load(response)
 assert status['status']=='idle' and status['experiment']['active'] is False and status['experiment_state']['active_session'] is None
 clean();mark('frozen','passed',sha)
 execute('v4c0-run-8ce907e4',['-m','src.research.d01_partial_topology_calibration_runner','run','--frozen',str(freeze),'--sha256',sha,'--output',str(out)],2100)
 result=json.loads((out/'analysis.json').read_bytes());assert result['complete_arms']==72 and result['complete_probes']==6912 and result['confirmation_run'] is False and result['evidence_promoted'] is False
 mark('calibration','complete',result['status']);execute('d01v4c0-independent-recount',[str(q/'d01v4c0-independent-recount.py'),str(q)],600)
 mark('queue','complete','Calibration and independent hidden-spike recount complete; no confirmation run.')
except BaseException as e:
 mark('queue','failed',repr(e));raise