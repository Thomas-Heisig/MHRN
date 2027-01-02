"""Prospective Fuzzy LUT reference (not a native SNN computation)."""
from __future__ import annotations
import hashlib, json, random
Q=65535
SEEDS=tuple(range(43001,43013))
ANCHORS=tuple(8192+6144*k for k in range(9))
RADIUS=6144
FUNCTIONS=("linear","curve","triangle")
ARMS=("analog","guarded-analog","nearest","linear","exact","binary")
SOURCE_COMMIT="3c826dfd0067ef62601b908d8968a397e35a596f"
SCHEMA="MHRN_FLUT001_INTERPOLATION_BOUNDARY_V1"
def digest(x):
    return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def rng(seed,stream):
    return random.Random(int.from_bytes(hashlib.sha256(f"{SCHEMA}:{seed}:{stream}".encode()).digest(),"big"))
def target(seed,fn,x):
    r=rng(seed,"function-"+fn)
    offset=r.randrange(3000,6001); amplitude=r.randrange(45000,54001); shift=r.randrange(-2048,2049)
    if fn=="linear": y=x
    elif fn=="curve": y=x*x//Q
    elif fn=="triangle": y=max(0,Q-2*abs(x-(Q//2+shift)))
    else: raise ValueError("function")
    return offset+amplitude*y//Q
def points(seed):
    r=rng(seed,"holdout")
    inside=[x+d for x in ANCHORS[:-1] for d in r.sample(range(1,RADIUS),16)]
    near=[ANCHORS[0]-d for d in r.sample(range(1,RADIUS),16)]+[ANCHORS[-1]+d for d in r.sample(range(1,RADIUS),16)]
    far=[ANCHORS[0]-d for d in r.sample(range(RADIUS,ANCHORS[0]+1),16)]+[ANCHORS[-1]+d for d in r.sample(range(RADIUS,Q-ANCHORS[-1]+1),16)]
    r.shuffle(inside);r.shuffle(near);r.shuffle(far)
    assert len(set(inside+near+far))==192 and not set(inside+near+far)&set(ANCHORS)
    return {"inside":inside,"near_ood":near,"far_ood":far}
def train(seed,fn):
    xs=list(ANCHORS);rng(seed,"train-order-"+fn).shuffle(xs)
    return [(x,target(seed,fn,x)) for x in xs]
def protocol():
    return {"schema":SCHEMA,"classification":"PROSPECTIVE_CPU_REFERENCE_DATA_NOT_SNN_NOT_EVID","research_questions":["RQ-FLUT-001","RQ-FLUT-006"],"source_commit":SOURCE_COMMIT,"seeds":list(SEEDS),"functions":list(FUNCTIONS),"arms":list(ARMS),"anchors":list(ANCHORS),"radius":RADIUS,"training":"9 distinct labelled anchors per seed/function, shuffled order; no holdout update, no feedback, no fitting on holdout","holdout":"128 distinct unseen inside support and 32 each near outside anchor hull and far outside radius; same points/targets across arms","model":{"dimensions":1,"initial_radius":RADIUS,"minimum_radius":RADIUS,"maximum_radius":RADIUS,"negative_evidence":False,"radius_shrink":0,"radius_expand":0,"promotion_enabled":False,"composition_enabled":False,"sequence_enabled":False,"coactivation_enabled":False,"signed_reward_enabled":False,"inhibition_strength":0,"extrapolation_mode":"abstain","min_membership":1,"recall_mode":"weighted"},"methods":{"analog":"unmodified FuzzyHierarchy actual recall","guarded-analog":"same read-only FuzzyHierarchy with explicit anchor hull guard, external diagnostic option, not native","nearest":"nearest observed anchor, lower ties, hull guard","linear":"adjacent anchor interpolation integer floor, hull guard","exact":"observed anchor lookup only, no interpolation","binary":"nearest anchor target quantized to 0/Q inside hull, no interpolation"},"metrics":"inside MAE with abstention cost Q; accuracy conditional on covered points separately (undefined with zero coverage). OOD desired abstain independent of latent function; false activation rate for near and far separately. No numeric OOD accuracy claim. Combined equal-weight (inside penalized MAE/Q + OOD false coverage)/2.","primary":"Unmodified analog: in all 12 seeds, each of 3 functions inside coverage >=95%, near and far OOD false activation <=5%; across 12 paired seed mean (mean over functions) inside penalized MAE improves >=0.02 of Q versus binary and exact and >=0.005 versus nearest; one-sided sign-flip p Holm <=.05 all 3; noninferiority to linear mean absolute difference <=2 integer units per seed pooled MAE. Guarded analog is separately descriptive, exact same inputs, no reclassification. A failure is retained, no posthoc threshold or exclusions.","budget":{"cells":216,"observations":41472,"seed_function_blocks":36,"train_per_block":9,"holdout_per_arm":192,"time_seconds":180,"ram_reserve_bytes":4*1024**3,"disk_reserve_bytes":8*1024**3},"schedule_hashes":[{"seed":s,"points":digest(points(s)),"train":{f:digest(train(s,f)) for f in FUNCTIONS}}for s in SEEDS],"stop":"Any missing source/QA/seed/source hash, invalid numeric data, changed state or incomplete raw receipt stops and retains originals. No EVID or release."}
if __name__=="__main__":
 print(digest(protocol()))
