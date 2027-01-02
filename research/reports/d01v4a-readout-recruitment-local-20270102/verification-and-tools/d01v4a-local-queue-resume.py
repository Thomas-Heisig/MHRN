import pathlib,subprocess,sys,json,datetime,os,hashlib,shutil,urllib.request
from xml.etree import ElementTree as ET
import psutil
r=pathlib.Path(sys.argv[1]);q=pathlib.Path(sys.argv[2]);head='4c2391012fcc219810d7a1d4e2141c8e13b3da4f';log=q/'d01v4a-local-queue-resume.jsonl';junit=q/'pytest-d01v4a-4c239101.junit.xml';freeze=q/'d01v4a-frozen-4c239101.json';out=q/'EXP-LOCAL-D01V4A-RECRUITMENT-20270102';seed=q/'D01V4-PROPOSED-SEED-COLLISION-CHECK.json';env={**os.environ,'PYTHONUTF8':'1','PYTHONPATH':str(r)}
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
 clean();assert not freeze.exists() and not out.exists();old=[json.loads(x) for x in (q/'d01v4a-local-queue.jsonl').read_text(encoding='utf-8').splitlines()];passed={x['stage'] for x in old if x['status']=='passed'};assert {'pytest-d01v4a-4c239101','source-bound-regression','v4a-black','v4a-ruff','v4a-mypy'}<=passed and old[-1]['detail']=="RuntimeError('v4a-pyright exit=1')"
 suites=ET.parse(junit).getroot().findall('.//testsuite');counts={k:sum(int(x.get(k,'0')) for x in suites) for k in ('tests','errors','failures','skipped')};assert counts=={'tests':3053,'errors':0,'failures':0,'skipped':75}
 comp=json.loads((q/'V4A-PYRIGHT-SCOPE-COMPARISON.json').read_bytes());assert comp['canonical_ci_passed'] is True and comp['identical_main_and_v4a_broad_diagnostics'] is True and comp['broader_non_ci_src_diagnostics']==902 and all(hashlib.sha256((q/n).read_bytes()).hexdigest()==h for n,h in comp['hashes'].items())
 mark('verified-configured-local-gates','passed','2978 passed 75 conditional skips; black/ruff/mypy/configured pyright passed; broad legacy diagnostics identical open work')
 execute('v4a-freeze-4c239101',['-m','src.research.d01_readout_recruitment_runner','freeze','--junit',str(junit),'--commit',head,'--out',str(freeze),'--seed-check',str(seed)],900)
 sha=hashlib.sha256(freeze.read_bytes()).hexdigest();packet=json.loads(freeze.read_bytes());assert packet['protocol_sha256']=='ebece0554e138ed134113c3faa68b28957a3c06d5bdd3a976cb61fc7b4350648' and packet['verification']['commit']==head and packet['sentinel']['passed'] is True
 assert psutil.virtual_memory().available>=4*1024**3 and shutil.disk_usage(q).free>=8*1024**3
 with urllib.request.urlopen('http://127.0.0.1:8767/api/status',timeout=10) as response: status=json.load(response)
 assert status['status']=='idle' and status['experiment']['active'] is False and status['experiment_state']['active_session'] is None
 clean();mark('frozen','passed',sha)
 execute('v4a-run-4c239101',['-m','src.research.d01_readout_recruitment_runner','run','--frozen',str(freeze),'--sha256',sha,'--output',str(out)],7800)
 result=json.loads((out/'analysis.json').read_bytes());assert result['complete_arms']==360 and result['train_episodes']==172800 and result['holdout_episodes']==34560 and result['evidence_promoted'] is False
 mark('measurement','complete')
 execute('d01v4a-independent-recount',[str(q/'d01v4a-independent-recount.py'),str(q)],900)
 mark('queue','complete','Measurement and independent count complete; bounded interpretation and archive pending')
except BaseException as e:
 mark('queue','failed',repr(e));raise