import pathlib,runpy,json
from dataclasses import asdict
from src.playground.native_hidden_coincidence import initialize,NativeStimulus,build_circuit
from src.research import d01_v11_learned_gain_plan as p
from src.research.d01_v11_learned_gain_runner import native_row
q=pathlib.Path(__file__).parent
i=runpy.run_path(str(q/'d01-v11-independent-recount-DRAFT-20270102.py'))
for h,seed in zip(p.protocol()['schedule_hashes'],p.SEEDS,strict=True):
    probes,hold=i['schedule'](seed)
    assert h=={'seed':seed,'wiring':i['dig'](i['graph'](seed,'partial-1')),'training':i['dig']([{'epoch':e,'stimulus':st} for e,st in i['training'](seed)]),'probes':i['dig'](probes),'holdout':{k:i['dig'](v) for k,v in hold.items()},'shuffle':i['dig'](i['reward_order'](seed))}
seed=99999241;s=initialize(seed);assert json.loads(s.snapshot())==i['init'](seed)
c=build_circuit(s,hidden_wiring=p.wiring(seed),sensor_delay=4)
h={'edges':[[str(a),str(b)] for a,b in c.edges],'input_order':[str(n) for v in c.inputs for rail in v for n in rail],
   'hidden_groups':[[str(n) for n in group] for group in c.hidden],'hidden_order':[str(n) for group in c.hidden for n in group],
   'output_groups':[[str(n) for n in group] for group in c.outputs],'output_order':[str(n) for group in c.outputs for n in group],'neuron_ids':[str(n) for n in c.network.neurons]}
st=NativeStimulus(0,1,(0,None,1,None),(0,None,2,None));wire=json.loads(json.dumps(asdict(st)))
for train in (True,False):
    after,row=native_row(s,st,lambda n:2,train=train)
    result=i['check_row'](json.loads(json.dumps(row)),json.loads(s.snapshot()),wire,2.,h,train)
    assert result[0]==json.loads(after.snapshot()) and result[1]==2
t=i['table']();m=p.GainTable()
for n,a,z in [(2,1,-1),(2,2,1),(3,0,1),(4,2,-1)]:
    i['update'](t,n,a,z);m.update(n,a,z)
    assert i['snapshot'](t)==m.snapshot()
print('12 independently reconstructed formal schedule hashes; two non-formal native sentinel rows and independent credit table passed.')