from pathlib import Path
import sys,json,hashlib,subprocess
root=Path.cwd(); sys.path.insert(0,str(root))
from scripts import empirical_campaign as ec
from src.dashboard.experiment_workflow import ExperimentWorkflowService
planpath=Path(sys.argv[1]).resolve(); expected=sys.argv[2]; assert hashlib.sha256(planpath.read_bytes()).hexdigest()==expected
p=json.loads(planpath.read_bytes()); assert ec.source_receipt()==p['source'] and not subprocess.check_output(['git','status','--porcelain'],cwd=root).strip(); assert p['body']['protocol']=='sustained_activity_stability_v2' and p['body']['seeds']==list(range(101,111)) and p['body']['ticks']==100000
assert not (root/'research/experiments'/p['body']['experiment_id']).exists()
service=ExperimentWorkflowService(root/'research',ai_backend=None,resource_monitor=None)
result=service.run_science(p['body'],seeds=tuple(p['body']['seeds']))
with (planpath.parent/'workflow-result.json').open('x',encoding='utf-8') as f: json.dump(result,f,indent=2,sort_keys=True,allow_nan=False); f.write('\n')
print('Official registered SINGLE workflow completed',result.get('experiment_id'),flush=True)
