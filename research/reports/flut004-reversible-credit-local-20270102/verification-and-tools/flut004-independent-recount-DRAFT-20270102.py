"""Independent FLUT004 recount. Standard library only, imports neither plan nor runtime."""
import collections, gzip, hashlib, json, pathlib, random, sys
Q=65535
SCHEMA="MHRN_FLUT004_REVERSIBLE_BINDING_V1"
SEEDS=list(range(43601,43613))
DELAYS=[1,5,20,50,100,200,201]
ARMS=["historical","credit_gate","hysteresis","frequency","shuffled_hysteresis","absent_hysteresis"]
PROTOCOL_SHA="f911da157e7b548402ccdf81e3df4bb64d92b0a29741458300b6bee721686639"
SOURCE="5a991c825cf6e31d06f723a43739781ee788661e"


def sha(b): return hashlib.sha256(b).hexdigest()


def canonical(x): return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def rng(seed, label):
    return random.Random(int(sha(f"{SCHEMA}:{seed}:{label}".encode()),16))


def schedule(seed):
    values=list(range(4));rng(seed,"pair-permutation").shuffle(values)
    good=[(i,4+values[i]) for i in range(4)]
    bad=[(i,4+values[(i+1)%4]) for i in range(4)]
    rgood=set(rng(seed,"reverse-true").sample(good,2))
    rbad=set(rng(seed,"reverse-false").sample(bad,2))
    truth=[set(good),set(good).difference(rgood).union(rbad)]
    singles=list(i//3 for i in range(24));rng(seed,"singleton-order").shuffle(singles)
    phases=[]
    for phase,reps in enumerate((8,12,8)):
        presentations=[]
        for pair in good+bad:
            for index in range(reps): presentations.append((pair,index))
        rng(seed,f"pair-order-{phase}").shuffle(presentations)
        rows=[]
        for pair,index in presentations:
            target=Q if pair in truth[min(phase,1)] else -Q
            actual=target
            if phase==2:
                absent1,absent2,flipped=rng(seed,f"phase3-faults-{pair}").sample(range(8),3)
                actual=None if index in (absent1,absent2) else -target if index==flipped else target
            rows.append(dict(pair=list(pair),ordinal=index,truth_reward=target,reward=actual))
        rewards=[row["reward"] for row in rows];rng(seed,f"feedback-shuffle-{phase}").shuffle(rewards)
        for i,row in enumerate(rows):row["shuffled_reward"]=rewards[i]
        phases.append(rows)
    return dict(singles=singles,true1=sorted(truth[0]),true2=sorted(truth[1]),reversed_true_to_false=sorted(rgood),reversed_false_to_true=sorted(rbad),phases=phases)


def reconstruct(rows,data,delay,arm,*,formal=True):
    ids={};lower={};higher={};raw=[];nobs=0;ep=0;phase_counts=[]
    count_policy=arm in ("hysteresis","shuffled_hysteresis","absent_hysteresis")
    signed_policy=count_policy or arm=="credit_gate"
    def clip(x):return max(-Q,min(Q,x))
    def promoted(n):
        if arm=="frequency":return len(n["seen"])>=3
        if arm=="historical":return len(n["pos"])>=3
        if arm=="credit_gate":return len(n["pos"])>=3 and n["credit"]>0
        return n["latched"]
    def state(at):
        return {"lower":[[i,p["center"],p["credit"],len(p["seen"]),at in p["seen"],True] for i,p in lower.items()],
                "higher":[[list(k),n["identifier"],n["credit"],len(n["seen"]),len(n["pos"]),len(n["neg"]),at in n["seen"],at in n["pos"],at in n["neg"],n["latched"]] for k,n in higher.items()],
                "promoted":[i for i,p in lower.items() if len(p["seen"])>=3],
                "bindings":[list(k) for k,n in higher.items() if promoted(n)],
                "raw_episodes":len(raw),"raw_count":nobs,"pending":[]}
    def observe(indices,reward):
        nonlocal ep,nobs
        assigned=[];vectors=[]
        for i in indices:
            if i not in ids:
                ids[i]=len(ids);lower[ids[i]]={"center":4096+8192*i,"credit":0,"seen":set()}
            node=lower[ids[i]];node["seen"].add(ep);assigned.append(ids[i]);vectors.append([node["center"]])
        eligible=sorted(set(assigned));binding=tuple(eligible)
        node=None
        if len(binding)>1 and all(len(lower[i]["seen"])>=3 for i in eligible):
            if binding not in higher:higher[binding]={"identifier":len(higher),"credit":0,"seen":set(),"pos":set(),"neg":set(),"latched":False}
            node=higher[binding];node["seen"].add(ep)
        stored={"episode":ep,"vectors":vectors,"targets":[None]*len(indices),"ticks":[0]*len(indices),"composition_target":None}
        raw.append(stored);nobs+=len(indices)
        feedback=None
        if reward is not None:
            delta=reward if delay<=200 else 0
            feedback=[reward,delta]
            for i in eligible:lower[i]["credit"]=clip(lower[i]["credit"]+delta)
            if node is not None:
                node["credit"]=clip(node["credit"]+delta)
                if delta>0:node["pos"].add(ep)
                elif delta<0 and signed_policy:node["neg"].add(ep)
                net=len(node["pos"])-len(node["neg"])
                if count_policy and delta:
                    if net>=3:node["latched"]=True
                    elif net<=0:node["latched"]=False
        expected={"type":"episode","ep":ep,"indices":list(indices),"assigned":assigned,"raw":stored,"eligibility":eligible,
                  "coeligibility":[] if node is None else [node["identifier"]],"reward":reward,"actual_feedback":feedback,"state":state(ep)}
        actual=next(rows)
        assert actual==expected,(delay,arm,ep,actual,expected)
        ep+=1
    for i in data["singles"]:observe([i],None)
    for n,phase in enumerate(data["phases"],1):
        for row in phase:
            reward=row["shuffled_reward"] if arm=="shuffled_hysteresis" else None if arm=="absent_hysteresis" else row["reward"]
            observe(row["pair"],reward)
        expected=state(ep-1)
        assert next(rows)=={"type":"phase","phase":n,"ep":ep,"state":expected}
        active={tuple(x) for x in expected["bindings"]}
        truth={tuple(sorted(ids[i] for i in pair)) for pair in data["true1" if n==1 else "true2"]}
        all_pairs=set(higher)
        assert active<=all_pairs and truth<=all_pairs
        phase_counts.append({"true_promoted":len(active & truth),"false_promoted":len(active-truth),"all_promoted":len(active),
                             "truth_exact":active==truth,"true_credit":sum(higher[k]["credit"] for k in truth),
                             "false_credit":sum(higher[k]["credit"] for k in all_pairs-truth)})
    expected_final={"raw_sha256":sha(canonical(raw)),"lower_episodes":[[k,sorted(n["seen"])] for k,n in lower.items()],
                    "higher_episodes":[[list(k),sorted(n["seen"]),sorted(n["pos"]),sorted(n["neg"])] for k,n in higher.items()],
                    "observations":nobs,"all_raw_keys":list(range(ep))}
    assert next(rows)=={"type":"final","identity":expected_final}
    if formal:assert ep==248 and nobs==472 and len(ids)==len(higher)==8
    return phase_counts,ep,nobs


def main(out,result):
    assert not (out/"invalid.json").exists()
    receipt=json.loads((out/"receipt.json").read_bytes());frozen=json.loads((out/"frozen.json").read_bytes())
    raw=out/"raw.jsonl.gz";assert sha(raw.read_bytes())==receipt["raw_sha256"]
    assert sha((out/"frozen.json").read_bytes())==receipt["freeze_sha256"]
    plan=frozen["protocol"];assert sha(canonical(plan))==frozen["protocol_sha256"]==PROTOCOL_SHA
    assert receipt["source_commit"]==plan["source_commit"]==frozen["source"]["commit"]==SOURCE
    assert frozen["source"]["independent_checker_sha256"]==sha(pathlib.Path(__file__).read_bytes())
    assert plan["schema"]==SCHEMA and plan["seeds"]==SEEDS and plan["delays"]==DELAYS and plan["arms"]==ARMS
    assert receipt["evidence_promoted"] is False
    cells=[];primary=[];secondary=[];rows_count=0;observations=0
    with gzip.open(raw,"rt",encoding="utf-8") as file:
        rows=(json.loads(line) for line in file)
        for seed in SEEDS:
            data=schedule(seed)
            assert sha(canonical(data))==next(h["sha256"] for h in plan["schedule_hashes"] if h["seed"]==seed)
            for delay in DELAYS:
                for arm in ARMS:
                    h=next(rows);assert (h["type"],h["seed"],h["delay"],h["arm"])==("header",seed,delay,arm)
                    for key,value in plan["configurations"][arm].items():assert h["config"]["settings"][key]==value,(key,arm)
                    assert h["config"]["backend"]=="cpu_reference" and h["config"]["schema_version"]==1
                    phases,count,obs=reconstruct(rows,data,delay,arm)
                    rows_count+=count;observations+=obs
                    record={"seed":seed,"delay":delay,"arm":arm,"phases":phases};cells.append(record)
                    if delay==201 and arm!="frequency":
                        assert all(p["all_promoted"]==0 and p["true_credit"]==0 and p["false_credit"]==0 for p in phases)
                    if arm=="hysteresis":
                        ok=all(p["truth_exact"] for p in phases[:2]) if delay<=200 else all(p["all_promoted"]==0 for p in phases)
                        primary.append({"seed":seed,"delay":delay,"pass":ok})
                        if delay<=200:secondary.append({"seed":seed,"delay":delay,"pass":phases[2]["true_promoted"]>=3 and phases[2]["false_promoted"]<=1})
        assert next(rows,None) is None
    assert len(cells)==receipt["cells"]==504 and rows_count==receipt["episodes"]==124992 and observations==237888
    assert len(primary)==84 and len(secondary)==72
    report={"classification":"INDEPENDENT_REFERENCE_RECOUNT_NOT_EVID","raw_sha256":receipt["raw_sha256"],"cells":504,"episodes":rows_count,"observations":observations,
            "all_primary_requirements_met":all(x["pass"] for x in primary),"primary":primary,"secondary":secondary,"results":cells,
            "exact_episode_state_match":True,"evidence_promoted":False}
    with result.open("xb") as f:f.write(canonical(report)+b"\n")
    print("cells",len(cells),"primary",sum(x["pass"] for x in primary),"/",len(primary),"phase3",sum(x["pass"] for x in secondary),"/",len(secondary))


if __name__=="__main__":main(*map(pathlib.Path,sys.argv[1:]))
