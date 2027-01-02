import pathlib,subprocess,sys,json,datetime,os,hashlib,shutil,urllib.request
from xml.etree import ElementTree as ET
import psutil
r=pathlib.Path(sys.argv[1]);q=pathlib.Path(sys.argv[2]);head='172f03ebc974de68acbf8e62148f111491687b1a';log=q/'d01v4c1-local-queue.jsonl';junit=q/'pytest-d01v4c1-172f03eb.junit.xml';freeze=q/'d01v4c1-frozen-172f03eb.json';out=q/'EXP-LOCAL-D01V4C1-CALIBRATION-20270102';seed=q/'D01V4C-PROPOSED-SEED-COLLISION-CHECK.json';env={**os.environ,'PYTHONUTF8':'1','PYTHONPATH':str(r)}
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
 mark('branch-integration-qa','waiting','PID33380')
 if psutil.pid_exists(33380):
  p=psutil.Process(33380);assert 'python' in p.name().lower();p.wait(timeout=2400)
 branch=[json.loads(x) for x in (q/'branch-v4c-repaired-qa-queue.jsonl').read_text(encoding='utf-8').splitlines()];assert branch[-1]['stage']=='queue' and branch[-1]['status']=='complete','branch integration QA did not complete successfully'
 prior=json.loads((q/'D01V4C0-RECOUNT-20270102.json').read_bytes());assert prior['status']=='MATCHED_ACTIVITY_OPPORTUNITY' and prior['selected']=='partial-1' and not prior['confirmation_seed_data_opened'];assert (q/'staged-archive-d01v4c0-20270102'/'archive-index.json').is_file();mark('prior-calibration-complete','passed','fixed partial-1')
 clean();assert not any(x.exists() for x in (junit,freeze,out));assert 'PYTEST_ADDOPTS' not in env and 'PYTEST_PLUGINS' not in env
 execute('pytest-d01v4c1-172f03eb',['-m','pytest','-q','tests',f'--junitxml={junit}'],900)
 suites=ET.parse(junit).getroot().findall('.//testsuite');counts={k:sum(int(x.get(k,'0')) for x in suites) for k in ('tests','errors','failures','skipped')};assert counts=={'tests':3062,'errors':0,'failures':0,'skipped':75},counts
 dirty=git('status','--porcelain').decode().splitlines()
 if dirty:
  assert all(x.strip()=='M tests/test_baseline.json' for x in dirty),dirty
  assert (r/'tests/test_baseline.json').read_bytes().replace(b'\r\n',b'\n')==git('show','HEAD:tests/test_baseline.json').replace(b'\r\n',b'\n')
  subprocess.run(['git','-C',str(r),'restore','--','tests/test_baseline.json'],check=True)
 clean();mark('source-bound-regression','passed',str(counts))
 for name,module,args in [('black','black',['--check','src','tests','scripts']),('ruff','ruff',['check','src','tests','scripts']),('mypy','mypy',['src']),('pyright','pyright',[])]:
  current=env['PYTHONPATH'];env['PYTHONPATH']=str(q/'lint-tooling');execute('v4c1-'+name,['-m',module,*args],900);env['PYTHONPATH']=current
 clean();execute('v4c1-freeze-172f03eb',['-m','src.research.d01_partial_topology_confirmation_runner','freeze','--junit',str(junit),'--commit',head,'--out',str(freeze),'--seed-check',str(seed),'--calibration',str(q/'D01V4C0-RECOUNT-20270102.json')],900)
 sha=hashlib.sha256(freeze.read_bytes()).hexdigest();packet=json.loads(freeze.read_bytes());assert packet['protocol_sha256']=='fff88c67d1c037944bf87c2196d2a95603da1866302c2308feccb536b024f593' and packet['verification']['commit']==head
 assert psutil.virtual_memory().available>=4*1024**3 and shutil.disk_usage(q).free>=8*1024**3
 with urllib.request.urlopen('http://127.0.0.1:8767/api/status',timeout=10) as response: status=json.load(response)
 assert status['status']=='idle' and status['experiment']['active'] is False and status['experiment_state']['active_session'] is None
 clean();mark('frozen','passed',sha)
 execute('v4c1-run-172f03eb',['-m','src.research.d01_partial_topology_confirmation_runner','run','--frozen',str(freeze),'--sha256',sha,'--output',str(out)],2100)
 result=json.loads((out/'analysis.json').read_bytes());assert result['complete_arms']==36 and result['complete_probes']==3456 and result['confirmation_activity_run'] is True and result['learning_run'] is False and result['evidence_promoted'] is False
 mark('calibration','complete',result['status']);execute('d01v4c1-independent-recount',[str(q/'d01v4c1-independent-recount.py'),str(q)],600)
 mark('queue','complete','Independent activity confirmation and hidden-spike recount complete; no learning run.')
except BaseException as e:
 mark('queue','failed',repr(e));raise