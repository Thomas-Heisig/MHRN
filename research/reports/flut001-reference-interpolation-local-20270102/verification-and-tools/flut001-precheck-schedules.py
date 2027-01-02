import json,hashlib,random,pathlib,runpy,sys
sha=lambda b:hashlib.sha256(b).hexdigest()
dig=lambda x:sha(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
p=json.loads(pathlib.Path(sys.argv[1]).read_bytes())['protocol']
Q=65535;radius=6144;anchors=tuple(8192+6144*k for k in range(9));seeds=tuple(range(43001,43013));functions=('linear','curve','triangle');arms=('analog','guarded-analog','nearest','linear','exact','binary');schema='MHRN_FLUT001_INTERPOLATION_BOUNDARY_V1'
def rng(seed,stream):return random.Random(int.from_bytes(hashlib.sha256(f'{schema}:{seed}:{stream}'.encode()).digest(),'big'))
def target(seed,fn,x):
 r=rng(seed,'function-'+fn);offset=r.randrange(3000,6001);amplitude=r.randrange(45000,54001);shift=r.randrange(-2048,2049)
 y=x if fn=='linear' else x*x//Q if fn=='curve' else max(0,Q-2*abs(x-(Q//2+shift)))
 return offset+amplitude*y//Q
def points(seed):
 r=rng(seed,'holdout');a=[x+d for x in anchors[:-1] for d in r.sample(range(1,radius),16)];b=[anchors[0]-d for d in r.sample(range(1,radius),16)]+[anchors[-1]+d for d in r.sample(range(1,radius),16)];c=[anchors[0]-d for d in r.sample(range(radius,anchors[0]+1),16)]+[anchors[-1]+d for d in r.sample(range(radius,Q-anchors[-1]+1),16)];r.shuffle(a);r.shuffle(b);r.shuffle(c);return {'inside':a,'near_ood':b,'far_ood':c}
def train(seed,fn):
 xs=list(anchors);rng(seed,'train-order-'+fn).shuffle(xs);return [(x,target(seed,fn,x)) for x in xs]
for s,h in zip(seeds,p['schedule_hashes'],strict=True):assert h=={'seed':s,'points':dig(points(s)),'train':{f:dig(train(s,f)) for f in functions}}

print('All 12 schedule and 36 training hashes independently verified')
