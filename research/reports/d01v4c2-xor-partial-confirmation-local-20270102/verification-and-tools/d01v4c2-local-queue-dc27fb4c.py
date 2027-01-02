import pathlib,subprocess,sys,json,datetime,os,hashlib,shutil,urllib.request
from xml.etree import ElementTree as ET
import psutil
r=pathlib.Path(sys.argv[1]);q=pathlib.Path(sys.argv[2]);head='dc27fb4c48de1d805cc61c5503ee596e0d3b6e2a';log=q/'d01v4c2-local-queue.jsonl';junit=q/'pytest-d01v4c2-dc27fb4c.junit.xml';freeze=q/'d01v4c2-frozen-dc27fb4c.json';out=q/'EXP-LOCAL-D01V4C2-LEARNING-20270102';seed=q/'D01V4C-PROPOSED-SEED-COLLISION-CHECK.json';env={**os.environ,'PYTHONUTF8':'1','PYTHONPATH':str(r)}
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
 mark('independent-activity-guard','waiting','PID9972')
 if psutil.pid_exists(9972):
  p=psutil.Process(9972);assert 'python' in p.name().lower();p.wait(timeout=3600)
 prior=[json.loads(x) for x in (q/'d01v4c1-local-queue.jsonl').read_text(encoding='utf-8').splitlines()];assert prior[-1]['stage']=='queue' and prior[-1]['status']=='complete','independent activity confirmation not complete'
 rec=json.loads((q/'D01V4C1-RECOUNT-20270102.json').read_bytes());assert rec['learning_run'] is False
 if rec['status']!='CONFIRMED_ACTIVITY_OPPORTUNITY' or rec['selected']!='partial-1':
  mark('queue','guard_failed_no_learning','No learning launched because predefined independent activity guard failed.');sys.exit(0)
 mark('independent-activity-guard','passed','fixed partial-1')
 clean();assert not any(x.exists() for x in (junit,freeze,out));assert 'PYTEST_ADDOPTS' not in env and 'PYTEST_PLUGINS' not in env
 execute('pytest-d01v4c2-dc27fb4c',['-m','pytest','-q','tests',f'--junitxml={junit}'],900)
 suites=ET.parse(junit).getroot().findall('.//testsuite');counts={k:sum(int(x.get(k,'0')) for x in suites) for k in ('tests','errors','failures','skipped')};assert counts=={'tests':3066,'errors':0,'failures':0,'skipped':75},counts
 dirty=git('status','--porcelain').decode().splitlines()
 if dirty:
  assert all(x.strip()=='M tests/test_baseline.json' for x in dirty),dirty
  assert (r/'tests/test_baseline.json').read_bytes().replace(b'\r\n',b'\n')==git('show','HEAD:tests/test_baseline.json').replace(b'\r\n',b'\n')
  subprocess.run(['git','-C',str(r),'restore','--','tests/test_baseline.json'],check=True)
 clean();mark('source-bound-regression','passed',str(counts))
 for name,module,args in [('black','black',['--check','src','tests','scripts']),('ruff','ruff',['check','src','tests','scripts']),('mypy','mypy',['src']),('pyright','pyright',[])]:
  current=env['PYTHONPATH'];env['PYTHONPATH']=str(q/'lint-tooling');execute('v4c2-dc27fb4c-'+name,['-m',module,*args],900);env['PYTHONPATH']=current
 clean();execute('v4c2-freeze-dc27fb4c',['-m','src.research.d01_partial_topology_learning_runner','freeze','--junit',str(junit),'--commit',head,'--out',str(freeze),'--seed-check',str(seed),'--activity',str(q/'D01V4C1-RECOUNT-20270102.json')],900)
 sha=hashlib.sha256(freeze.read_bytes()).hexdigest();packet=json.loads(freeze.read_bytes());assert packet['protocol_sha256']=='a325a2ad836d6d754ec43637dd46671ab1c1e3b2472c32a169b8b11a8b064d79' and packet['verification']['commit']==head
 assert psutil.virtual_memory().available>=4*1024**3 and shutil.disk_usage(q).free>=8*1024**3
 with urllib.request.urlopen('http://127.0.0.1:8767/api/status',timeout=10) as response: status=json.load(response)
 assert status['status']=='idle' and status['experiment']['active'] is False and status['experiment_state']['active_session'] is None
 clean();mark('frozen','passed',sha)
 execute('v4c2-run-dc27fb4c',['-m','src.research.d01_partial_topology_learning_runner','run','--frozen',str(freeze),'--sha256',sha,'--output',str(out)],7200)
 result=json.loads((out/'analysis.json').read_bytes());assert result['complete_arms']==180 and result['train_episodes']==115200 and result['holdout_episodes']==17280 and result['evidence_promoted'] is False
 mark('learning','complete',str(result['all_primary_requirements_met']));execute('d01v4c2-independent-recount-dc27fb4c',[str(q/'d01v4c2-independent-recount-dc27fb4c.py'),str(q)],600)
 mark('queue','complete','Learning and independent full native raw/statistics recount complete.')
except BaseException as e:
 mark('queue','failed',repr(e));raise