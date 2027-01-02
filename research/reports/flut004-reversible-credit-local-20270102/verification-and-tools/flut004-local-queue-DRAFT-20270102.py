"""Serial full QA then one-use FLUT004 CPU reference, then independent recount."""
import pathlib,subprocess,sys,json,datetime,os,hashlib,shutil,urllib.request
from xml.etree import ElementTree as ET
import psutil

repo,q=map(pathlib.Path,sys.argv[1:]);head='5a991c825cf6e31d06f723a43739781ee788661e'
log=q/'flut004-local-queue-20270102.jsonl'
junit=q/'pytest-flut004-5a991c82.junit.xml'
freeze=q/'flut004-frozen-5a991c82-20270102.json'
out=q/'EXP-LOCAL-FLUT004-CPU-REFERENCE-20270102'
seed=q/'FLUT004-CPU-SEED-COLLISION-CHECK.json'
runner=q/'flut004-reference-runner-DRAFT-20270102.py'
checker=q/'flut004-independent-recount-DRAFT-20270102.py'
qa=q/'flut004-qa-source-receipt.json'
env={**os.environ,'PYTHONUTF8':'1','PYTHONPATH':str(repo)}
sha=lambda b:hashlib.sha256(b).hexdigest()

def mark(stage,status,detail=''):
    with log.open('a',encoding='utf-8') as f:f.write(json.dumps({'stage':stage,'status':status,'detail':detail,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')

def git(*a):return subprocess.check_output(['git','-C',str(repo),*a],stderr=subprocess.PIPE)

def clean():assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain').strip()

def execute(name,args,timeout,lint=False):
    mark(name,'started')
    with (q/(name+'.out.log')).open('xb') as stdout,(q/(name+'.err.log')).open('xb') as stderr:
        result=subprocess.run([sys.executable,*args],cwd=repo,env={**env,'PYTHONPATH':str(q/'lint-tooling')if lint else str(repo)},stdout=stdout,stderr=stderr,timeout=timeout)
    if result.returncode:raise RuntimeError(f'{name} exit={result.returncode}')
    mark(name,'passed')

def check_server():
    def get(path):
        with urllib.request.urlopen('http://127.0.0.1:8767'+path,timeout=15) as response:return json.load(response)
    status=get('/api/status');resources=get('/api/experiment/resources');gate=get('/api/gate/status')
    assert status['status']=='idle' and status['experiment']['active'] is False and status['experiment_state']['active_session'] is None
    assert resources['status']=='idle' and not resources['active']
    assert gate['local_verification']['status']=='local_verified' and gate['local_verification']['required_nodes_passed']==110

try:
    prior=json.loads((q/'branch-local-gate-footer-candidate-receipt.json').read_bytes());assert prior['all_finished']
    # Unconditionally wait until preceding V12 run AND independent raw recount finished.
    stages=[json.loads(line) for line in (q/'d01-v12-local-queue-b6edc395.jsonl').read_text(encoding='utf-8').splitlines()]
    assert stages[-1]['stage']=='queue' and stages[-1]['status']=='complete'
    assert any(x['stage']=='d01-v12-independent-recount-b6edc395' and x['status']=='passed' for x in stages)
    assert (q/'D01V12-RAW-RECOUNT-20270102.json').is_file()
    check_server();clean();assert not any(x.exists() for x in (junit,freeze,out,qa))
    assert sha(seed.read_bytes())=='301a68d348b94ed599bfe0d5ce883d59127b9e38d3f4c4521dd452f64488188c'
    assert sha(runner.read_bytes())=='e53df279607c7aa8e3cbb9eaca50a5fb123e9ec18503e5b7213cfe0b12960821'
    assert sha(checker.read_bytes())=='fb21e35783ee52056c7d5ab53038a2a5b3f7c1755b35d36bf7f466d7c62f6219'
    assert psutil.virtual_memory().available>=4*1024**3 and shutil.disk_usage(q).free>=8*1024**3
    assert 'PYTEST_ADDOPTS' not in env and 'PYTEST_PLUGINS' not in env
    execute('pytest-flut004-5a991c82',['-m','pytest','-q','tests',f'--junitxml={junit}'],1000)
    suites=ET.parse(junit).getroot().findall('.//testsuite')
    counts={k:sum(int(x.get(k,'0')) for x in suites) for k in ('tests','errors','failures','skipped')}
    assert counts=={'tests':3113,'errors':0,'failures':0,'skipped':75},counts
    dirty=git('status','--porcelain').decode().splitlines()
    if dirty:
        assert all(x.strip()=='M tests/test_baseline.json' for x in dirty),dirty
        assert (repo/'tests/test_baseline.json').read_bytes().replace(b'\r\n',b'\n')==git('show','HEAD:tests/test_baseline.json').replace(b'\r\n',b'\n')
        subprocess.run(['git','-C',str(repo),'restore','--','tests/test_baseline.json'],check=True)
    clean()
    for name,module,args in [('black','black',['--check','src','tests','scripts']),('ruff','ruff',['check','src','tests','scripts']),('mypy','mypy',['src']),('pyright','pyright',[])]:
        execute('flut004-5a991c82-'+name,['-m',module,*args],900,True)
    execute('flut004-5a991c82-publication',['scripts/build_publication_edition.py','--check'],900)
    execute('flut004-5a991c82-governance',['scripts/audit_document_governance.py','--strict-review'],900)
    clean();check_server()
    with qa.open('x',encoding='utf-8') as f:json.dump({'source_commit':head,'junit_sha256':sha(junit.read_bytes()),'all_passed':True,'checks':['pytest','black','ruff','mypy','pyright','publication','governance'],'counts':counts},f,indent=2)
    execute('flut004-freeze-5a991c82',[str(runner),'freeze',str(repo),str(freeze),str(junit),str(seed),str(qa)],600)
    digest=sha(freeze.read_bytes());mark('frozen','passed',digest)
    check_server();clean()
    execute('flut004-reference-run-5a991c82',[str(runner),'run',str(repo),str(freeze),digest,str(out)],900)
    assert sha(checker.read_bytes())=='fb21e35783ee52056c7d5ab53038a2a5b3f7c1755b35d36bf7f466d7c62f6219'
    execute('flut004-independent-recount-5a991c82',[str(checker),str(out),str(q/'FLUT004-RAW-RECOUNT-20270102.json')],1200)
    mark('queue','complete','CPU reference and independent raw recount; no native SNN claim or EVID')
except BaseException as e:
    mark('queue','failed',repr(e));raise
