"""Prospective FLUT003 reference: delayed signed credit, binding and reversal."""
import random,hashlib,json,itertools
Q=65535;SCHEMA="MHRN_FLUT003_CREDIT_BINDING_REVERSAL_V1";SOURCE_COMMIT="c938e926519b7353317ee2c0113ac948cb67f1ef"
SEEDS=tuple(range(43401,43413));DELAYS=(1,5,20,50,100,200,201);ARMS=("signed","positive-only","frequency","shuffled","no-feedback","intrinsic-proxy")
CENTERS=tuple(4096+8192*i for i in range(8))
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def rng(seed,tag):return random.Random(int.from_bytes(hashlib.sha256(f"{SCHEMA}:{seed}:{tag}".encode()).digest(),"big"))
def data(seed):
    assert seed in SEEDS
    perm=list(range(4));rng(seed,"permutation").shuffle(perm)
    true=[(i,4+perm[i])for i in range(4)]
    false=[(i,4+perm[(i+1)%4])for i in range(4)]
    single=[i for i in range(8)for _ in range(3)];rng(seed,"singleton-order").shuffle(single)
    phases=[]
    for phase in range(2):
        pairs=[list(x)for x in true+false for _ in range(8)];rng(seed,"pair-order-"+str(phase)).shuffle(pairs)
        rewards=[Q if tuple(pair)in (true if phase==0 else false) else -Q for pair in pairs]
        shuffled=rewards[:];rng(seed,"reward-shuffle-"+str(phase)).shuffle(shuffled)
        phases.append({"pairs":pairs,"rewards":rewards,"shuffled":shuffled})
    return {"true":true,"false":false,"singleton":single,"phases":phases}
def config(arm):
    return {"dimensions":1,"initial_radius":1024,"minimum_radius":1024,"maximum_radius":1024,"max_prototypes":32,"max_archive":512,"promotion_episodes":3,"composition_episodes":3,"coactivation_enabled":True,"composition_enabled":False,"sequence_enabled":False,"binding_relevance":"frequency" if arm=="frequency" else "positive_feedback","signed_reward_enabled":True,"feedback_source":"intrinsic_prediction" if arm=="intrinsic-proxy" else "external","credit_timebase":"logical_ticks","credit_window":200,"credit_decay_episodes":20,"pruning_policy":"disabled","radius_expand":0,"radius_shrink":0}
def protocol():
    return {"schema":SCHEMA,"classification":"PROSPECTIVE_CPU_REFERENCE_DATA_NOT_SNN_NOT_EVID","research_questions":["RQ-FLUT-005","RQ-FLUT-008","RQ-FLUT-009","RQ-FLUT-010"],"source_commit":SOURCE_COMMIT,"seeds":list(SEEDS),"delays":list(DELAYS),"arms":list(ARMS),"centers":list(CENTERS),"configurations":{a:config(a)for a in ARMS},"schedule":"24 singleton observations (three per recurring node, randomly interleaved, no reward); eight frequency-matched pairs (four true/four false), eight repetitions each in phase1 and phase2; phase2 reverses external truth. Same exact input schedule and marginal frequencies in all arms. True permutation per seed; no labels or reward in observation itself. Observe resulting promoted coactivations and credit after each phase.","feedback":"Signed external +Q/-Q after each pair; positive-only clamps negatives to zero; frequency uses signed but promotion by observation frequency; shuffled independently permutes same reward multiset within phase; no-feedback retains the signed receiver configuration but sends no feedback calls (the disabled receiver is incompatible with reward-confirmed binding); intrinsic-proxy maps externally supplied previous/observed errors to same signed scalar, not endogenous prediction. Explicit logical delay parameter 1,5,20,50,100,200,201, not asynchronous real transport. All node reward scope and decay independently rechecked.","primary":"For signed arm each seed and each delay<=200, phase1 true promoted 4/4, false 0/4; phase2 newly true >=3/4 and newly false <=1/4; after delay201 no signed binding promotion and all deltas0. Across observed episodes, independent lower and coactivation credit exactly reconstructable, no unrelated credit. Compare matched controls descriptively; signed vs positive-only credit and promotion, frequency false binding, shuffle and absence. Reversal failure retained; no posthoc selection, no learned autonomous claim.","budget":{"cells":len(SEEDS)*len(DELAYS)*len(ARMS),"episodes_per_cell":152,"train_episodes":len(SEEDS)*len(DELAYS)*len(ARMS)*152,"ram_reserve_bytes":4*1024**3,"disk_reserve_bytes":8*1024**3,"wall_seconds":300},"data_hashes":[{"seed":s,"sha256":digest(data(s))}for s in SEEDS],"stop":"Any missing source/QA/receipt or discrepancy between actual raw and independent recount invalidates completion. No EVID or launch before V10 is independently assessed."}
if __name__=="__main__":print(digest(protocol()))
