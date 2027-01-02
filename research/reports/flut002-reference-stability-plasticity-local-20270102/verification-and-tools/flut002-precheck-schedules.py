import json,hashlib,random,itertools,statistics,math,pathlib,sys
sha=lambda b:hashlib.sha256(b).hexdigest()
dig=lambda x:sha(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
f=json.loads(pathlib.Path(sys.argv[1]).read_bytes());p=f['protocol']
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

assert f['protocol_sha256']==dig(p) and p['schema']==schema and p['seeds']==list(seeds) and p['matrix']==[list(x)for x in matrix] and p['configurations']==[config(x)for x in matrix] and p['data_hashes']==[{'seed':s,'sha256':dig(data(s))}for s in seeds]
print('All 12 schedule and 24 config hashes independently verified')
