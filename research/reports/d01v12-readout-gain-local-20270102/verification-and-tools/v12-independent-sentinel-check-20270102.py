import pathlib,runpy,json
from dataclasses import asdict
from src.playground.native_hidden_coincidence import initialize,NativeStimulus,build_circuit
from src.research import d01_v12_readout_gain_plan as p
from src.research.d01_v11_learned_gain_plan import wiring
from src.research.d01_v11_learned_gain_runner import native_row
q=pathlib.Path(__file__).parent
i=runpy.run_path(str(q/'d01-v12-independent-recount-DRAFT-20270102.py'))
for h,seed in zip(p.protocol()['schedule_hashes'],p.SEEDS,strict=True):
    bank=i['schedule'](seed)
    assert h=={'seed':seed,'wiring':i['dig'](i['graph'](seed,'partial-1')),'baseline':i['dig']([{'epoch':e,'stimulus':st}for e,st in i['training'](seed)]),'banks':i['dig'](bank),'shuffle':i['dig'](i['reward_order'](seed)),'context_schedule':[p.COUNTS[x%3]for x in range(160)]}
    for arm in p.CALIBRATIONS:
        exp=[0]*4
        for batch in range(20):
            latest=[(seed+j+batch*3)%(24 if batch<4 else 12)for j in range(4)]
            labels=p.allocate(seed,arm,batch,tuple(latest),tuple(exp))
            assert list(labels)==i['allocate'](seed,arm,batch,latest,exp)
            for k in labels:exp[k]+=1
seed=99999242;s=initialize(seed);assert json.loads(s.snapshot())==i['init'](seed);c=build_circuit(s,hidden_wiring=wiring(seed),sensor_delay=4)
h={'edges':[[str(a),str(b)]for a,b in c.edges],'input_order':[str(n)for v in c.inputs for rail in v for n in rail], 'hidden_groups':[[str(n)for n in group]for group in c.hidden],'hidden_order':[str(n)for group in c.hidden for n in group],'output_groups':[[str(n)for n in group]for group in c.outputs],'output_order':[str(n)for group in c.outputs for n in group],'neuron_ids':[str(n)for n in c.network.neurons]}
st=NativeStimulus(0,1,(0,None,1,None),(0,None,2,None));wire=json.loads(json.dumps(asdict(st)))
for train in (True,False):
    after,row=native_row(s,st,lambda n:2,train=train);result=i['check_row'](json.loads(json.dumps(row)),json.loads(s.snapshot()),wire,2.,h,train);assert result[0]==json.loads(after.snapshot())and result[1]==2
for high,blind in ((False,False),(True,False),(True,True)):
    t=i['table'](high,blind);m=p.GainTable(high_tie=high,blind=blind)
    for n,a,z in [(2,1,-1),(2,2,1),(3,0,1),(4,2,-1),(2,1,1),(2,2,-1)]:
        i['update'](t,n,a,z);m.update(n,a,z);assert i['snapshot'](t)==m.snapshot()
print('All 12 schedule hashes, 480 synthetic batch allocations, two nonformal native rows and three tie/control table fixtures independently matched.')
print('canonical plan SHA',p.base.digest(p.protocol()))
