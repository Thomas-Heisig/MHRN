"""Independent, standard-library-only full raw V9 recount; no MHRN imports."""
from pathlib import Path
import hashlib,json,gzip,math,random,statistics,itertools,sys
r=Path(sys.argv[1]);out=Path(sys.argv[2])
sha=lambda b:hashlib.sha256(b).hexdigest()
j=lambda p:json.loads(p.read_bytes())
dig=lambda x:sha(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
f=j(r/'frozen.json');assert not (r/'invalid.json').exists()
freeze=sha((r/'frozen.json').read_bytes());plan=f['protocol'];assert f['protocol_sha256']=='75ce65216060e39bc009c0a9fec4714f3ff2fd5de73acc19f7e5debd89b810fc' and dig(plan)==f['protocol_sha256'] and sha((r/'seed-check.json').read_bytes())==f['seed_receipt']['sha256']
SCHEMA='MHRN_D01_V9_OBSERVED_SPIKE_BUFFER'
seeds=list(range(43101,43113));matrix=[('partial-1',x) for x in ('matched','native','fixed-high','shuffled-dose','learning-off','random-label','reward-yoked')]+[('original','native')]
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
a=j(r/'analysis.json');assert a['freeze_sha256']==freeze and a['source_commit']==f['verification']['commit'] and a['evidence_promoted'] is False
raw_index={x['raw']:x for x in a['raw_receipts']};assert len(raw_index)==len(a['raw_receipts'])==96
scores=[];hashes={};native_trace_pairs=0;native_weight_updates=0;gain_changes=0;matched_rewards={};matched_changes={}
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
 if last_decay is not None and 11>last_decay:value*=math.exp(-(11-last_decay)/200.)
 return value

def commitment(row,hidden,outputs,ids):
 c=row['commitment'];ticks=[set(x) for x in c['spikes']];assert len(ticks)==12 and all(len(x)==len(y) and x<=ids for x,y in zip(ticks,c['spikes'],strict=True));counts=[sum(len(x&g) for x in ticks) for g in hidden];outs=[sum(len(x&g) for x in ticks) for g in outputs];action=None if outs[0]==outs[1] else int(outs[1]>outs[0]);assert counts==c['hidden_counts'] and outs==c['output_counts'] and action==c['action'] and len(c['state_trace_sha256'])==64
 arrays=row['native_arrays'];assert set(arrays['neuron_ids'])==ids and len(arrays['neuron_ids'])==38 and dig(arrays)==c['state_trace_sha256'];assert all(len(arrays[k])==12 and all(len(t)==38 and all(math.isfinite(x) for x in t) for t in arrays[k]) for k in ('voltage','adaptation','external_current'));return ticks,counts,outs,action
def acquisition(row,inp,ids,st):
 c=row['acquisition'];assert c['ticks']==3 and len(c['spikes'])==3 and len(c['neuron_ids'])==38
 groups=[[[str(n) for n in rail] for rail in variant] for variant in c['inputs']]
 assert [n for variant in groups for rail in variant for n in rail]==inp and set(str(n) for n in c['neuron_ids'])==ids
 spike_rows=[set(map(str,x)) for x in c['spikes']]
 assert all(len(x)==len(y) and x<=ids for x,y in zip(spike_rows,c['spikes'],strict=True))
 for name in ('voltage','adaptation','external_current'):
  assert len(c[name])==3 and all(len(x)==38 and all(math.isfinite(z) for z in x)for x in c[name])
 # Validate actual injected-current arrays against external input schedule only.
 for tick,cur in enumerate(c['external_current']):
  expected={groups[var][st[key]][i] for var,key,offs in ((0,'a','offsets_a'),(1,'b','offsets_b')) for i,t in enumerate(st[offs]) if t==tick}
  assert cur==[400. if str(n) in expected else 0. for n in c['neuron_ids']]
 rails=[];offsets=[]
 for group in groups:
  found={}
  for t,spikes in enumerate(spike_rows):
   for n in spikes.intersection(set(group[0]+group[1])):
    assert n not in found;found[n]=t
  chosen=[i for i,rail in enumerate(group) if set(rail)&set(found)]
  assert len(chosen)==1
  rails.append(chosen[0]);offsets.append([found.get(n) for n in group[chosen[0]]])
 observed=stim(rails[0],rails[1],offsets[0],offsets[1]);assert observed==c['observed']
 sensor=set(inp);actual=[set(x)&sensor for x in row['commitment']['spikes']];assert actual[:3]==[x&sensor for x in spike_rows] and not any(actual[3:])
 return observed
for v,arm in matrix:
 for seed in seeds:
  name=f'{v}-{seed}-{arm}.jsonl.gz';path=r/'arms'/name;raw=path.read_bytes();assert sha(raw)==raw_index[name]['sha256'] and len(raw)==raw_index[name]['bytes'];hashes[name]=sha(raw);del raw
  lbl=labels(seed);yoke=[matched_rewards[seed][i] for i in reward_order(seed)] if arm=='reward-yoked' else []
  with gzip.open(path,'rt',encoding='utf-8') as file:
   h=json.loads(next(file));assert h['phase']=='header' and (h['variant'],h['seed'],h['arm'])==(v,seed,arm) and h['reward_rate']==3.65 and h['epsilon']==1e-12 and h['weight_max']==200. and h['gain_contract']=='observed_native_acquisition_then_transient_128_fixed_afferents'
   state=h['initial_state'];assert state['seed']==seed and state['episode']==0 and len(state['weights'])==224
   edges=[tuple(e) for e in h['edges']];oe=edges[128:];he=edges[:128];hidden=[set(g) for g in h['hidden_groups']];outputs=[set(g) for g in h['output_groups']];ids=set(h['neuron_ids']);hid=h['hidden_order'];inp=h['input_order']
   assert len(edges)==len(set(edges))==224 and len(ids)==38 and len(hidden)==4 and len(outputs)==2 and len(set(hid))==len(set(inp))==16 and set(hid)==set.union(*hidden) and set(inp)|set(hid)|set.union(*outputs)==ids and not set(inp)&set(hid)
   w=graph(seed,v);assert dig(w)==h['wiring_sha256'];assert he==[(inp[i],hid[k]) for k,row in enumerate(w) for i in row]
   assert all(x in set(hid) and y in set.union(*outputs) for x,y in oe)
   rewards=[];changes=0;used=set();td=shuffled(seed,"train") if arm=="shuffled-dose" else [1.]*640;hd=shuffled(seed,"holdout") if arm=="shuffled-dose" else [1.]*144
   for i,(epoch,st) in enumerate(training(seed)):
    x=json.loads(next(file));assert x['phase']=='train' and x['episode']==i and x['epoch']==epoch and x['stimulus']==st and x['before']==dig(state)
    ticks,_,outs,action=commitment(x,hidden,outputs,ids);pair=(st['a'],st['b']);target=pair[0]^pair[1];label=lbl[pair][epoch] if arm=='random-label' else target;reward=0. if arm=='learning-off' else yoke[i] if arm=='reward-yoked' else 1. if action==label else -1.
    assert x['target_after_commit']==target and x['label_after_commit']==label and x['reward']==reward;rewards.append(reward)
    traces=[0.]*96 if arm=='learning-off' else [trace(ticks,a,b) for a,b in oe];assert all(math.isclose(a,b,rel_tol=0,abs_tol=1e-12) for a,b in zip(traces,x['eligibility'],strict=True));native_trace_pairs+=96
    recorded=acquisition(x,inp,ids,st);g=gain(arm,recorded,td[i]);eff=effective(state,g);assert x['gain']==g and x['effective_state_sha256']==dig(eff);used.add(g);changes+=int(g!=1.)
    before=state['weights'];new=before[:128]+[min(200.,max(0.,w+3.65*reward*e)) if abs(e)>1e-12 else w for w,e in zip(before[128:],x['eligibility'],strict=True)]
    delta=[[k,u,z] for k,(u,z) in enumerate(zip(before,new,strict=True)) if u!=z];assert delta==x['reward_weight_deltas'] and len(delta)==x['native_reward_updates'];native_weight_updates+=len(delta)
    state={**state,'episode':i+1,'weights':new};eff_after={**eff,'episode':i+1,'weights':eff['weights'][:128]+new[128:]};assert dig(eff_after)==x['after_reward_effective'] and dig(state)==x['after']
   if arm=='matched':
    assert used=={1.,4./3.,2.} and changes==320
    matched_rewards[seed]=rewards;matched_changes[seed]=changes
   local=[]
   for split in splits:
    correct=covered=silent=0
    for i,st in enumerate(heldout(seed,split)):
     x=json.loads(next(file));assert x['phase']=='holdout' and x['split']==split and x['i']==i and x['stimulus']==st and x['state_sha256']==dig(state);_,_,outs,action=commitment(x,hidden,outputs,ids);recorded=acquisition(x,inp,ids,st);g=gain(arm,recorded,hd[splits.index(split)*48+i]);assert x['gain']==g and x['effective_state_sha256']==dig(effective(state,g));target=st['a']^st['b'];assert target==x['target_after_commit'];correct+=int(action==target);covered+=int(action is not None);silent+=int(outs==[0,0])
    local.append({'variant':v,'seed':seed,'arm':arm,'split':split,'correct':correct,'covered':covered,'silent':silent,'trials':48})
   end=json.loads(next(file));assert end['phase']=='footer' and end['final_state']==state and end['final_sha256']==dig(state) and end['scores']==local and end['transient_gain_changes']==changes==raw_index[name]['transient_gain_changes'] and next(file,None) is None
   gain_changes+=changes;scores.extend(local)
assert scores==a['scores'] and len(scores)==288 and native_trace_pairs==5898240
idx={(x['variant'],x['seed'],x['arm'],x['split']):x['correct'] for x in scores};get=lambda v,s,arm,h:idx[v,s,arm,h]
threshold=all(get('partial-1',s,'matched',h)>=(36 if h=='C' else 44) and get('partial-1',s,'learning-off',h)<=23 and get('partial-1',s,'random-label',h)<=28 and get('partial-1',s,'reward-yoked',h)<=28 for s in seeds for h in splits) and all(get('original',s,'native',h)>=44 for s in seeds for h in ['A','B'])
diff={arm:[min(get('partial-1',s,'matched',h) for h in splits)-min(get('partial-1',s,arm,h) for h in splits) for s in seeds] for arm in ['native','fixed-high','shuffled-dose']};pv={k:sum(sum(u*v for u,v in zip(sign,d,strict=True))>=sum(d) for sign in itertools.product((-1,1),repeat=len(d)))/2**len(d) for k,d in diff.items()};holm={};last=0.
for i,(k,v) in enumerate(sorted(pv.items(),key=lambda x:x[1])):last=max(last,min(1.,v*(len(pv)-i)));holm[k]=last
gain={k:statistics.mean(d) for k,d in diff.items()};active=all(v==320 for v in matched_changes.values());primary=threshold and active and all(x>=4 for x in gain.values()) and all(x<=.05 for x in holm.values())
assert threshold==a['thresholds_met'] and diff==a['paired_differences'] and holm==a['holm_p'] and gain==a['mean_gain'] and primary==a['all_primary_requirements_met'] and active==a['manipulation_active_all_matched_seeds'] and {str(k):v for k,v in matched_changes.items()}==a['matched_gain_changes']
result={'classification':'READ_ONLY_INDEPENDENT_DATA_RECOUNT_NOT_EVID','source_commit':a['source_commit'],'freeze_sha256':freeze,'analysis_sha256':sha((r/'analysis.json').read_bytes()),'complete_arms':96,'training_episodes':61440,'holdout_episodes':13824,'native_ticks':1128960,'native_acquisition_ticks':225792,'native_replay_ticks':903168,'observed_replayed_episode_pairs':75264,'native_eligibility_trace_pairs':native_trace_pairs,'native_weight_updates':native_weight_updates,'transient_gain_changes':gain_changes,'matched_gain_changes':matched_changes,'thresholds_met':threshold,'holm_p':holm,'mean_gain':gain,'all_primary_requirements_met':primary,'scores':scores,'raw_sha256':hashes,'evidence_promoted':False}
out.open('x',encoding='utf-8').write(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k not in ('scores','raw_sha256')})