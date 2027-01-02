import pathlib,subprocess,sys,json,datetime,os,hashlib,shutil,urllib.request
from xml.etree import ElementTree as ET
import psutil
r=pathlib.Path(sys.argv[1]);q=pathlib.Path(sys.argv[2]);head='74dc22717f12db92717a6db1d7736444fe0f5cf8';log=q/'d01-v5-local-queue-74dc2271.jsonl';junit=q/'pytest-d01-v5-74dc2271.junit.xml';freeze=q/'d01-v5-frozen-74dc2271.json';out=q/'EXP-LOCAL-D01V5-CREDIT-20270102';seed=q/'D01V5-CPU-SEED-COLLISION-CHECK.json';env={**os.environ,'PYTHONUTF8':'1','PYTHONPATH':str(r)}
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
 mark('prior-cache-v2','waiting','PID37676')
 if psutil.pid_exists(37676):
  p=psutil.Process(37676);assert any('tier50-cache-queue-c1a1d2e4.py' in x for x in p.cmdline());p.wait(timeout=7200)
 prior=[json.loads(line) for line in (q/'tier50-cache-queue-c1a1d2e4.jsonl').read_text(encoding='utf-8').splitlines()];assert prior[-1]['stage']=='queue' and prior[-1]['status'] in ('complete','failed'),prior[-1];mark('prior-cache-v2','passed','Previous queue terminated: '+prior[-1]['status']+'; independent science can continue')
 check_server();assert psutil.virtual_memory().available>=4*1024**3 and shutil.disk_usage(q).free>=8*1024**3
 clean();assert not any(x.exists()for x in (junit,freeze,out));assert 'PYTEST_ADDOPTS' not in env and 'PYTEST_PLUGINS' not in env
 execute('pytest-d01-v5-74dc2271',['-m','pytest','-q','tests',f'--junitxml={junit}'],1000)
 suites=ET.parse(junit).getroot().findall('.//testsuite');counts={k:sum(int(x.get(k,'0')) for x in suites)for k in ('tests','errors','failures','skipped')};assert counts=={'tests':3081,'errors':0,'failures':0,'skipped':75},counts
 dirty=git('status','--porcelain').decode().splitlines()
 if dirty:
  assert all(x.strip()=='M tests/test_baseline.json' for x in dirty),dirty
  assert (r/'tests/test_baseline.json').read_bytes().replace(b'\r\n',b'\n')==git('show','HEAD:tests/test_baseline.json').replace(b'\r\n',b'\n');subprocess.run(['git','-C',str(r),'restore','--','tests/test_baseline.json'],check=True)
 clean();mark('source-bound-regression','passed',str(counts))
 for name,module,args in [('black','black',['--check','src','tests','scripts']),('ruff','ruff',['check','src','tests','scripts']),('mypy','mypy',['src']),('pyright','pyright',[])]:
  current=env['PYTHONPATH'];env['PYTHONPATH']=str(q/'lint-tooling');execute('d01-v5-74dc2271-'+name,['-m',module,*args],900);env['PYTHONPATH']=current
 execute('d01-v5-74dc2271-publication',['scripts/build_publication_edition.py','--check'],900);execute('d01-v5-74dc2271-governance',['scripts/audit_document_governance.py','--strict-review'],900)
 clean();execute('d01-v5-freeze-74dc2271',['-m','src.research.d01_credit_allocation_runner','freeze','--junit',str(junit),'--commit',head,'--out',str(freeze),'--seed-check',str(seed)],900)
 sha=hashlib.sha256(freeze.read_bytes()).hexdigest();packet=json.loads(freeze.read_bytes());assert packet['protocol_sha256']=='525cfff6efe85bd285843e0fc536dfd29498c47ddda779515574a55cf1ec380f' and packet['verification']['commit']==head
 assert psutil.virtual_memory().available>=4*1024**3 and shutil.disk_usage(q).free>=8*1024**3;check_server();clean();mark('frozen','passed',sha)
 execute('d01-v5-run-74dc2271',['-m','src.research.d01_credit_allocation_runner','run','--frozen',str(freeze),'--sha256',sha,'--output',str(out)],3000)
 if (out/'guard-failed.json').exists():
  assert not (out/'analysis.json').exists() and not list((out/'arms').glob('*'))
  execute('d01-v5-independent-recount-74dc2271',[str(q/'d01-v5-independent-recount-fullraw-20270102.py'),str(out),str(q/'D01V5-RAW-RECOUNT-20270102.json')],1200);mark('queue','guard_failed_no_learning','Independent guard failed; no training was performed.')
 else:
  result=json.loads((out/'analysis.json').read_bytes());assert result['complete_arms']==168 and result['evidence_promoted'] is False;mark('experiment','complete',str(result['all_primary_requirements_met']));execute('d01-v5-independent-recount-74dc2271',[str(q/'d01-v5-independent-recount-fullraw-20270102.py'),str(out),str(q/'D01V5-RAW-RECOUNT-20270102.json')],1600);mark('queue','complete','Native V5 and independent recount complete; no EVID or release.')
except BaseException as e:
 mark('queue','failed',repr(e));raise