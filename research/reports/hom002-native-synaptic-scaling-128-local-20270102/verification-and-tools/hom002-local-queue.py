import pathlib,subprocess,sys,json,datetime,os,hashlib,shutil,urllib.request
from xml.etree import ElementTree as ET
import psutil
r,q=map(pathlib.Path,sys.argv[1:]);head='d5a16b078eb85cb21cf99ac7d7a68476adc10efc';log=q/'hom002-local-queue.jsonl';junit=q/'pytest-hom002.junit.xml';freeze=q/'hom002-frozen.json';out=q/'EXP-LOCAL-HOM002-SYN-SCALING-128-20270102';seed=q/'HOM002-CPU-SEED-COLLISION-CHECK.json';env={**os.environ,'PYTHONUTF8':'1','PYTHONPATH':str(r)}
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
 prior=[json.loads(line)for line in(q/'d01-v5-local-queue-74dc2271.jsonl').read_text(encoding='utf-8').splitlines()];assert prior[-1]['stage']=='queue' and prior[-1]['status']=='complete';mark('prior-v5','passed')
 clean();check_server();assert not any(x.exists()for x in(junit,freeze,out));assert 'PYTEST_ADDOPTS' not in env and 'PYTEST_PLUGINS' not in env
 execute('pytest-hom002',['-m','pytest','-q','tests',f'--junitxml={junit}'],1000)
 suites=ET.parse(junit).getroot().findall('.//testsuite');counts={k:sum(int(x.get(k,'0')) for x in suites)for k in('tests','errors','failures','skipped')};assert counts=={'tests':3078,'errors':0,'failures':0,'skipped':75},counts
 dirty=git('status','--porcelain').decode().splitlines()
 if dirty:
  assert all(x.strip()=='M tests/test_baseline.json' for x in dirty),dirty
  assert (r/'tests/test_baseline.json').read_bytes().replace(b'\r\n',b'\n')==git('show','HEAD:tests/test_baseline.json').replace(b'\r\n',b'\n');subprocess.run(['git','-C',str(r),'restore','--','tests/test_baseline.json'],check=True)
 clean();mark('source-bound-regression','passed',str(counts))
 for name,module,args in [('black','black',['--check','src','tests','scripts']),('ruff','ruff',['check','src','tests','scripts']),('mypy','mypy',['src']),('pyright','pyright',[])]:
  current=env['PYTHONPATH'];env['PYTHONPATH']=str(q/'lint-tooling');execute('hom002-'+name,['-m',module,*args],900);env['PYTHONPATH']=current
 execute('hom002-publication',['scripts/build_publication_edition.py','--check'],900);execute('hom002-governance',['scripts/audit_document_governance.py','--strict-review'],900)
 clean();execute('hom002-freeze',['-m','src.research.hom2_scaling_runner','freeze','--junit',str(junit),'--commit',head,'--out',str(freeze),'--seed-check',str(seed)],900)
 sha=hashlib.sha256(freeze.read_bytes()).hexdigest();packet=json.loads(freeze.read_bytes());assert packet['protocol_sha256']=='6a2b10ab97a48638566bc0826d357572ae08e4af53fbfb8c51430ead3ac34b3e' and packet['verification']['commit']==head
 assert psutil.virtual_memory().available>=4*1024**3 and shutil.disk_usage(q).free>=8*1024**3;check_server();clean();mark('frozen','passed',sha)
 execute('hom002-run',['-m','src.research.hom2_scaling_runner','run','--frozen',str(freeze),'--sha256',sha,'--output',str(out)],3000)
 result=json.loads((out/'analysis.json').read_bytes());assert result['complete_arms']==36 and result['native_ticks']==64800 and result['evidence_promoted'] is False;mark('experiment','complete',str(result['all_primary_requirements_met']));execute('hom002-independent-recount',[str(q/'hom002-scaling-independent-recount-20270102.py'),str(q)],1200);mark('queue','complete','HOM002 native 128-cell and independent raw recount complete; no EVID or release.')
except BaseException as e:
 mark('queue','failed',repr(e));raise
