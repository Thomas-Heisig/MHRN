"""Post-run raw and statistical recount, separately implemented; no human review or promotion."""
from pathlib import Path
import gzip, hashlib, itertools, json, math, sys
from random import Random
from collections import Counter
from src.playground.native_hidden_coincidence import initialize, build_circuit

Q=Path(sys.argv[1]); R=Q/'EXP-LOCAL-D01V4C2-LEARNING-20270102'
assert R.is_dir() and not (R/'invalid.json').exists()
packet=json.loads((R/'frozen.json').read_bytes()); plan=packet['protocol']; A=json.loads((R/'analysis.json').read_bytes())
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
dig=lambda data:hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
assert sha(R/'frozen.json')==A['frozen_sha256'] and packet['protocol_sha256']=='a325a2ad836d6d754ec43637dd46671ab1c1e3b2472c32a169b8b11a8b064d79'
assert sha(R/'seed-check.json')==packet['seed_receipt']['sha256']
assert A['source_commit']==packet['verification']['commit']=='dc27fb4c48de1d805cc61c5503ee596e0d3b6e2a'
S=plan['seeds']; V=plan['variants']; T=plan['tasks']; C=plan['conditions']; SPLITS=('A','B');budget=160;assert V==['original','partial-1','random-100'] and T==['XOR'];assert sha(R/'activity-recount.json')==packet['activity_receipt']['sha256']
assert dig(plan)==packet['protocol_sha256'] and S==list(range(41801,41813))
schedules={s['seed']:s for s in plan['seed_schedules']}
rows={(x['scores'][0]['variant'],x['scores'][0]['task'],x['scores'][0]['seed'],x['scores'][0]['condition']):x for x in A['raw_files']}
assert len(rows)==len(A['raw_files'])==180 and set(rows)==set(itertools.product(V,T,S,C))
assert {x.relative_to(R).as_posix() for x in (R/'arms').glob('*.jsonl.gz')}=={x['path'] for x in rows.values()}
K={}; updates=Counter(); counts=Counter(); per_row={}; prefix={}; episode_count=0; train_count=0; holdout_count=0
def target(task,a,b):return {'AND':a&b,'OR':a|b,'XOR':a^b}[task]
def scalar(label,action):return -1. if action is None else 1. if label==action else -1.
def pvalue(diffs):
    d=Counter({0:1})
    for x in diffs:
        n=Counter()
        for v,c in d.items():n[v+x]+=c;n[v-x]+=c
        d=n
    return sum(c for v,c in d.items() if v>=sum(diffs))/(2**len(diffs))
def holm(p):
    old=0;out={}
    for i,(k,v) in enumerate(sorted(p.items(),key=lambda x:(x[1],x[0]))):
        old=max(old,min(1.,(len(p)-i)*v));out[k]=old
    return out
for variant,task,seed in itertools.product(V,T,S):
    schedule=schedules[seed];wiring=schedule['wirings'][variant];assert dig(wiring)==schedule['wiring_sha256'][variant]
    if variant=='partial-1':assert sum(len(set(x)-set(y)) for x,y in zip(schedule['wirings']['original'],wiring,strict=True))==2
    expected_schedule=schedule['training'];assert len(expected_schedule)==640
    labels={tuple(x['pair']):x['values'] for x in schedule['labels']}
    assert all(Counter(x)=={0:80,1:80} for x in labels.values())
    perm=schedule['yoke_permutation'];assert set(perm)==set(range(640)) and len(perm)==640
    circuit=build_circuit(initialize(seed),hidden_wiring=tuple(tuple(r) for r in wiring)); ids={str(i) for i in circuit.network.neurons}
    ins=[n for variable in circuit.inputs for rail in variable for n in rail];hs=[n for gr in circuit.hidden for n in gr];outs=[n for gr in circuit.outputs for n in gr]
    assert tuple(circuit.edges)==tuple((ins[i],h) for h,row in zip(hs,wiring) for i in row)+tuple((h,o) for h in hs for o in outs)
    groups=[{str(i) for i in x} for x in circuit.outputs];hidden=[{str(i) for i in x} for x in circuit.hidden]
    expected_header=json.loads(initialize(seed).snapshot());reference=[]
    def action(row):
        o=row['commitment'];events=[set(x) for x in o['spikes']]
        assert len(events)==12 and all(len(s)==len(x) and s<=ids for s,x in zip(events,o['spikes']))
        c=[sum(len(x&g) for x in events) for g in groups];h=[sum(len(x&g) for x in events) for g in hidden]
        assert c==o['output_counts'] and h==o['hidden_counts']
        act=None if c[0]==c[1] else int(c[1]>c[0]);assert act==o['action']
        assert isinstance(o['state_trace_sha256'],str) and len(o['state_trace_sha256'])==64
        return act,c==[0,0]
    for cond in C:
        k=(variant,task,seed,cond);entry=rows[k];path=R/entry['path']
        assert path.stat().st_size==entry['bytes'] and sha(path)==entry['sha256']
        expected_rewards=[reference[i] for i in perm] if cond=='yoked' else []
        ph=hashlib.sha256()
        with gzip.open(path,'rt',encoding='utf-8') as file:
            header=json.loads(file.readline());state=json.loads(json.dumps(expected_header))
            assert header['initial_state']==state and header['seed']==seed and header['budget']==budget and header['task']==task and header['condition']==cond and header['scope']=='output_only' and header['tie_scalar']==-1.0 and header['topology']==variant and header['hidden_wiring']==wiring and header['hidden_wiring_sha256']==entry['hidden_wiring_sha256']==dig(wiring)
            for i,expected in enumerate(expected_schedule):
                row=json.loads(file.readline());episode_count+=1;train_count+=1
                if i<320:ph.update(json.dumps(row,sort_keys=True,separators=(',',':'),allow_nan=False,ensure_ascii=False).encode()+b'\n')
                assert row['phase']=='train' and row['episode']==i and row['epoch']==expected['epoch'] and row['stimulus']==expected['stimulus'] and row['state_before_sha256']==dig(state)
                act,_=action(row);s=row['stimulus'];a,b=s['a'],s['b'];t=target(task,a,b);env=scalar(t,act);rl=labels[a,b][row['epoch']] if cond=='random-label' else None
                reward=0. if cond in ('zero','learning-off') else expected_rewards[i] if cond=='yoked' else scalar(rl,act) if cond=='random-label' else env
                assert row['external_true_target_after_commit']==t and row['external_true_reward_after_commit']==env and row['external_random_label_after_commit']==rl and row['applied_scalar']==reward
                if cond=='learn':reference.append(env)
                seen=set()
                for j,old,new in row['weight_deltas']:
                    assert type(j) is int and 128<=j<224 and j not in seen and state['weights'][j]==old and old!=new and math.isfinite(new) and 0<=new<=200
                    state['weights'][j]=new;seen.add(j)
                assert len(seen)==row['native_reward_updates'] and (reward!=0 or not seen)
                updates[k]+=len(seen);state['episode']=i+1
                assert row['state_after_sha256']==dig(state)
            prefix[k]=ph.hexdigest();assert prefix[k]==entry['first_80_epoch_rows_sha256']
            final=dig(state)
            for split in SPLITS:
                correct=covered=silent=0;rs={f'{a}{b}':0 for a,b in itertools.product((0,1),repeat=2)}
                for i,stim in enumerate(schedule['holdouts'][split]):
                    row=json.loads(file.readline());episode_count+=1;holdout_count+=1
                    assert row['phase']=='holdout' and row['split']==split and row['index']==i and row['stimulus']==stim and row['state_before_sha256']==row['state_after_sha256']==final and row['learning'] is False and row['native_reward_updates']==0 and row['weight_deltas']==[]
                    if split=='B':assert stim['offsets_a'].count(None)==stim['offsets_b'].count(None)==1
                    act,zero=action(row);t=target(task,stim['a'],stim['b']);assert row['correct']==(act==t) and row['covered']==(act is not None) and row['external_true_target_after_commit']==t
                    correct+=int(act==t);covered+=int(act is not None);silent+=int(zero);rs[f"{stim['a']}{stim['b']}"]+=int(zero)
                    counts[k+(split,'silent' if zero else 'tie' if act is None else 'correct' if act==t else 'wrong')]+=1
                score=next(x for x in entry['scores'] if x['split']==split)
                assert (correct,covered,silent)==(score['correct'],score['covered'],score['silent']) and score['trials']==48
                assert (score['variant'],score['task'],score['seed'],score['condition'])==k
                assert rs==entry['silence_by_truth_row_and_split'][split]
                K[k+(split,)]=(correct,covered,silent);per_row[k+(split,)]=rs
            assert not file.readline() and final==entry['final_state_sha256']
assert episode_count==132480 and train_count==115200 and holdout_count==17280 and len(K)==360
assert {(x['variant'],x['task'],x['seed'],x['condition'],x['split']):(x['correct'],x['covered'],x['silent']) for x in A['arm_scores']}==K
primary_diffs={c:[K['partial-1','XOR',s,'learn','A'][0]-K['partial-1','XOR',s,c,'A'][0] for s in S] for c in C[1:]};adj=holm({c:pvalue(d) for c,d in primary_diffs.items()});assert adj==A['primary_holm_p'] and primary_diffs==A['primary_seed_differences']
group={v:{h:{c:{'correct':sum(K[v,'XOR',s,c,h][0] for s in S),'covered':sum(K[v,'XOR',s,c,h][1] for s in S),'silent':sum(K[v,'XOR',s,c,h][2] for s in S),'trials':576} for c in C} for h in SPLITS} for v in V}
def thresholds(v):return all(K[v,'XOR',s,'learn','A'][0]>=44 and K[v,'XOR',s,'learning-off','A'][0]<=23 and K[v,'XOR',s,'random-label','A'][0]<=28 for s in S)
flags=thresholds('partial-1');original=thresholds('original');assert flags==A['primary_numeric_thresholds'] and original==A['original_positive_control_thresholds'] and group==A['groups'];assert (flags and original and all(x<=.05 for x in adj.values()))==A['all_primary_requirements_met']
assert A['evidence_promoted'] is False
out={'classification':'AI_TECHNICAL_RECOUNT_NOT_HUMAN_REVIEW_NOT_EVID','predeclared_pass':A['all_primary_requirements_met'],'complete_arms':len(K)//2,'complete_holdout_scores':len(K),'episodes_recounted':episode_count,'analysis_sha256':sha(R/'analysis.json'),'source_commit':A['source_commit'],'freeze_sha256':A['frozen_sha256'],'independent_raw_and_statistics_recount':True,'exact_per_arm_prefix_receipts':180,'native_update_counts':[{'arm':list(k),'updates':v} for k,v in sorted(updates.items())],'probe_outcomes':[{'arm':list(k[:-1]),'outcome':k[-1],'count':v} for k,v in sorted(counts.items())],'truth_row_silence':[{'arm':list(k),'silence':v} for k,v in sorted(per_row.items())],'primary_holm_p':adj,'groups':group}
dest=Q/'D01V4C2-RECOUNT-20270102.json';dest.open('x',encoding='utf-8').write(json.dumps(out,indent=2,sort_keys=True)+'\n')
print('VERIFIED',len(K)//2,'arms',episode_count,'episodes','primary',A['all_primary_requirements_met'],'SHA',sha(dest))
