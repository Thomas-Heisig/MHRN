"""""Independent V12 full raw recount. Only Python standard library; no MHRN imports.""""" 
from pathlib import Path
import hashlib,json,gzip,math,random,itertools,sys
from fractions import Fraction
from collections import Counter
sha=lambda b:hashlib.sha256(b).hexdigest()
dig=lambda x:sha(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
j=lambda p:json.loads(p.read_bytes())
SCHEMA='MHRN_D01_V12_READOUT_GAIN_ROBUSTNESS'
SEEDS=tuple(range(43701,43713)); GAINS=(1.,4./3.,2.); COUNTS=(2,3,4)
CAL=('balanced','adaptive');ARMS=('learned-low','learned-high','blind','shuffled','off','fixed-high','oracle')
splits=['A','B','C'];pairs=[(0,0),(0,1),(1,0),(1,1)]
def rng(seed,stream,index=0):
 return random.Random(int.from_bytes(hashlib.sha256(f'{SCHEMA}:{seed}:{stream}:{index}'.encode()).digest(),'big'))
def offsets(rr,drops):
 missing=set(rr.sample(range(4),drops));return [None if i in missing else rr.randrange(3) for i in range(4)]
def stim(a,b,aa,bb):return {'a':a,'b':b,'offsets_a':aa,'offsets_b':bb}
def training(seed):
 for epoch in range(160):
  pp=pairs[:];rng(seed,'baseline-order',epoch).shuffle(pp)
  for i,(a,b) in enumerate(pp):
   rr=rng(seed,'baseline-degrade',epoch*4+i)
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
 def diagnostic_bank(stream,reps):
  rr=rng(seed,stream);rows=[unique(rr,a,b,n)for n in COUNTS for a,b in pairs for _ in range(reps)];rr.shuffle(rows);return rows
 initial=diagnostic_bank('initial-diagnostic',8)
 extra=[[unique(rng(seed,'extra-bank',slot),a,b,COUNTS[slot%3])for a,b in pairs]for slot in range(160)]
 diagnostics=[diagnostic_bank(f'diagnostic-{i}',4)for i in range(5)]
 rr=rng(seed,'probes');probes=[{'stimulus':unique(rr,a,b,n),'action':action} for n in COUNTS for action in range(3) for a,b in pairs for _ in range(8)];rng(seed,'probe-order').shuffle(probes)
 hold={}
 for h,n in zip(splits,(4,3,2),strict=True):
  rr=rng(seed,'holdout-'+h);rows=[unique(rr,a,b,n) for a,b in pairs for _ in range(12)];rr.shuffle(rows);hold[h]=rows
 return {'initial':initial,'extra_bank':extra,'diagnostics':diagnostics,'probes':probes,'holdout':hold}
def allocate(s,cal,batch,latest,exposures):
 assert sum(exposures)==batch*8 and all(0<=x<=(24 if batch<4 else 12)for x in latest)
 if cal=='balanced':labels=[i for i in range(4)for _ in range(2)]
 else:
  order=list(range(4));rng(s,'allocation-priority',batch).shuffle(order)
  focus=min(range(4),key=lambda x:(latest[x],exposures[x],order.index(x)));other=[x for x in order if x!=focus]
  labels=[focus]*6+[other[(2*batch+i)%3]for i in range(2)]
 rng(s,'allocation-order',batch).shuffle(labels);return labels
def reward_order(s):
 ids=list(range(288));rng(s,'reward-shuffle').shuffle(ids);return ids
def table(high=False,blind=False):return {'blind':blind,'high_tie':high,'sums':[[0]*3 for _ in range(3)],'counts':[[0]*3 for _ in range(3)]}
def update(t,n,a,z):
 assert n in COUNTS and a in range(3) and type(z) is int and z in (-1,1)
 i=0 if t['blind'] else COUNTS.index(n);t['sums'][i][a]+=z;t['counts'][i][a]+=1
def choose(t,n):
 i=0 if t['blind'] else COUNTS.index(n)
 vals=[Fraction(z,max(1,k))for z,k in zip(t['sums'][i],t['counts'][i],strict=True)];candidates=[i for i,v in enumerate(vals)if v==max(vals)];return max(candidates)if t['high_tie']else min(candidates)
def snapshot(t):return {**t,'choices':[choose(t,n)for n in COUNTS]}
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
 f=j(r/'frozen.json');assert not (r/'invalid.json').exists();freeze=sha((r/'frozen.json').read_bytes());plan=f['protocol'];assert f['protocol_sha256']=='a4cc92f9ea462d24a645835c2be4d8848a908ffd4df80c6449050dd5aa988a03' and dig(plan)==f['protocol_sha256'] and sha((r/'seed-check.json').read_bytes())==f['seed_receipt']['sha256']
 assert plan['seeds']==list(SEEDS) and plan['arms']==list(ARMS) and plan['calibrations']==list(CAL)
 a=j(r/'analysis.json');assert a['freeze_sha256']==freeze and a['source_commit']==f['verification']['commit'] and a['evidence_promoted'] is False
 index={x['raw']:x for x in a['raw_receipts']};assert len(index)==12;scores=[];hashes={};updates=0;rows=0;all_tables=[];phase_counts=Counter()
 for seed,hsh in zip(SEEDS,plan['schedule_hashes'],strict=True):
  bank=schedule(seed);assert hsh=={'seed':seed,'wiring':dig(graph(seed,'partial-1')),'baseline':dig([{'epoch':e,'stimulus':st}for e,st in training(seed)]),'banks':dig(bank),'shuffle':dig(reward_order(seed)),'context_schedule':[COUNTS[i%3]for i in range(160)]}
  name=f'{seed}.jsonl.gz';raw=(r/'arms'/name).read_bytes();assert sha(raw)==index[name]['sha256'] and len(raw)==index[name]['bytes'] and index[name]['episodes']==4128;hashes[name]=sha(raw)
  with gzip.open(r/'arms'/name,'rt',encoding='utf-8')as file:
   read=lambda:json.loads(next(file));h=read();state=init(seed);assert h['phase']=='header' and h['seed']==seed and h['initial_state']==state and h['initial_sha256']==dig(state)
   inp=h['input_order'];hid=h['hidden_order'];op=h['output_order'];ids=set(h['neuron_ids']);assert len(inp)==len(hid)==16 and len(op)==6 and len(ids)==38 and len(set(inp+hid+op))==38 and set(inp+hid+op)==ids
   assert h['edges']==[[inp[i],hid[k]]for k,row in enumerate(graph(seed,'partial-1'))for i in row]+[[u,v]for u in hid for v in op]
   def advance(x,state,st,g,train):
    nonlocal updates,rows
    result=check_row(x,state,st,g,h,train);updates+=result[-1];rows+=1;phase_counts[x['phase']]+=1;return result
   def diagnostic(state,stimuli,cal,round_):
    tally=[0]*4;weights=state['weights']
    for i,st in enumerate(stimuli):
     x=read();truthrow=pairs.index((st['a'],st['b']));assert (x['phase'],x['calibration'],x['round'],x['i'],x['truth_row'])==('diagnostic',cal,round_,i,truthrow)
     state,n,z,o,actual,u=advance(x,state,st,4./count(st),False);assert state['weights']==weights and u==0;tally[truthrow]+=int(z==1)
    return state,tally
   for epoch,st in training(seed):
    x=read();assert x['phase']=='baseline' and x['epoch']==epoch
    state,n,z,o,actual,u=advance(x,state,st,4./count(st),True)
   shared,initial=diagnostic(state,bank['initial'],'shared',0);assert read()=={'phase':'shared','state':shared,'state_sha256':dig(shared),'diagnostic':initial};local=[]
   for cal in CAL:
    state=shared;latest=initial;exposures=[0]*4;assert read()=={'phase':'calibration_start','calibration':cal,'state_sha256':dig(state)}
    for batch in range(20):
     labels=allocate(seed,cal,batch,latest,exposures);assert read()=={'phase':'allocation','calibration':cal,'batch':batch,'latest_diagnostic':latest,'prior_exposure':exposures,'labels':labels}
     for i,label in enumerate(labels):
      slot=batch*8+i;st=bank['extra_bank'][slot][label];x=read();assert (x['phase'],x['calibration'],x['batch'],x['slot'],x['label'])==('extra',cal,batch,slot,label);assert count(st)==COUNTS[slot%3]
      state,n,z,o,actual,u=advance(x,state,st,4./count(st),True);exposures[label]+=1
     if (batch+1)%4==0:
      nr=(batch+1)//4;state,latest=diagnostic(state,bank['diagnostics'][nr-1],cal,nr);assert read()=={'phase':'diagnostic_result','calibration':cal,'round':nr,'correct_by_row':latest}
    frozen=state;assert read()=={'phase':'calibrated','calibration':cal,'frozen_state':frozen,'frozen_sha256':dig(frozen),'exposures':exposures}
    tables={'learned-low':table(),'learned-high':table(True),'blind':table(True,True),'shuffled':table(True)};obs=[]
    for i,probe in enumerate(bank['probes']):
     x=read();assert (x['phase'],x['calibration'],x['i'])==('probe',cal,i);state,n,z,o,actual,u=advance(x,state,probe['stimulus'],GAINS[probe['action']],False);assert state['weights']==frozen['weights'] and u==0;obs.append((n,probe['action'],z))
     for k in ('learned-low','learned-high','blind'):update(tables[k],n,probe['action'],z)
     assert x['tables_after']=={k:snapshot(tables[k])for k in ('learned-low','learned-high','blind')}
    order=reward_order(seed)
    for i,k in enumerate(order):n,act,_=obs[i];update(tables['shuffled'],n,act,obs[k][2])
    frozen_tables={k:snapshot(v)for k,v in tables.items()};assert read()=={'phase':'policies','calibration':cal,'tables':frozen_tables,'shuffle_order':order,'frozen_weights_sha256':dig(frozen['weights'])};holdout_state=state;cal_scores=[]
    for arm in ARMS:
     state=holdout_state
     for split in splits:
      correct=covered=silent=0
      for i,st in enumerate(bank['holdout'][split]):
       x=read();assert (x['phase'],x['calibration'],x['arm'],x['split'],x['i'])==('holdout',cal,arm,split,i);n=count(st);action=choose(tables[arm],n)if arm in tables else 0 if arm=='off' else 2 if arm=='fixed-high' else GAINS.index(4./n)
       state,n,z,o,actual,u=advance(x,state,st,GAINS[action],False);assert state['weights']==frozen['weights'] and u==0;correct+=int(z==1);covered+=int(actual is not None);silent+=int(o==[0,0])
      cal_scores.append({'seed':seed,'calibration':cal,'arm':arm,'split':split,'correct':correct,'covered':covered,'silent':silent,'trials':48})
    assert read()=={'phase':'calibration_footer','calibration':cal,'scores':cal_scores,'tables':frozen_tables,'frozen_weights_sha256':dig(frozen['weights'])};local+=cal_scores;all_tables.append({'seed':seed,'calibration':cal,'tables':frozen_tables})
   assert read()=={'phase':'footer','scores':local,'episodes':4128} and next(file,None)is None;scores+=local
 assert scores==a['scores'] and len(scores)==504 and rows==49536 and phase_counts=={'baseline':7680,'diagnostic':6912,'extra':3840,'probe':6912,'holdout':24192}
 idx={(x['seed'],x['calibration'],x['arm'],x['split']):x['correct']for x in scores};worst=lambda s,c,a:min(idx[s,c,a,h]for h in splits)
 threshold=all(idx[s,'adaptive',arm,h]>=(36 if h=='C' else 44)for s in SEEDS for arm in ('learned-high','oracle')for h in splits)
 def contrast(diffs):
  pv={k:sum(sum(u*v for u,v in zip(sign,d,strict=True))>=sum(d)for sign in itertools.product((-1,1),repeat=len(d)))/2**len(d)for k,d in diffs.items()};holm={};last=0.
  for i,(k,v)in enumerate(sorted(pv.items(),key=lambda x:x[1])):last=max(last,min(1.,v*(len(pv)-i)));holm[k]=last
  return {'differences':diffs,'mean_gain':{k:sum(d)/len(d)for k,d in diffs.items()},'holm_p':holm}
 func=contrast({k:[worst(s,'adaptive','learned-high')-worst(s,'adaptive',k)for s in SEEDS]for k in ('blind','shuffled','off')});rec=contrast({'adaptive-v-balanced':[worst(s,'adaptive','oracle')-worst(s,'balanced','oracle')for s in SEEDS]});tie=contrast({c:[worst(s,c,'learned-high')-worst(s,c,'learned-low')for s in SEEDS]for c in CAL})
 def meets(x,gain):return all(v>=gain for v in x['mean_gain'].values())and all(v<=.05 for v in x['holm_p'].values())
 primary=threshold and meets(func,4);assert a['thresholds_met']==threshold and a['functional_contrasts']==func and a['recruitment_contrast']==rec and a['tie_contrasts']==tie and a['all_primary_requirements_met']==primary and a['recruitment_requirements_met']==meets(rec,2) and a['tie_requirements_met']==meets(tie,1)
 result={'classification':'READ_ONLY_INDEPENDENT_DATA_RECOUNT_NOT_EVID','source_commit':a['source_commit'],'freeze_sha256':freeze,'analysis_sha256':sha((r/'analysis.json').read_bytes()),'complete_seeds':12,'phase_counts':dict(phase_counts),'native_ticks':rows*15,'native_gate_transactions':rows,'native_eligibility_trace_pairs':(7680+3840)*96,'native_weight_updates':updates,'thresholds_met':threshold,'functional_contrasts':func,'recruitment_contrast':rec,'tie_contrasts':tie,'all_primary_requirements_met':primary,'recruitment_requirements_met':meets(rec,2),'tie_requirements_met':meets(tie,1),'scores':scores,'tables':all_tables,'raw_sha256':hashes,'evidence_promoted':False};out.open('x',encoding='utf-8').write(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items()if k not in ('scores','tables','raw_sha256')})
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
