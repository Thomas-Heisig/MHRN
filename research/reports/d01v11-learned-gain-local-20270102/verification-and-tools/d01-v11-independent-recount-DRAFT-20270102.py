"""""Independent V11 full raw recount. Only Python standard library; no MHRN imports.""""" 
from pathlib import Path
import hashlib,json,gzip,math,random,itertools,sys
from fractions import Fraction
from collections import Counter
sha=lambda b:hashlib.sha256(b).hexdigest()
dig=lambda x:sha(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
j=lambda p:json.loads(p.read_bytes())
SCHEMA='MHRN_D01_V11_LEARNED_GAIN'
SEEDS=tuple(range(43501,43513)); GAINS=(1.,4./3.,2.); COUNTS=(2,3,4)
ARMS=('learned','blind','shuffled','off','fixed-high','oracle')
splits=['A','B','C'];pairs=[(0,0),(0,1),(1,0),(1,1)]
def rng(seed,stream,index=0):
 return random.Random(int.from_bytes(hashlib.sha256(f'{SCHEMA}:{seed}:{stream}:{index}'.encode()).digest(),'big'))
def offsets(rr,drops):
 missing=set(rr.sample(range(4),drops));return [None if i in missing else rr.randrange(3) for i in range(4)]
def stim(a,b,aa,bb):return {'a':a,'b':b,'offsets_a':aa,'offsets_b':bb}
def training(seed):
 for epoch in range(160):
  pp=pairs[:];rng(seed,'training-order',epoch).shuffle(pp)
  for i,(a,b) in enumerate(pp):
   rr=rng(seed,'training-degrade',epoch*4+i)
   d=2 if epoch>=80 and epoch%2==1 else 1
   yield epoch,stim(a,b,[0]*4,[0]*4) if epoch<80 else stim(a,b,offsets(rr,d),offsets(rr,d))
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
def trace(steps,pre,post):
 last_pre=last_post=last_decay=None;value=0.
 for tick,events in enumerate(steps):
  pre_spiked=pre in events;post_spiked=post in events
  if not (pre_spiked or post_spiked):continue
  delta=0.
  if pre_spiked and last_post is not None and last_post<tick:delta-=math.exp((last_post-tick)/20.)
  if post_spiked and last_pre is not None and last_pre<tick:delta+=math.exp(-(tick-last_pre)/20.)
  if delta!=0.:
   if last_decay is not None and tick>last_decay:value*=math.exp(-(tick-last_decay)/200.)
   last_decay=tick;value+=delta
  if pre_spiked:last_pre=tick
  if post_spiked:last_post=tick
 if last_decay is not None and 14>last_decay:value*=math.exp(-(14-last_decay)/200.)
 return value

def commitment(row,hidden,outputs,ids):
 c=row['commitment'];ticks=[set(x) for x in c['spikes']];assert len(ticks)==15 and all(len(x)==len(y) and x<=ids for x,y in zip(ticks,c['spikes'],strict=True));counts=[sum(len(x&g) for x in ticks) for g in hidden];outs=[sum(len(x&g) for x in ticks) for g in outputs];action=None if outs[0]==outs[1] else int(outs[1]>outs[0]);assert counts==c['hidden_counts'] and outs==c['output_counts'] and action==c['action'] and len(c['state_trace_sha256'])==64
 arrays=row['native_arrays'];assert set(arrays['neuron_ids'])==ids and len(arrays['neuron_ids'])==38 and dig(arrays)==c['state_trace_sha256'];assert all(len(arrays[k])==15 and all(len(t)==38 and all(math.isfinite(x) for x in t) for t in arrays[k]) for k in ('voltage','adaptation','external_current'));return ticks,counts,outs,action
def native_gate(row,inp,he,oe,st,expected_gain):
 from collections import Counter
 c=row['gate'];assert c['boundary_tick']==3
 spikes=[set(x) for x in row['commitment']['spikes']];sensor=set(inp)
 assert len(spikes)==15 and all(t<=sensor for t in spikes[:4]) and not any(t&sensor for t in spikes[3:])
 # Exogenous injection timing only, never used to derive matched gain.
 for tick,cur in enumerate(row['native_arrays']['external_current'][:3]):
  ids=row['native_arrays']['neuron_ids'];expected={inp[var*8+st[key]*4+i] for var,key,offs in ((0,'a','offsets_a'),(1,'b','offsets_b')) for i,t in enumerate(st[offs]) if t==tick}
  assert cur==[400. if n in expected else 0. for n in ids]
 rails=[];offsets=[]
 for var in range(2):
  groups=[inp[var*8:var*8+4],inp[var*8+4:var*8+8]];found={}
  for t,events in enumerate(spikes[:3]):
   for n in events.intersection(set(groups[0]+groups[1])):
    assert n not in found;found[n]=t
  chosen=[i for i,rail in enumerate(groups) if set(rail)&set(found)];assert len(chosen)==1
  rails.append(chosen[0]);offsets.append([found.get(n)for n in groups[chosen[0]]])
 obs=stim(rails[0],rails[1],offsets[0],offsets[1]);assert obs==c['observed']
 g=expected_gain;assert c['gain']==g and row['gain']==g and row['gain_action']==GAINS.index(g) and row['context']==count(obs)
 expected=[(pre,post,t+4,60.,60.*g)for t,sp in enumerate(spikes[:3])for pre,post in he if pre in sp]
 expected.sort(key=lambda x:(x[2]%5,int(x[0]),int(x[1])))
 assert c['events']==[list(x)for x in expected] and c['queued']==len(expected)
 pending=Counter();deliver=[];queued=[]
 for t,sp in enumerate(spikes):
  n=pending.pop(t,0);deliver.append(n)
  for pre,post in he:
   if pre in sp:pending[t+4]+=1
  for pre,post in oe:
   if pre in sp:pending[t+1]+=1
  queued.append(sum(pending.values()))
 assert c['delivered_counts']==deliver and c['queued_counts']==queued and all(x==0 for x in deliver[:4])
 return count(obs)

def count(st):
 n=sum(i is not None for i in st['offsets_a']);assert n==sum(i is not None for i in st['offsets_b']) and n in COUNTS;return n
def schedule(seed):
 seen={dig(st) for _,st in training(seed)}
 def unique(rr,a,b,n):
  for _ in range(10000):
   x=stim(a,b,offsets(rr,4-n),offsets(rr,4-n));k=dig(x)
   if k not in seen:seen.add(k);return x
  raise AssertionError('unique schedule exhausted')
 rr=rng(seed,'probes')
 probes=[{'stimulus':unique(rr,a,b,n),'action':action} for n in COUNTS for action in range(3) for a,b in pairs for _ in range(8)]
 rng(seed,'probe-order').shuffle(probes)
 hold={}
 for h,n in zip(splits,(4,3,2),strict=True):
  rr=rng(seed,'heldout-'+h);rows=[unique(rr,a,b,n) for a,b in pairs for _ in range(12)];rr.shuffle(rows);hold[h]=rows
 assert len({dig(x['stimulus']) for x in probes})==288 and len({dig(x) for h in splits for x in hold[h]})==144
 return probes,hold
def reward_order(s):
 ids=list(range(288));rng(s,'reward-shuffle').shuffle(ids);return ids
def table(blind=False):return {'blind':blind,'sums':[[0]*3 for _ in range(3)],'counts':[[0]*3 for _ in range(3)]}
def update(t,n,a,z):
 assert n in COUNTS and a in range(3) and type(z) is int and z in (-1,1)
 i=0 if t['blind'] else COUNTS.index(n);t['sums'][i][a]+=z;t['counts'][i][a]+=1
def choose(t,n):
 i=0 if t['blind'] else COUNTS.index(n)
 vals=[Fraction(z,max(1,k)) for z,k in zip(t['sums'][i],t['counts'][i],strict=True)]
 return vals.index(max(vals))
def snapshot(t):return {**t,'choices':[choose(t,n) for n in COUNTS]}
def init(seed):
 rr=random.Random(int.from_bytes(hashlib.sha256(f'native-hidden-coincidence-engineering-v1:{seed}:initial:0'.encode()).digest(),'big'))
 return {'schema':'native-hidden-coincidence-engineering-v1','seed':seed,'episode':0,'weights':[60.]*128+[rr.uniform(35.,65.) for _ in range(96)]}
def check_row(x,state,st,g,header,train):
 assert x['episode']==state['episode'] and x['stimulus']==st and x['before']==dig(state)
 edges=[tuple(e) for e in header['edges']];oe=edges[128:];he=edges[:128];inp=header['input_order'];hidden=[set(q) for q in header['hidden_groups']];outputs=[set(q) for q in header['output_groups']];ids=set(header['neuron_ids'])
 ticks,_,outs,action=commitment(x,hidden,outputs,ids)
 n=native_gate(x,inp,he,oe,st,g)
 # Input injection verified by native_gate. All other current must be zero except declared train exploration at tick9.
 arrays=x['native_arrays'];order=arrays['neuron_ids'];output_order=header['output_order']
 rr=random.Random(int.from_bytes(hashlib.sha256(f"native-hidden-coincidence-engineering-v1:{state['seed']}:exploration:{state['episode']}".encode()).digest(),'big'))
 noise=[rr.uniform(0.,400.) for _ in output_order] if train else []
 for t,cur in enumerate(arrays['external_current'][3:],start=3):
  inject=dict(zip(output_order,noise)) if train and t==9 else {}
  assert cur==[inject.get(cell,0.) for cell in order]
 target=st['a']^st['b'];reward=1 if action==target else -1
 assert x['target_after_commit']==target and x['outcome_reward']==reward and x['native_feedback']==(reward if train else 0)
 traces=[trace(ticks,a,b) for a,b in oe] if train else [0.]*96
 assert len(traces)==len(x['eligibility']) and all(math.isclose(a,b,rel_tol=0,abs_tol=1e-12) for a,b in zip(traces,x['eligibility'],strict=True))
 before=state['weights'];new=before[:128]+[min(200.,max(0.,w+3.65*reward*e)) if train and abs(e)>1e-12 else w for w,e in zip(before[128:],x['eligibility'],strict=True)]
 delta=[[i,u,v] for i,(u,v) in enumerate(zip(before,new,strict=True)) if u!=v]
 assert delta==x['reward_weight_deltas'] and len(delta)==x['native_reward_updates']
 nxt={**state,'episode':state['episode']+1,'weights':new};assert dig(nxt)==x['after'];return nxt,n,reward,outs,action,len(delta)
def main(r,out):
 f=j(r/'frozen.json');assert not (r/'invalid.json').exists()
 freeze=sha((r/'frozen.json').read_bytes());plan=f['protocol'];assert f['protocol_sha256']=='a2ba19801aef8b4b1182180dc2de96a4676df7469594ab9e29818088c2a0df32' and dig(plan)==f['protocol_sha256'] and sha((r/'seed-check.json').read_bytes())==f['seed_receipt']['sha256']
 assert plan['seeds']==list(SEEDS) and plan['arms']==list(ARMS) and plan['actions']==list(GAINS)
 a=j(r/'analysis.json');assert a['freeze_sha256']==freeze and a['source_commit']==f['verification']['commit'] and a['evidence_promoted'] is False
 index={x['raw']:x for x in a['raw_receipts']};assert len(index)==12
 scores=[];hashes={};updates=0;rows=0;all_tables=[]
 for seed,hsh in zip(SEEDS,plan['schedule_hashes'],strict=True):
  probes,hold=schedule(seed)
  assert hsh=={'seed':seed,'wiring':dig(graph(seed,'partial-1')),'training':dig([{'epoch':e,'stimulus':st} for e,st in training(seed)]),'probes':dig(probes),'holdout':{h:dig(hold[h]) for h in splits},'shuffle':dig(reward_order(seed))}
  name=f'{seed}.jsonl.gz';raw=(r/'arms'/name).read_bytes();assert sha(raw)==index[name]['sha256'] and len(raw)==index[name]['bytes'] and index[name]['episodes']==1792;hashes[name]=sha(raw)
  with gzip.open(r/'arms'/name,'rt',encoding='utf-8') as file:
   read=lambda:json.loads(next(file))
   h=read();state=init(seed);assert h['phase']=='header' and h['seed']==seed and h['initial_state']==state and h['initial_sha256']==dig(state)
   inp=h['input_order'];hid=h['hidden_order'];op=h['output_order'];ids=set(h['neuron_ids']);assert len(inp)==len(hid)==16 and len(op)==6 and len(ids)==38 and len(set(inp+hid+op))==38 and set(inp+hid+op)==ids
   assert h['edges']==[[inp[i],hid[k]] for k,row in enumerate(graph(seed,'partial-1')) for i in row]+[[u,v] for u in hid for v in op]
   for epoch,st in training(seed):
    x=read();assert x['phase']=='train' and x['epoch']==epoch
    state,n,z,outs,action,u=check_row(x,state,st,4./count(st),h,True);updates+=u;rows+=1
   frozen=state;cal=read();assert cal=={'phase':'calibrated','frozen_state':frozen,'frozen_sha256':dig(frozen)}
   tables={'learned':table(),'blind':table(True),'shuffled':table(),'off':table()};obs=[]
   for i,probe in enumerate(probes):
    x=read();assert x['phase']=='probe' and x['i']==i
    state,n,z,outs,action,u=check_row(x,state,probe['stimulus'],GAINS[probe['action']],h,False);assert state['weights']==frozen['weights'] and u==0;rows+=1
    obs.append((n,probe['action'],z))
    for k in ('learned','blind'):update(tables[k],n,probe['action'],z)
    assert x['learned_after']==snapshot(tables['learned']) and x['blind_after']==snapshot(tables['blind'])
   order=reward_order(seed)
   for i,k in enumerate(order):n,act,_=obs[i];update(tables['shuffled'],n,act,obs[k][2])
   frozen_tables={k:snapshot(v) for k,v in tables.items()};pol=read()
   assert pol=={'phase':'policies','tables':frozen_tables,'shuffle_order':order,'frozen_weights_sha256':dig(frozen['weights'])}
   holdout_state=state;local=[]
   for arm in ARMS:
    state=holdout_state
    for split in splits:
     correct=covered=silent=0
     for i,st in enumerate(hold[split]):
      x=read();assert (x['phase'],x['arm'],x['split'],x['i'])==('holdout',arm,split,i)
      n=count(st);action=choose(tables[arm],n) if arm in tables else 2 if arm=='fixed-high' else GAINS.index(4./n)
      state,n,z,outs,actual,u=check_row(x,state,st,GAINS[action],h,False);assert state['weights']==frozen['weights'] and u==0;rows+=1
      correct+=int(z==1);covered+=int(actual is not None);silent+=int(outs==[0,0])
     local.append({'seed':seed,'arm':arm,'split':split,'correct':correct,'covered':covered,'silent':silent,'trials':48})
   assert read()=={'phase':'footer','scores':local,'frozen_weights_sha256':dig(frozen['weights']),'tables':frozen_tables} and next(file,None) is None
   scores.extend(local);all_tables.append({'seed':seed,'tables':frozen_tables})
 assert scores==a['scores'] and len(scores)==216 and rows==21504
 idx={(x['seed'],x['arm'],x['split']):x['correct'] for x in scores};g=lambda s,arm,h:idx[s,arm,h]
 threshold=all(g(s,arm,h)>=(36 if h=='C' else 44) for s in SEEDS for arm in ('learned','oracle') for h in splits)
 diffs={arm:[min(g(s,'learned',h) for h in splits)-min(g(s,arm,h) for h in splits) for s in SEEDS] for arm in ('blind','shuffled','off')}
 pv={k:sum(sum(u*v for u,v in zip(sign,d,strict=True))>=sum(d) for sign in itertools.product((-1,1),repeat=len(d)))/2**len(d) for k,d in diffs.items()};holm={};last=0.
 for i,(k,v) in enumerate(sorted(pv.items(),key=lambda x:x[1])):last=max(last,min(1.,v*(len(pv)-i)));holm[k]=last
 means={k:sum(d)/len(d) for k,d in diffs.items()};primary=threshold and all(v>=4 for v in means.values()) and all(v<=.05 for v in holm.values())
 assert threshold==a['thresholds_met'] and diffs==a['paired_differences'] and holm==a['holm_p'] and means==a['mean_gain'] and primary==a['all_primary_requirements_met']
 result={'classification':'READ_ONLY_INDEPENDENT_DATA_RECOUNT_NOT_EVID','source_commit':a['source_commit'],'freeze_sha256':freeze,'analysis_sha256':sha((r/'analysis.json').read_bytes()),'complete_seeds':12,'training_episodes':7680,'probe_episodes':3456,'holdout_episodes':10368,'native_ticks':rows*15,'native_gate_transactions':rows,'native_eligibility_trace_pairs':7680*96,'native_weight_updates':updates,'thresholds_met':threshold,'holm_p':holm,'mean_gain':means,'all_primary_requirements_met':primary,'scores':scores,'tables':all_tables,'raw_sha256':hashes,'evidence_promoted':False}
 out.open('x',encoding='utf-8').write(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k not in ('scores','tables','raw_sha256')})
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
