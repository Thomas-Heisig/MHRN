"""Independent stdlib full raw replay of FLUT002."""
import json,gzip,sys,pathlib,hashlib,random,itertools,statistics,math
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);j=lambda p:json.loads(p.read_bytes());sha=lambda b:hashlib.sha256(b).hexdigest();dig=lambda x:sha(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
Q=65535;schema="MHRN_FLUT002_DISTANCE_FORMATION_RADIUS_FACTORIAL_V1";seeds=tuple(range(43201,43213));matrix=tuple(itertools.product(("manhattan","chebyshev","rms"),("centroid","ema"),("fixed","adaptive"),(1,16384)))
centers=tuple((10000+14000*i,12000+18000*j,(i+j)%2*Q)for i in range(4)for j in range(3))
def rng(s,tag):return random.Random(int.from_bytes(hashlib.sha256(f"{schema}:{s}:{tag}".encode()).digest(),"big"))
def data(s):
 d=rng(s,"drift");shifts=[(d.choice((-5500,5500)),d.choice((-5500,5500))) for _ in centers];used=set();o={}
 for phase,kind,key in ((0,"train","train0"),(1,"train","train1"),(0,"holdout","old"),(1,"holdout","new")):
  rr=rng(s,f"{phase}-{kind}");rows=[]
  for i,(x,y,label) in enumerate(centers):
   dx,dy=shifts[i]if phase else(0,0)
   for _ in range(8):
    while True:
     z=(x+dx+rr.randrange(-2300,2301),y+dy+rr.randrange(-2300,2301))
     assert all(0<=v<=Q for v in z)
     if z not in used:used.add(z);break
    rows.append([list(z),label,i])
  rr.shuffle(rows);o[key]=rows
 return o
def config(c):
 metric,formation,radius,threshold=c
 return {"dimensions":2,"distance_metric":metric,"formation":formation,"center_learning_rate":Q//4,"initial_radius":5000,"minimum_radius":5000 if radius=="fixed" else 2000,"maximum_radius":5000 if radius=="fixed" else 10000,"radius_expand":0 if radius=="fixed" else Q//8,"radius_shrink":0 if radius=="fixed" else Q//8,"min_membership":threshold,"max_prototypes":256,"max_archive":512,"negative_evidence":True,"correct_negative_evidence":True,"promotion_enabled":False,"composition_enabled":False,"coactivation_enabled":False,"sequence_enabled":False,"signed_reward_enabled":False,"inhibition_strength":0,"extrapolation_mode":"abstain","novelty_policy":"fixed","recall_mode":"weighted"}
def member(v,z,c):
 delta=[abs(a-b) for a,b in zip(v['center'],z,strict=True)];dist=max(delta) if c['distance_metric']=='chebyshev' else math.isqrt(sum(x*x for x in delta)//len(delta)) if c['distance_metric']=='rms' else sum(delta)//len(delta)
 return max(0,(v['radius']-dist)*Q//v['radius'])
def recall(protos,z,c):
 ms=[(p,member(p,z,c))for p in protos];ms=[(p,w)for p,w in ms if w>=c['min_membership']]
 if not ms:return None,[],0,None,ms
 val=sum(p['output']*w for p,w in ms)//sum(w for p,w in ms);voted=[(p,w)for p,w in ms if p['support']+p['opposition']>0]
 conf=sum((Q*p['support']//(p['support']+p['opposition']))*w for p,w in voted)//sum(w for _,w in voted) if voted else None
 return val,[p['id']for p,_ in ms],max(w for _,w in ms),conf,ms
def observe(protos,z,label,c):
 val,_,_,_,ms=recall(protos,z,c)
 if not ms:
  p={'id':len(protos),'center':z[:],'radius':5000,'count':0,'sums':[0,0],'analog_count':0,'analog_sum':0,'support':0,'opposition':0,'output':None};protos.append(p)
 else:p=max(ms,key=lambda t:(t[1],-t[0]['id']))[0]
 outcome='unknown_prediction'
 if val is not None:
  actual=val>=Q//2;desired=label>=Q//2;outcome={(True,True):'TP',(False,False):'TN',(True,False):'FP',(False,True):'FN'}[actual,desired]
  if outcome in ('TP','TN'):
   p['support']+=1
   if outcome=='TP' and c['radius_expand']:p['radius']=min(c['maximum_radius'],p['radius']+max(1,p['radius']*c['radius_expand']//Q))
  else:
   p['opposition']+=1
   if c['radius_shrink']:p['radius']=max(c['minimum_radius'],p['radius']-max(1,p['radius']*c['radius_shrink']//Q))
 p['count']+=1;p['sums']=[x+y for x,y in zip(p['sums'],z,strict=True)]
 if c['formation']=='ema':p['center']=[(a*(Q-c['center_learning_rate'])+b*c['center_learning_rate'])//Q for a,b in zip(p['center'],z,strict=True)]
 else:p['center']=[x//p['count']for x in p['sums']]
 p['analog_count']+=1;p['analog_sum']+=label;p['output']=p['analog_sum']//p['analog_count']
 return val,outcome,p
f=j(root/'frozen.json');p=f['protocol'];assert f['protocol_sha256']==dig(p) and p['schema']==schema and p['seeds']==list(seeds) and p['matrix']==[list(x)for x in matrix] and p['configurations']==[config(x)for x in matrix] and p['data_hashes']==[{'seed':s,'sha256':dig(data(s))}for s in seeds]
raw=root/'raw.jsonl.gz';receipt=j(root/'receipt.json');assert not (root/'invalid.json').exists() and receipt['raw_sha256']==sha(raw.read_bytes()) and receipt['freeze_sha256']==sha((root/'frozen.json').read_bytes()) and receipt['evidence_promoted'] is False
rows=0;scores=[]
with gzip.open(raw,'rt',encoding='utf-8')as stream:
 for seed in seeds:
  dt=data(seed)
  for cell in matrix:
   c=config(cell);h=json.loads(next(stream));assert h['phase']=='header' and h['seed']==seed and h['cell']==list(cell) and all(h['config']['settings'][k]==v for k,v in c.items())
   ps=[];ep=0;stats={}
   for which,stage in (('train0',None),('old','old-before'),('train1',None),('old','old-after'),('new','new-after')):
    correct=covered=0
    for z,label,cluster in dt[which]:
     row=json.loads(next(stream));rows+=1
     if stage is None:
      val,o,proto=observe(ps,z,label,c);assert row=={'phase':'train','stage':which,'episode':ep,'z':z,'label':label,'cluster':cluster,'recalled':val,'outcome':o,'assigned':proto['id'],'prototype_after':proto,'category_count':len(ps)};ep+=1
     else:
      val,matched,activation,conf,_=recall(ps,z,c);assert row=={'phase':'holdout','stage':stage,'z':z,'label':label,'cluster':cluster,'value':val,'matched':matched,'activation':activation,'confidence':conf}
      covered+=int(val is not None);correct+=int(val is not None and (val>=Q//2)==(label>=Q//2))
    if stage is not None:stats[stage]={'correct':correct,'covered':covered,'trials':96,'conditional_accuracy':correct/covered if covered else None}
   end=json.loads(next(stream));assert ep==192 and end=={'phase':'footer','prototypes':ps,'pending':0,'raw_count':192}
   scores.append({'seed':seed,'cell':list(cell),'stats':stats,'categories':len(ps),'mixed_categories':sum(0<v['analog_sum']<Q*v['analog_count']for v in ps)})
 assert next(stream,None) is None
assert rows==138240 and len(scores)==288 and receipt['rows']==rows and receipt['cells']==288
def score(seed,mode,stage):return sum(x['stats'][stage]['correct']for x in scores if x['seed']==seed and x['cell'][2]==mode)/(12*96)
new=[score(s,'adaptive','new-after')-score(s,'fixed','new-after') for s in seeds];old=[score(s,'adaptive','old-after')-score(s,'fixed','old-after')for s in seeds]
pvalue=sum(sum(u*v for u,v in zip(sign,new,strict=True))>=sum(new)-1e-14 for sign in itertools.product((-1,1),repeat=len(new)))/2**len(new)
primary=statistics.mean(new)>=.02 and pvalue<=.05 and all(x>=-.02 for x in old)
result={'classification':'INDEPENDENT_REFERENCE_DATA_RECOUNT_NOT_SNN_NOT_EVID','source_commit':receipt['source_commit'],'freeze_sha256':receipt['freeze_sha256'],'raw_sha256':receipt['raw_sha256'],'cells':288,'train_episodes':55296,'holdout_queries':82944,'rows':rows,'scores':scores,'paired_new_fraction_gain':new,'paired_old_fraction_gain':old,'mean_new_gain':statistics.mean(new),'mean_old_gain':statistics.mean(old),'p_one_sided':pvalue,'all_primary_requirements_met':primary,'evidence_promoted':False}
out.open('x',encoding='utf-8').write(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k!='scores'})
