import pathlib,subprocess,sys,json,datetime,os,hashlib,shutil,urllib.request
from xml.etree import ElementTree as ET
import psutil
r=pathlib.Path(sys.argv[1]);q=pathlib.Path(sys.argv[2]);head='c1a1d2e4bc8234b419ac0f6689dade6dfeaa01c7'; log=q/'tier50-cache-queue-c1a1d2e4.jsonl'; junit=q/'pytest-tier50-cache-c1a1d2e4.junit.xml'; freeze=q/'tier50-cache-frozen-c1a1d2e4.json'; out=q/'EXP-LOCAL-TIER50-CACHE-V2-20270102'; seed=q/'TIER50-CACHE-V2-CPU-SEED-COLLISION-CHECK.json';env={**os.environ,'PYTHONUTF8':'1','PYTHONPATH':str(r)}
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
def check_server():
 with urllib.request.urlopen('http://127.0.0.1:8767/api/status',timeout=10) as response: status=json.load(response)
 with urllib.request.urlopen('http://127.0.0.1:8767/api/experiment/resources',timeout=10) as response: resources=json.load(response)
 assert status['status']=='idle' and status['experiment']['active'] is False and status['experiment_state']['active_session'] is None and resources['status']=='idle' and not resources['active']
try:
 prior=[json.loads(x) for x in (q/'branch-v4c2-tier50-hom-integration-queue.jsonl').read_text(encoding='utf-8').splitlines()];assert prior[-1]['stage']=='queue' and prior[-1]['status']=='complete'
 assert subprocess.check_output(['git','-C',r'F:\MHRN','rev-parse','HEAD'],text=True).strip()=='8935119e2c0b693143b8183828c2483818f169fe'
 assert not subprocess.check_output(['git','-C',r'F:\MHRN','status','--porcelain']).strip();check_server();clean();assert not any(x.exists() for x in (junit,freeze,out));assert 'PYTEST_ADDOPTS' not in env and 'PYTEST_PLUGINS' not in env
 execute('pytest-tier50-cache-c1a1d2e4',['-m','pytest','-q','tests',f'--junitxml={junit}'],1000)
 suites=ET.parse(junit).getroot().findall('.//testsuite');counts={k:sum(int(x.get(k,'0')) for x in suites) for k in ('tests','errors','failures','skipped')};assert counts=={'tests':3067,'errors':0,'failures':0,'skipped':75},counts
 dirty=git('status','--porcelain').decode().splitlines()
 if dirty:
  assert all(x.strip()=='M tests/test_baseline.json' for x in dirty),dirty
  assert (r/'tests/test_baseline.json').read_bytes().replace(b'\r\n',b'\n')==git('show','HEAD:tests/test_baseline.json').replace(b'\r\n',b'\n')
  subprocess.run(['git','-C',str(r),'restore','--','tests/test_baseline.json'],check=True)
 clean();mark('source-bound-regression','passed',str(counts))
 for name,module,args in [('black','black',['--check','src','tests','scripts']),('ruff','ruff',['check','src','tests','scripts']),('mypy','mypy',['src']),('pyright','pyright',[])]:
  current=env['PYTHONPATH'];env['PYTHONPATH']=str(q/'lint-tooling');execute('tier50-cache-c1a1d2e4-'+name,['-m',module,*args],900);env['PYTHONPATH']=current
 execute('tier50-cache-c1a1d2e4-publication',['scripts/build_publication_edition.py','--check'],900)
 execute('tier50-cache-c1a1d2e4-governance',['scripts/audit_document_governance.py','--strict-review'],900)
 clean();execute('tier50-cache-freeze-c1a1d2e4',['-m','src.research.tier50_cache_comparison_runner','freeze','--junit',str(junit),'--commit',head,'--out',str(freeze),'--seed-check',str(seed)],900)
 sha=hashlib.sha256(freeze.read_bytes()).hexdigest();packet=json.loads(freeze.read_bytes());assert packet['protocol_sha256']=='28246b743018b94c692fcad9e7cd130487b61a0a33ae897632c84a5c522ce490' and packet['verification']['commit']==head
 assert psutil.virtual_memory().available>=4*1024**3 and shutil.disk_usage(q).free>=8*1024**3
 check_server();clean();mark('frozen','passed',sha)
 execute('tier50-cache-run-c1a1d2e4',['-m','src.research.tier50_cache_comparison_runner','run','--frozen',str(freeze),'--sha256',sha,'--output',str(out)],2000)
 result=json.loads((out/'analysis.json').read_bytes());assert result['complete_arms']==24 and result['measured_ticks']==6144 and result['warmup_ticks']==768 and result['evidence_promoted'] is False
 mark('benchmark','complete',str(result['predeclared_optimization_criterion_met']));execute('tier50-cache-independent-recount-c1a1d2e4',[str(q/'tier50-cache-v2-independent-recount-20270102.py'),str(out),str(q/'TIER50-CACHE-V2-RAW-RECOUNT-20270102.json')],600)
 mark('queue','complete','Native exact parity and measured cache comparison independently recounted; no EVID or release.')
except BaseException as e:
 mark('queue','failed',repr(e));raise