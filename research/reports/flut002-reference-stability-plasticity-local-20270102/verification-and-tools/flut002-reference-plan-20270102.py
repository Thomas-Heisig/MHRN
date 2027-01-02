"""Prospective 2D reference-model stability/plasticity factorial."""
import random, hashlib, json, itertools
Q=65535;SCHEMA="MHRN_FLUT002_DISTANCE_FORMATION_RADIUS_FACTORIAL_V1";SOURCE_COMMIT="5902006d2bc2bdbef217440e0efb10e6fab64ceb"
SEEDS=tuple(range(43201,43213));MATRIX=tuple(itertools.product(("manhattan","chebyshev","rms"),("centroid","ema"),("fixed","adaptive"),(1,16384)))
CENTERS=tuple((10000+14000*i,12000+18000*j,(i+j)%2*Q)for i in range(4)for j in range(3))
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def rng(seed,tag):return random.Random(int.from_bytes(hashlib.sha256(f"{SCHEMA}:{seed}:{tag}".encode()).digest(),"big"))
def data(seed):
    assert seed in SEEDS
    dr=rng(seed,"drift");shifts=[(dr.choice((-5500,5500)),dr.choice((-5500,5500))) for _ in CENTERS]
    used=set()
    def generate(phase,kind):
        r=rng(seed,f"{phase}-{kind}");rows=[]
        for i,(x,y,label) in enumerate(CENTERS):
            dx,dy=shifts[i] if phase else (0,0)
            for _ in range(8):
                while True:
                    z=(x+dx+r.randrange(-2300,2301),y+dy+r.randrange(-2300,2301))
                    assert all(0<=v<=Q for v in z)
                    if z not in used:used.add(z);break
                rows.append([list(z),label,i])
        r.shuffle(rows);return rows
    return {"train0":generate(0,"train"),"train1":generate(1,"train"),"old":generate(0,"holdout"),"new":generate(1,"holdout")}
def config(cell):
    metric,formation,radius,threshold=cell
    return {"dimensions":2,"distance_metric":metric,"formation":formation,"center_learning_rate":Q//4,"initial_radius":5000,"minimum_radius":5000 if radius=="fixed" else 2000,"maximum_radius":5000 if radius=="fixed" else 10000,"radius_expand":0 if radius=="fixed" else Q//8,"radius_shrink":0 if radius=="fixed" else Q//8,"min_membership":threshold,"max_prototypes":256,"max_archive":512,"negative_evidence":True,"correct_negative_evidence":True,"promotion_enabled":False,"composition_enabled":False,"coactivation_enabled":False,"sequence_enabled":False,"signed_reward_enabled":False,"inhibition_strength":0,"extrapolation_mode":"abstain","novelty_policy":"fixed","recall_mode":"weighted"}
def protocol():
    return {"schema":SCHEMA,"classification":"PROSPECTIVE_CPU_REFERENCE_DATA_NOT_SNN_NOT_EVID","research_questions":["RQ-FLUT-002"],"source_commit":SOURCE_COMMIT,"seeds":list(SEEDS),"matrix":[list(x)for x in MATRIX],"centers":[list(x)for x in CENTERS],"schedule":"12 checkerboard clusters, 8 unique training points per class center in each of two phases, fixed ±5500 axis drift per center determined independently per seed, independent symmetric ±2300 integer jitter. 8 disjoint holdouts each center per phase, never update. Old holdout before drift and after drift; new holdout after drift. Same seeds and observations across every factorial arm.","factors":{"distance":["averaged Manhattan","Chebyshev","integer RMS"],"formation":["centroid","EMA Q//4"],"radius":["fixed5000","positive-expand/false-prediction-shrink Q//8 between 2000-10000"],"min_membership":[1,16384]},"controls":"24 full factorial combinations, same prototypes/archive limit and identical train/split order, signed reward/binding disabled. No posthoc selecting best config as confirmatory.","metrics":"Each holdout unique coverage, correct including abstention loss, conditional accuracy undefined if no coverage, old retention (old-after minus old-before), new adaptation; category count, mixed-label prototypes, pending backlog. Independent replay of every assignment and state transition.","primary":"Seed-paired marginal adaptive radius vs fixed across the other 12 factors. Mean new correct fraction improvement >=0.02 and one-sided exact 12-seed sign-flip p<=.05; each seed marginal old-after fraction noninferior to fixed by <=0.02. Report full factorial descriptively; no other confirmatory tests. All 288 cells complete; no pending under identical cap. Failure preserved; no general superiority or native SNN claim.","budget":{"cells":288,"train_episodes":55296,"holdout_queries":82944,"max_prototypes":256,"ram_reserve_bytes":4*1024**3,"disk_reserve_bytes":8*1024**3,"wall_seconds":300},"configurations":[config(c)for c in MATRIX],"data_hashes":[{"seed":s,"sha256":digest(data(s))}for s in SEEDS],"stop":"Any source or invalid raw/independent replay discrepancy, resource cap or incomplete cell invalidates composite; preserve all artifacts. No EVID or release."}
if __name__=="__main__":print(digest(protocol()))
