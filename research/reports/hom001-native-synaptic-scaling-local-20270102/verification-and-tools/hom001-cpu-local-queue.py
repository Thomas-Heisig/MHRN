import pathlib,subprocess,sys,json,datetime,os,hashlib,shutil,urllib.request
from xml.etree import ElementTree as ET
import psutil
r,q,research=map(pathlib.Path,sys.argv[1:]);head='0a929268c3031413fcf072aa2fa3b2ab85b78ac6';log=q/'hom001-cpu-local-queue.jsonl';junit=q/'pytest-hom001-0a929268.junit.xml';freeze=q/'hom001-frozen-0a929268.json';out=q/'EXP-LOCAL-HOM001-SYN-SCALING-20270102';seed=q/'HOM001-CPU-SEED-COLLISION-CHECK.json';env={**os.environ,'PYTHONUTF8':'1','PYTHONPATH':str(r)}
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
 mark('prior-serial-tier50','waiting','PID33904')
 if psutil.pid_exists(33904):
  p=psutil.Process(33904);assert 'python' in p.name().lower();p.wait(timeout=10800)
 prior=[json.loads(x) for x in (q/'tier50-cpu-local-queue.jsonl').read_text(encoding='utf-8').splitlines()];assert prior[-1]['stage']=='queue' and prior[-1]['status']=='complete','prior tier50 campaign needs attention; no concurrency'
 mark('prior-serial-tier50','passed')
 clean();assert not any(x.exists() for x in (junit,freeze,out,seed));assert 'PYTEST_ADDOPTS' not in env and 'PYTEST_PLUGINS' not in env
 execute('hom001-seed-audit',[str(q/'hom001-native-scaling-seed-check.py'),str(research),r'F:\MHRN',str(q)],600)
 execute('pytest-hom001-0a929268',['-m','pytest','-q','tests',f'--junitxml={junit}'],900)
 suites=ET.parse(junit).getroot().findall('.//testsuite');counts={k:sum(int(x.get(k,'0')) for x in suites) for k in ('tests','errors','failures','skipped')};assert counts=={'tests':3065,'errors':0,'failures':0,'skipped':75},counts
 dirty=git('status','--porcelain').decode().splitlines()
 if dirty:
  assert all(x.strip()=='M tests/test_baseline.json' for x in dirty),dirty
  assert (r/'tests/test_baseline.json').read_bytes().replace(b'\r\n',b'\n')==git('show','HEAD:tests/test_baseline.json').replace(b'\r\n',b'\n')
  subprocess.run(['git','-C',str(r),'restore','--','tests/test_baseline.json'],check=True)
 clean();mark('source-bound-regression','passed',str(counts))
 for name,module,args in [('black','black',['--check','src','tests','scripts']),('ruff','ruff',['check','src','tests','scripts']),('mypy','mypy',['src']),('pyright','pyright',[])]:
  current=env['PYTHONPATH'];env['PYTHONPATH']=str(q/'lint-tooling');execute('hom001-'+name,['-m',module,*args],900);env['PYTHONPATH']=current
 clean();execute('hom001-freeze-0a929268',['-m','src.research.hom_synaptic_scaling_runner','freeze','--junit',str(junit),'--commit',head,'--out',str(freeze),'--seed-check',str(seed)],900)
 sha=hashlib.sha256(freeze.read_bytes()).hexdigest();packet=json.loads(freeze.read_bytes());assert packet['protocol_sha256']=='51a018454af90f5fc571ed68f08fc6bc9a757fb9230df05f1a17c0927970c78e' and packet['verification']['commit']==head
 assert psutil.virtual_memory().available>=4*1024**3 and shutil.disk_usage(q).free>=8*1024**3
 with urllib.request.urlopen('http://127.0.0.1:8767/api/status',timeout=10) as response: status=json.load(response)
 assert status['status']=='idle' and status['experiment']['active'] is False and status['experiment_state']['active_session'] is None
 clean();mark('frozen','passed',sha)
 execute('hom001-run-0a929268',['-m','src.research.hom_synaptic_scaling_runner','run','--frozen',str(freeze),'--sha256',sha,'--output',str(out)],2100)
 result=json.loads((out/'analysis.json').read_bytes());assert result['complete_arms']==36 and result['native_ticks']==64800 and result['evidence_promoted'] is False
 mark('measurement','complete',str(result['all_primary_requirements_met']));execute('hom001-independent-recount',[str(q/'hom001-native-scaling-independent-recount.py'),str(q)],600)
 mark('queue','complete','Native synaptic scaling and independent raw spike/weight recount complete.')
except BaseException as e:
 mark('queue','failed',repr(e));raise
