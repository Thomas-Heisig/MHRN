"""Post-run raw recount, separate implementation; no human review or promotion."""
from pathlib import Path
import gzip, hashlib, itertools, json, math, sys
from random import Random
from collections import Counter
from src.playground.native_hidden_coincidence import initialize, build_circuit

Q=Path(r'C:\Users\T_hei\MHRN-Alpha7-Git-QA-20270101\overnight-qa-20270101')
R=Q/'EXP-LOCAL-D01V2-FACTORIAL-20270102'
assert R.is_dir() and not (R/'invalid.json').exists()
packet=json.loads((R/'frozen.json').read_bytes()); plan=packet['protocol']; A=json.loads((R/'analysis.json').read_bytes())
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
dig=lambda data:hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
assert sha(R/'frozen.json')==A['frozen_sha256'] and packet['protocol_sha256']=='a4b52fdbf34b516fd6493738d31b68c512d3c2449ec3d8c488bfe1bb2fc700b6'
S=plan['seeds']; V={v['id']:v for v in plan['variants']}; T=plan['tasks']; C=plan['conditions']; P=plan['primary_candidate']
schedules={s['seed']:s for s in plan['seed_schedules']}
rows={(x['score']['variant'],x['score']['task'],x['score']['seed'],x['score']['condition']):x for x in A['raw_files']}
assert len(rows)==len(A['raw_files'])==720 and set(rows)==set(itertools.product(V,T,S,C))
assert {x.relative_to(R).as_posix() for x in (R/'arms').glob('*.jsonl.gz')}=={x['path'] for x in rows.values()}
K={}; updates=Counter(); counts=Counter(); episode_count=0; replay=Counter()
def target(task,a,b):
    return {'AND':a&b,'OR':a|b,'XOR':a^b}[task]
def scalar(label,action,tie):
    return tie if action is None else 1. if label==action else -1.
def pvalue(diffs):
    d=Counter({0:1})
    for x in diffs:
        n=Counter()
        for v,c in d.items():
            n[v+x]+=c; n[v-x]+=c
        d=n
    return sum(c for v,c in d.items() if v>=sum(diffs))/(2**len(diffs))
def holm(p):
    old=0; out={}
    for i,(k,v) in enumerate(sorted(p.items(),key=lambda x:(x[1],x[0]))):
        old=max(old,min(1.,(len(p)-i)*v));out[k]=old
    return out
for variant,task,seed in itertools.product(V,T,S):
    sc=V[variant]['native_scope']; tie=V[variant]['tie_scalar']; schedule=schedules[seed]
    labels={(x['pair'][0],x['pair'][1]):x['labels'] for x in schedule['random_labels']}
    circuit=build_circuit(initialize(seed)); ids={str(i) for i in circuit.network.neurons}
    groups=[{str(i) for i in x} for x in circuit.outputs]; hidden=[{str(i) for i in x} for x in circuit.hidden]
    expected_header=json.loads(initialize(seed).snapshot()); reference=[]
    def action(row):
        o=row['commitment']; events=[set(x) for x in o['spikes']]
        assert len(events)==12 and all(len(s)==len(x) and s<=ids for s,x in zip(events,o['spikes']))
        c=[sum(len(x&g) for x in events) for g in groups]; h=[sum(len(x&g) for x in events) for g in hidden]
        assert c==o['output_counts'] and h==o['hidden_counts']
        act=None if c[0]==c[1] else int(c[1]>c[0]); assert act==o['action']
        assert isinstance(o['state_trace_sha256'],str) and len(o['state_trace_sha256'])==64
        return act
    for cond in C:
        k=(variant,task,seed,cond); entry=rows[k]; path=R/entry['path']
        assert path.stat().st_size==entry['bytes'] and sha(path)==entry['sha256']
        expected_rewards=list(reference)
        if cond=='yoked':
            h=hashlib.sha256(f'MHRN_D01_NATIVE_COINCIDENCE_V1:{seed}:yoked-shuffle:0'.encode()).digest()
            Random(int.from_bytes(h,'big')).shuffle(expected_rewards)
        with gzip.open(path,'rt',encoding='utf-8') as file:
            header=json.loads(file.readline()); state=json.loads(json.dumps(expected_header)); assert header['initial_state']==state and header['seed']==seed and header['variant']==variant and header['task']==task and header['condition']==cond and header['scope']==sc and header['tie_scalar']==tie
            for i,expected in enumerate(schedule['training']):
                row=json.loads(file.readline()); episode_count+=1
                assert row['phase']=='train' and row['episode']==i and row['epoch']==expected['epoch'] and row['stimulus']==expected['stimulus'] and row['state_before_sha256']==dig(state)
                act=action(row); s=row['stimulus']; a,b=s['a'],s['b']; t=target(task,a,b); env=scalar(t,act,tie); rl=labels[a,b][row['epoch']] if cond=='random-label' else None
                reward=0. if cond in ('zero','learning-off') else expected_rewards[i] if cond=='yoked' else scalar(rl,act,tie) if cond=='random-label' else env
                assert row['external_true_target_after_commit']==t and row['external_true_reward_after_commit']==env and row['external_random_label_after_commit']==rl and row['applied_scalar']==reward
                if cond=='learn': reference.append(env)
                seen=set()
                for j,old,new in row['weight_deltas']:
                    assert isinstance(j,int) and 0<=j<224 and j not in seen and state['weights'][j]==old and old!=new and math.isfinite(new) and 0<=new<=200
                    assert sc!='output_only' or j>=128; state['weights'][j]=new; seen.add(j)
                assert len(seen)==row['native_reward_updates'] and (reward!=0 or not seen)
                updates[k]+=len(seen); state['episode']=i+1
                assert row['state_after_sha256']==dig(state)
            correct=covered=0; final=dig(state)
            for i,stim in enumerate(schedule['holdout']):
                row=json.loads(file.readline()); episode_count+=1; assert row['phase']=='holdout' and row['index']==i and row['stimulus']==stim and row['state_before_sha256']==row['state_after_sha256']==final and row['learning'] is False and row['native_reward_updates']==0 and row['weight_deltas']==[]
                a=action(row); t=target(task,stim['a'],stim['b']); assert row['correct']==(a==t) and row['covered']==(a is not None) and row['external_true_target_after_commit']==t
                correct+=int(a==t);covered+=int(a is not None)
                counts[k+('silent' if row['commitment']['output_counts']==[0,0] else 'tie' if a is None else 'correct' if a==t else 'wrong',)]+=1
            assert not file.readline() and final==entry['final_state_sha256']
        score=entry['score']; assert (correct,covered)==(score['correct'],score['covered']) and score['trials']==48
        K[k]=(correct,covered)
assert episode_count==264960 and len(K)==720
raw={c:pvalue([K[P,'XOR',s,'learn'][0]-K[P,'XOR',s,c][0] for s in S]) for c in C[1:]}; adj=holm(raw); assert adj==A['primary_holm_p']
group={}
flags={}
for v in V:
    flags[v]=all(K[v,t,s,'learn'][0]>=44 and K[v,t,s,'learning-off'][0]<=23 and K[v,t,s,'random-label'][0]<=28 for t in T for s in S)
    group[v]={t:{c:{'correct':sum(K[v,t,s,c][0] for s in S),'covered':sum(K[v,t,s,c][1] for s in S),'trials':576} for c in C} for t in T}
assert flags==A['numeric_flags_by_variant'] and group==A['descriptive_by_variant']
assert (flags[P] and all(x<=.05 for x in adj.values()))==A['all_primary_requirements_met']
contr={'mask':[],'tie':[],'interaction':[]}
for s in S:
    a0,a1,m0,m1=[K[v,'XOR',s,'learn'][0] for v in V]
    contr['mask'].append(m0+m1-a0-a1);contr['tie'].append(a1+m1-a0-m0);contr['interaction'].append(m1-m0-a1+a0)
assert contr==A['paired_contrasts'] and holm({c:pvalue(contr[c]) for c in ('mask','tie')})==A['secondary_holm_p']
assert A['evidence_promoted'] is False
out={'classification':'AI_TECHNICAL_RECOUNT_NOT_HUMAN_REVIEW_NOT_EVID','predeclared_pass':A['all_primary_requirements_met'],'complete_arms':len(K),'episodes_recounted':episode_count,'analysis_sha256':sha(R/'analysis.json'),'source_commit':A['source_commit'],'freeze_sha256':A['frozen_sha256'],'independent_raw_and_statistics_recount':True,'native_update_counts':[{'arm':list(k),'updates':v} for k,v in sorted(updates.items())],'probe_outcomes':[{'arm':list(k[:-1]),'outcome':k[-1],'count':v} for k,v in sorted(counts.items())],'primary_holm_p':adj,'secondary_holm_p':A['secondary_holm_p'],'groups':group}
dest=Q/'D01V2-RECOUNT-20270102.json';assert not dest.exists();dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n',encoding='utf-8')
print('VERIFIED',len(K),'arms',episode_count,'episodes','primary',A['all_primary_requirements_met'],'SHA',sha(dest))
