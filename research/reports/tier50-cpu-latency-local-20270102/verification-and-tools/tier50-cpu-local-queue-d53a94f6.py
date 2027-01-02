import pathlib,subprocess,sys,json,datetime,os,hashlib,shutil,urllib.request
from xml.etree import ElementTree as ET
import psutil
r=pathlib.Path(sys.argv[1]);q=pathlib.Path(sys.argv[2]);head='d53a94f6d59db7bf22423b6d7139b0aedc87d0ba';log=q/'tier50-cpu-local-queue.jsonl';junit=q/'pytest-tier50-d53a94f6.junit.xml';freeze=q/'tier50-frozen-d53a94f6.json';out=q/'EXP-LOCAL-TIER50-CPU-20270102';seed=q/'TIER50-CPU-SEED-COLLISION-CHECK.json';env={**os.environ,'PYTHONUTF8':'1','PYTHONPATH':str(r)}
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
 mark('prior-serial-learning','waiting','PID36580')
 if psutil.pid_exists(36580):
  p=psutil.Process(36580);assert 'python' in p.name().lower();p.wait(timeout=7200)
 prior=[json.loads(x) for x in (q/'d01v4c2-local-queue.jsonl').read_text(encoding='utf-8').splitlines()];assert prior[-1]['stage']=='queue' and prior[-1]['status'] in ('complete','guard_failed_no_learning'),'prior campaign needs attention; no concurrency'
 mark('prior-serial-learning','passed',prior[-1]['status'])
 clean();assert not any(x.exists() for x in (junit,freeze,out));assert 'PYTEST_ADDOPTS' not in env and 'PYTEST_PLUGINS' not in env
 execute('pytest-tier50-d53a94f6',['-m','pytest','-q','tests',f'--junitxml={junit}'],900)
 suites=ET.parse(junit).getroot().findall('.//testsuite');counts={k:sum(int(x.get(k,'0')) for x in suites) for k in ('tests','errors','failures','skipped')};assert counts=={'tests':3062,'errors':0,'failures':0,'skipped':75},counts
 dirty=git('status','--porcelain').decode().splitlines()
 if dirty:
  assert all(x.strip()=='M tests/test_baseline.json' for x in dirty),dirty
  assert (r/'tests/test_baseline.json').read_bytes().replace(b'\r\n',b'\n')==git('show','HEAD:tests/test_baseline.json').replace(b'\r\n',b'\n')
  subprocess.run(['git','-C',str(r),'restore','--','tests/test_baseline.json'],check=True)
 clean();mark('source-bound-regression','passed',str(counts))
 for name,module,args in [('black','black',['--check','src','tests','scripts']),('ruff','ruff',['check','src','tests','scripts']),('mypy','mypy',['src']),('pyright','pyright',[])]:
  current=env['PYTHONPATH'];env['PYTHONPATH']=str(q/'lint-tooling');execute('tier50-d53a94f6-'+name,['-m',module,*args],900);env['PYTHONPATH']=current
 clean();execute('tier50-freeze-d53a94f6',['-m','src.research.tier50_cpu_latency_runner','freeze','--junit',str(junit),'--commit',head,'--out',str(freeze),'--seed-check',str(seed)],900)
 sha=hashlib.sha256(freeze.read_bytes()).hexdigest();packet=json.loads(freeze.read_bytes());assert packet['protocol_sha256']=='328ff1b6a6b2c3bdfe9729d9429bd8b5a7f3c9f99838aaab3ed42b46fc84a845' and packet['verification']['commit']==head
 assert psutil.virtual_memory().available>=4*1024**3 and shutil.disk_usage(q).free>=8*1024**3
 with urllib.request.urlopen('http://127.0.0.1:8767/api/status',timeout=10) as response: status=json.load(response)
 assert status['status']=='idle' and status['experiment']['active'] is False and status['experiment_state']['active_session'] is None
 clean();mark('frozen','passed',sha)
 execute('tier50-run-d53a94f6',['-m','src.research.tier50_cpu_latency_runner','run','--frozen',str(freeze),'--sha256',sha,'--output',str(out)],2400)
 result=json.loads((out/'analysis.json').read_bytes());assert result['complete_arms']==18 and result['measured_ticks']==4608 and result['warmup_ticks']==576 and result['evidence_promoted'] is False
 mark('benchmark','complete',str(result['largest_observed_passing_size']));execute('tier50-cpu-independent-recount-d53a94f6',[str(q/'tier50-cpu-independent-recount-d53a94f6.py'),str(q)],600)
 mark('queue','complete','Native benchmark and independent measured-duration recount complete.')
except BaseException as e:
 mark('queue','failed',repr(e));raise