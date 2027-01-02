"""Independent standard-library raw recount, no MHRN or experiment runner imports."""
import collections,gzip,hashlib,json,pathlib,random,sys
q=65535;schema="MHRN_FLUT003_CREDIT_BINDING_REVERSAL_V1"
def rng(seed,tag):
    b=hashlib.sha256(f"{schema}:{seed}:{tag}".encode()).digest()
    return random.Random(int.from_bytes(b,"big"))
def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def schedule(s):
    perm=list(range(4));rng(s,'permutation').shuffle(perm)
    correct=[(i,4+perm[i]) for i in range(4)]
    wrong=[(i,4+perm[(i+1)%4]) for i in range(4)]
    singleton=[i for i in range(8) for j in range(3)];rng(s,'singleton-order').shuffle(singleton)
    phases=[]
    for phase in (0,1):
        inputs=[list(p) for p in correct+wrong for j in range(8)]
        rng(s,'pair-order-'+str(phase)).shuffle(inputs)
        reward=[q if tuple(p) in (correct if phase==0 else wrong) else -q for p in inputs]
        shuffled=reward.copy();rng(s,'reward-shuffle-'+str(phase)).shuffle(shuffled)
        phases.append(dict(pairs=inputs,rewards=reward,shuffled=shuffled))
    return dict(true=correct,false=wrong,singleton=singleton,phases=phases)
def clip(x):return min(q,max(-q,x))
def reconstruct(seed,delay,arm,rows,data):
    ids={};lower=[];higher={};phase_counts=[];ep=0
    def state():
        return dict(lower=lower,higher=[[list(k),*v] for k,v in higher.items()],promoted=[p[0] for p in lower if p[3]>=3],
             promoted_bindings=[list(k) for k,v in higher.items() if v[2 if arm=='frequency' else 3]>=3])
    def check(indices,reward):
        nonlocal ep
        assigned=[]
        for i in indices:
            if i not in ids:
                ids[i]=len(ids);lower.append([ids[i],4096+8192*i,0,0])
            p=lower[ids[i]];p[3]+=1;assigned.append(p[0])
        eligible=sorted(set(assigned));binding=tuple(eligible)
        node=None
        if len(binding)>1:
            if binding not in higher:higher[binding]=[len(higher),0,0,0]
            node=higher[binding];node[2]+=1
        feedback=None
        if reward is not None:
            delta=(abs(reward)//(2**(delay//20)))*(1 if reward>=0 else -1) if delay<=200 else 0
            feedback=[reward,delta]
            for i in eligible:lower[i][2]=clip(lower[i][2]+delta)
            if node is not None:
                node[1]=clip(node[1]+delta)
                node[3]+=int(reward>0 and delta>0)
        expected=dict(type='episode',ep=ep,indices=list(indices),assigned=assigned,eligibility=eligible,coeligibility=[] if node is None else [node[0]],reward=reward,actual_feedback=feedback,state=state())
        actual=next(rows);assert actual==expected,(seed,delay,arm,ep,actual,expected)
        ep+=1
    for i in data['singleton']:check([i],None)
    for n,phase in enumerate(data['phases']):
        for i,pair in enumerate(phase['pairs']):
            reward=phase['rewards'][i]
            if arm=='no-feedback':reward=None
            elif arm=='positive-only':reward=max(0,reward)
            elif arm=='shuffled':reward=phase['shuffled'][i]
            check(pair,reward)
        assert next(rows)==dict(type='phase',ep=ep,state=state())
        active={tuple(x) for x in state()['promoted_bindings']}
        true={tuple(sorted(ids[i] for i in pair)) for pair in (data['true'] if n==0 else data['false'])}
        false={tuple(sorted(ids[i] for i in pair)) for pair in (data['false'] if n==0 else data['true'])}
        phase_counts.append({'true_promoted':len(active&true),'false_promoted':len(active&false),'true_credit':sum(higher[k][1] for k in true),'false_credit':sum(higher[k][1] for k in false)})
    assert ep==152 and len(ids)==8 and len(higher)==8
    return phase_counts
def main(out,result):
    receipt=json.loads((out/'receipt.json').read_bytes());frozen=json.loads((out/'frozen.json').read_bytes())
    raw=out/'raw.jsonl.gz';assert hashlib.sha256(raw.read_bytes()).hexdigest()==receipt['raw_sha256']
    assert hashlib.sha256((out/'frozen.json').read_bytes()).hexdigest()==receipt['freeze_sha256']
    plan=frozen['protocol'];assert hashlib.sha256(canonical(plan)).hexdigest()==frozen['protocol_sha256']
    assert plan['schema']==schema and plan['seeds']==list(range(43401,43413)) and plan['delays']==[1,5,20,50,100,200,201] and plan['arms']==['signed','positive-only','frequency','shuffled','no-feedback','intrinsic-proxy']
    cells=[];primary=[]
    with gzip.open(raw,'rt',encoding='utf-8') as f:
        rows=(json.loads(line) for line in f)
        for seed in plan['seeds']:
            data=schedule(seed)
            assert hashlib.sha256(canonical(data)).hexdigest()==next(x['sha256'] for x in plan['data_hashes'] if x['seed']==seed)
            for delay in plan['delays']:
                for arm in plan['arms']:
                    h=next(rows);assert (h['type'],h['seed'],h['delay'],h['arm'])==('header',seed,delay,arm)
                    for k,v in plan['configurations'][arm].items():assert h['config']['settings'][k]==v,(k,h['config']['settings'][k],v)
                    phases=reconstruct(seed,delay,arm,rows,data)
                    record=dict(seed=seed,delay=delay,arm=arm,phases=phases);cells.append(record)
                    if arm=='signed':
                        a,b=phases
                        ok=(a['true_promoted']==4 and a['false_promoted']==0 and b['true_promoted']>=3 and b['false_promoted']<=1) if delay<=200 else all(p['true_promoted']==p['false_promoted']==p['true_credit']==p['false_credit']==0 for p in phases)
                        primary.append(dict(seed=seed,delay=delay,pass_=ok))
        assert next(rows,None) is None
    assert len(cells)==receipt['cells']==504 and receipt['rows']==76608
    result.open('x',encoding='utf-8').write(json.dumps(dict(classification='INDEPENDENT_REFERENCE_RECOUNT_NOT_EVID',raw_sha256=receipt['raw_sha256'],cells=len(cells),episodes=76608,all_primary_requirements_met=all(x['pass_'] for x in primary),primary=primary,results=cells),indent=2)+'\n')
    print(len(cells),sum(x['pass_'] for x in primary),len(primary))
if __name__=='__main__':main(*map(pathlib.Path,sys.argv[1:]))