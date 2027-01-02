import hashlib,json,random,sys
sha=lambda b:hashlib.sha256(b).hexdigest()
dig=lambda x:sha(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
from src.research import d01_v8_availability_normalization_plan as p
plan=p.protocol()
SCHEMA='MHRN_D01_V8_AVAILABILITY_NORMALIZATION'
seeds=list(range(42901,42913));matrix=[('partial-1',x) for x in ('matched','native','fixed-high','shuffled-dose','learning-off','random-label','reward-yoked')]+[('original','native')]
splits=['A','B','C'];pairs=[(0,0),(0,1),(1,0),(1,1)]
assert plan['seeds']==seeds and plan['matrix']==[list(x) for x in matrix] and plan['splits']==splits
def rng(seed,stream,index=0):
 return random.Random(int.from_bytes(hashlib.sha256(f'{SCHEMA}:{seed}:{stream}:{index}'.encode()).digest(),'big'))
def offsets(rr,drops):
 missing=set(rr.sample(range(4),drops));return [None if i in missing else rr.randrange(3) for i in range(4)]
def stim(a,b,aa,bb):return {'a':a,'b':b,'offsets_a':aa,'offsets_b':bb}
def training(seed,severe=True):
 for epoch in range(160):
  pp=pairs[:];rng(seed,'training-order',epoch).shuffle(pp)
  for i,(a,b) in enumerate(pp):
   rr=rng(seed,'training-degrade',epoch*4+i)
   d=2 if severe and epoch>=80 and epoch%2==1 else 1
   yield epoch,stim(a,b,[0]*4,[0]*4) if epoch<80 else stim(a,b,offsets(rr,d),offsets(rr,d))
def heldout(seed,split):
 rr=rng(seed,'holdout-'+split);drops=splits.index(split);result=[stim(a,b,offsets(rr,drops),offsets(rr,drops)) for a,b in pairs for _ in range(12)];rr.shuffle(result);return result
def labels(seed):
 result={}
 for i,pair in enumerate(pairs):
  x=[0]*80+[1]*80;rng(seed,'random-label',i).shuffle(x);result[pair]=x
 return result
def reward_order(seed):
 x=list(range(640));rng(seed,'reward-yoke').shuffle(x);return x
def donor(seed):return seeds[(seeds.index(seed)+1)%12]
def graph(seed,variant):
 rows=[set(range(a*4,a*4+4))|set(range(8+b*4,12+b*4)) for a,b in pairs for _ in range(4)]
 if variant=='partial-1':
  rr=random.Random(int.from_bytes(hashlib.sha256(f'MHRN_D01_V4C0_PARTIAL_TOPOLOGY_CALIBRATION:{seed}:nested-switches'.encode()).digest(),'big'))
  for _ in range(65536):
   i,k=rr.sample(range(16),2);a,b=rr.sample(range(16),2)
   if a in rows[i] and b in rows[k] and b not in rows[i] and a not in rows[k]:
    rows[i].remove(a);rows[k].remove(b);rows[i].add(b);rows[k].add(a);break
  else:raise AssertionError('no switch')
 return [sorted(x) for x in rows]
def avail(st):
 n=sum(x is not None for x in st['offsets_a']);assert n==sum(x is not None for x in st['offsets_b']) and n in (2,3,4)
 return 4.0/n
def shuffled(seed,phase):
 values=[avail(st) for _,st in training(seed)] if phase=='train' else [avail(st) for h in splits for st in heldout(seed,h)]
 rng(seed,'shuffled-gain-'+phase).shuffle(values)
 return values
def gain(arm,st,dose):
 return 1. if arm=='native' else 2. if arm=='fixed-high' else dose if arm=='shuffled-dose' else avail(st)
def effective(state,g):
 assert all(w==60. for w in state['weights'][:128])
 return {**state,'weights':[w*g for w in state['weights'][:128]]+state['weights'][128:]}
for ss,x in zip(seeds,plan['seed_schedule_hashes'],strict=True):
 assert x['seed']==ss and x['wiring']=={v:dig(graph(ss,v)) for v in ('original','partial-1')} and x['training']==dig([{'epoch':e,'stimulus':st} for e,st in training(ss)]) and x['holdout']=={h:dig(heldout(ss,h)) for h in splits} and x['labels']==dig(list(labels(ss).values())) and x['reward_order']==dig(reward_order(ss)) and x['shuffled_gains']=={phase:dig(shuffled(ss,phase)) for phase in ('train','holdout')}

print('independent source schedule hashes checked, 12 seeds')
