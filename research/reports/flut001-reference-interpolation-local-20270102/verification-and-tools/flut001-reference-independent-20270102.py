"""Independent stdlib audit of frozen FLUT001; no MHRN imports."""
import pathlib,sys,json,hashlib,gzip,random,itertools,statistics
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);j=lambda p:json.loads(p.read_bytes());sha=lambda b:hashlib.sha256(b).hexdigest();dig=lambda x:sha(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
Q=65535;radius=6144;anchors=tuple(8192+6144*k for k in range(9));seeds=tuple(range(43001,43013));functions=('linear','curve','triangle');arms=('analog','guarded-analog','nearest','linear','exact','binary');schema='MHRN_FLUT001_INTERPOLATION_BOUNDARY_V1'
f=j(root/'frozen.json');p=f['protocol'];assert f['protocol_sha256']==dig(p) and p['schema']==schema and p['seeds']==list(seeds) and p['anchors']==list(anchors) and p['radius']==radius and p['functions']==list(functions) and p['arms']==list(arms) and not (root/'invalid.json').exists()
raw=root/'raw.jsonl.gz';receipt=j(root/'receipt.json');assert receipt['raw_sha256']==sha(raw.read_bytes()) and receipt['freeze_sha256']==sha((root/'frozen.json').read_bytes()) and receipt['evidence_promoted'] is False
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
def predict(arm,obs,x):
 anc=dict(obs);inside=anchors[0]<=x<=anchors[-1]
 if arm in ('analog','guarded-analog'):
  if arm=='guarded-analog' and not inside:return None,[],None,None
  ms=[(i,max(0,(radius-abs(c-x))*Q//radius),v)for i,(c,v) in enumerate(obs) if abs(c-x)<radius]
  if not ms:return None,[],0,None
  return sum(w*v for _,w,v in ms)//sum(w for _,w,_ in ms),[i for i,_,_ in ms],max(w for _,w,_ in ms),None
 if not inside:return None,[],None,None
 if arm=='exact':return anc.get(x),[],None,None
 n=min(anchors,key=lambda a:(abs(a-x),a))
 if arm=='nearest':return anc[n],[],None,None
 if arm=='binary':return (Q if anc[n]>=Q//2 else 0),[],None,None
 if x in anc:return anc[x],[],None,None
 l=max(a for a in anchors if a<x);h=min(a for a in anchors if a>x)
 return (anc[l]*(h-x)+anc[h]*(x-l))//(h-l),[],None,None
scores=[];rows=0
with gzip.open(raw,'rt',encoding='utf-8')as stream:
 for seed in seeds:
  for fn in functions:
   obs=train(seed,fn);t=json.loads(next(stream));assert t['phase']=='train' and t['seed']==seed and t['function']==fn and t['observations']==[list(x)for x in obs] and t['prototypes']==[{'id':i,'center':x,'output':v,'radius':radius,'support':0,'opposition':0}for i,(x,v)in enumerate(obs)]
   assert all(t['config']['settings'][k]==v for k,v in p['model'].items()) and t['config']['backend']=='cpu_reference'
   for arm in arms:
    stats={}
    for split,xs in points(seed).items():
     accept=0;err=0;covered_err=0
     for x in xs:
      v,matched,activation,confidence=predict(arm,obs,x);y=target(seed,fn,x) if split=='inside' else None
      row=json.loads(next(stream));assert row=={'phase':'holdout','seed':seed,'function':fn,'arm':arm,'split':split,'x':x,'target':y,'value':v,'matched':matched,'activation':activation,'confidence':confidence};rows+=1
      accept+=int(v is not None)
      if split=='inside':
       e=Q if v is None else abs(v-y);err+=e
       if v is not None:covered_err+=e
     stats[split]={'n':len(xs),'covered':accept,'coverage':accept/len(xs),'penalized_mae':err/len(xs) if split=='inside' else None,'conditional_mae':covered_err/accept if split=='inside' and accept else None}
    scores.append({'seed':seed,'function':fn,'arm':arm,'stats':stats,'combined_loss':(stats['inside']['penalized_mae']/Q+(stats['near_ood']['covered']+stats['far_ood']['covered'])/64)/2})
 assert next(stream,None) is None
assert rows==41472 and len(scores)==216 and receipt['rows']==rows and receipt['blocks']==36
idx={(s['seed'],s['function'],s['arm']):s['stats'] for s in scores}
mae=lambda seed,arm:statistics.mean(idx[seed,fn,arm]['inside']['penalized_mae'] for fn in functions)
thresholds=all(idx[s,f,'analog']['inside']['coverage']>=.95 and idx[s,f,'analog']['near_ood']['coverage']<=.05 and idx[s,f,'analog']['far_ood']['coverage']<=.05 for s in seeds for f in functions)
diff={a:[(mae(s,a)-mae(s,'analog'))/Q for s in seeds] for a in ('binary','exact','nearest')}
pv={a:sum(sum(u*v for u,v in zip(sign,d,strict=True))>=sum(d)-1e-14 for sign in itertools.product((-1,1),repeat=len(d)))/2**len(d)for a,d in diff.items()};holm={};last=0.
for i,(a,v) in enumerate(sorted(pv.items(),key=lambda x:x[1])):last=max(last,min(1.,v*(len(pv)-i)));holm[a]=last
gain={a:statistics.mean(d) for a,d in diff.items()};linear_distance={str(s):abs(mae(s,'analog')-mae(s,'linear')) for s in seeds}
primary=thresholds and gain['binary']>=.02 and gain['exact']>=.02 and gain['nearest']>=.005 and all(v<=.05 for v in holm.values()) and all(v<=2 for v in linear_distance.values())
result={'classification':'INDEPENDENT_REFERENCE_DATA_RECOUNT_NOT_SNN_NOT_EVID','source_commit':receipt['source_commit'],'freeze_sha256':receipt['freeze_sha256'],'raw_sha256':receipt['raw_sha256'],'complete_arms':216,'rows':rows,'scores':scores,'coverage_thresholds_met':thresholds,'mean_normalized_mae_gain':gain,'holm_p':holm,'linear_absolute_mae_difference_by_seed':linear_distance,'all_primary_requirements_met':primary,'evidence_promoted':False}
out.open('x',encoding='utf-8').write(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k!='scores'})
