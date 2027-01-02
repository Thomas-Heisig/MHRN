import sys,pathlib,math,json
from dataclasses import replace
from src.research import d01_v10_native_event_gain_plan as p
from src.research import d01_v10_native_event_gain_runner as r
from src.playground.native_hidden_coincidence import initialize,build_circuit
q=pathlib.Path(sys.argv[1]);s=(q/'d01-v10-independent-recount-fullraw-DRAFT-20270102.py').read_text(encoding='utf-8')
p.SEEDS=(99999251,99999252)
seed=p.SEEDS[0];state=replace(initialize(seed),episode=4*81);case=p.training(seed)[state.episode];labels=p.random_labels(seed)
after,row=r.train_row(state,case,'partial-1','matched',labels,(),1.0)
row=json.loads(json.dumps(row));scope={}
exec(s[s.index('def avail('):s.index('for ss,x in zip(')],scope)
# independent gain function uses only observed inputs.
exec(s[s.index('def trace('):s.index('for v,arm in matrix:')],scope)
scope['math']=math
scope['stim']=lambda a,b,aa,bb: {'a':a,'b':b,'offsets_a':aa,'offsets_b':bb}
c=build_circuit(state,hidden_wiring=p.wiring(seed,'partial-1'),sensor_delay=4)
inp=[str(n)for var in c.inputs for rail in var for n in rail]
edges=[(str(a),str(b))for a,b in c.edges]
assert scope['native_gate'](row,inp,edges[:128],edges[128:],row['stimulus'],'matched',1.0)==2.
steps=[set(x)for x in row['commitment']['spikes']]
tr=[scope['trace'](steps,a,b)for a,b in edges[128:]]
assert all(math.isclose(a,b,abs_tol=1e-12,rel_tol=0)for a,b in zip(row['eligibility'],tr,strict=True))
assert after.episode==state.episode+1
print('Sentinel independent native gate delivery/queue accounting and eligibility recount passed')
