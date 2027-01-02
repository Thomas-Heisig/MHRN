"""Independent V4c1 raw hidden-spike recount and exact calibration selection."""
from pathlib import Path
from fractions import Fraction
from statistics import median
import itertools,json,gzip,hashlib,sys
from src.playground.native_hidden_coincidence import initialize, build_circuit

Q=Path(sys.argv[1]);R=Q/'EXP-LOCAL-D01V4C1-CALIBRATION-20270102'
assert R.is_dir() and not (R/'invalid.json').exists()
sha=lambda b:hashlib.sha256(b).hexdigest()
dig=lambda x:sha(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
A=json.loads((R/'analysis.json').read_bytes());packet=json.loads((R/'frozen.json').read_bytes());plan=packet['protocol']
assert packet['protocol_sha256']=='fff88c67d1c037944bf87c2196d2a95603da1866302c2308feccb536b024f593'==dig(plan)
assert sha((R/'frozen.json').read_bytes())==A['frozen_sha256'] and sha((R/'seed-check.json').read_bytes())==packet['seed_receipt']['sha256']
assert A['source_commit']==packet['verification']['commit']
seeds=plan['confirmation_seeds'];variants={x['id'] for x in plan['variants']};variants=[x['id'] for x in plan['variants']];schedules={x['seed']:x for x in plan['seed_schedules']}
assert seeds==list(range(41801,41813)) and variants==['original','partial-1','random-100'] and plan['fixed_selected_variant']=='partial-1';assert sha((R/'calibration-recount.json').read_bytes())==plan['calibration_recount_sha256']==packet['calibration_receipt']['sha256']
raw={(x['variant'],x['seed']):x for x in A['raw_files']};assert len(raw)==36 and set(raw)==set(itertools.product(variants,seeds)) and {x.relative_to(R).as_posix() for x in (R/'arms').glob('*.jsonl.gz')}=={x['path'] for x in raw.values()}
probes=[]
for variant,s in itertools.product(variants,seeds):
    entry=raw[variant,s];path=R/entry['path'];data=path.read_bytes();assert len(data)==entry['bytes'] and sha(data)==entry['sha256'] and entry['probe_count']==96
    schedule=schedules[s];wire=schedule['wirings'][variant];wh=schedule['wiring_digests'][variant];assert dig(wire)==wh;assert sum(len(set(x)-set(y)) for x,y in zip(schedule['wirings']['original'],wire,strict=True))==schedule['changed_original_edges'][variant]
    initial=initialize(s);state=initial;circuit=build_circuit(state,hidden_wiring=tuple(tuple(x) for x in wire));ids={str(x) for x in circuit.network.neurons};groups=[{str(x) for x in h} for h in circuit.hidden];state_digest=dig(json.loads(state.snapshot()))
    with gzip.open(path,'rt',encoding='utf-8') as f:
        header=json.loads(f.readline());assert header['seed']==s and header['variant']==variant and header['hidden_weight_percent']==100 and header['changed_original_edges']==schedule['changed_original_edges'][variant] and header['initial_state']==json.loads(state.snapshot()) and header['hidden_wiring']==wire and header['hidden_wiring_sha256']==wh and header['learning'] is False and header['explore'] is False and header['task'] is None and header['reward'] is None
        for split in ('A','B'):
            for i,expected in enumerate(schedule['splits'][split]):
                row=json.loads(f.readline());assert row['phase']=='calibration' and row['split']==split and row['index']==i and row['stimulus']==expected and row['state_before_sha256']==row['state_after_sha256']==state_digest and row['learning'] is False and row['explore'] is False and row['task'] is None and row['reward'] is None
                ticks=row['commitment']['spikes'];assert len(ticks)==12 and all(len(set(t))==len(t) and set(t)<=ids for t in ticks)
                counts=[sum(len(set(t)&g) for t in ticks) for g in groups];assert counts==row['commitment']['hidden_counts']
                # Output spike counts and decoded action deliberately not accessed.
                probes.append({'variant':variant,'seed':s,'split':split,'index':i,'pair':[expected['a'],expected['b']],'hidden_counts':counts})
        assert not f.readline()
assert len(probes)==3456 and probes==A['probes'] and A['evidence_promoted'] is False and A['confirmation_activity_run'] is True and A['learning_run'] is False
pairs=list(itertools.product((0,1),repeat=2));metrics={};medians={};by_seed={}
for v in variants:
    vp=[x for x in probes if x['variant']==v];metrics[v]={}
    median_value=median(sum(x['hidden_counts']) for x in vp);medians[v]=Fraction(median_value);by_seed[v]={}
    for s in seeds:
        z=[sum(x['hidden_counts']) for x in vp if x['seed']==s];assert len(z)==96;by_seed[v][str(s)]={'mean_hidden':sum(z)/len(z),'silent_fraction':z.count(0)/len(z)}
    for h,pair in itertools.product(('A','B'),pairs):
        z=[sum(x['hidden_counts']) for x in vp if x['split']==h and tuple(x['pair'])==pair];assert len(z)==144
        metrics[v][h,pair]=(Fraction(sum(z),144),Fraction(z.count(0),144))
assert by_seed==A['per_seed']
assert {v:float(m) for v,m in medians.items()}==A['global_medians']
assert {v:{f'{h}:{pair[0]}{pair[1]}':{'mean_hidden':float(x[0]),'silent_fraction':float(x[1])} for (h,pair),x in d.items()} for v,d in metrics.items()}==A['strata']
cases=[]
for v in list(variants)[1:]:
    mean=max(abs(a[0]-metrics['original'][k][0]) for k,a in metrics[v].items());silent=max(abs(a[1]-metrics['original'][k][1]) for k,a in metrics[v].items());md=abs(medians[v]-medians['original']);ok=mean<=1 and silent<=Fraction(5,100) and md<=1
    cases.append({'variant':v,'max_mean_difference':float(mean),'max_silent_fraction_difference':float(silent),'median_difference':float(md),'admissible':ok})
chosen='partial-1' if next(c['admissible'] for c in cases if c['variant']=='partial-1') else None;assert chosen==A['selected'] and A['status']==('CONFIRMED_ACTIVITY_OPPORTUNITY' if chosen else 'FAILED_ACTIVITY_CONFIRMATION') and cases==A['candidates']
result={'classification':'AI_TECHNICAL_CALIBRATION_RECOUNT_NOT_EVID','source_commit':A['source_commit'],'freeze_sha256':A['frozen_sha256'],'analysis_sha256':sha((R/'analysis.json').read_bytes()),'complete_arms':36,'probes':3456,'native_ticks':41472,'selected':chosen,'status':A['status'],'candidates':cases,'independent_raw_and_selection_recount':True,'output_scores_used':False,'confirmation_activity_run':True,'learning_run':False,'evidence_promoted':False};target=Q/'D01V4C1-RECOUNT-20270102.json';target.open('x',encoding='utf-8').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(result)
