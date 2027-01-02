"""Independent stdlib-only recount. Never imports or invokes MHRN runtime."""
from pathlib import Path
import hashlib,json,gzip,math,random,statistics,itertools,sys
r=Path(sys.argv[1]);out=Path(sys.argv[2]);sha=lambda b:hashlib.sha256(b).hexdigest();j=lambda p:json.loads(p.read_bytes());dig=lambda x:sha(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode());f=j(r/'frozen.json');assert not (r/'invalid.json').exists();freeze_sha=sha((r/'frozen.json').read_bytes());assert f['protocol_sha256']=='525cfff6efe85bd285843e0fc536dfd29498c47ddda779515574a55cf1ec380f' and dig(f['protocol'])==f['protocol_sha256'] and sha((r/'seed-check.json').read_bytes())==f['seed_receipt']['sha256']
seeds=list(range(42201,42213));vs=['original','partial-1'];arms=['native','activity','shuffled','learning-off','zero','random-label','yoked'];splits=['A','B'];pairs=[(0,0),(0,1),(1,0),(1,1)];assert f['protocol']['seeds']==seeds and f['protocol']['conditions']==arms and f['protocol']['variants']==vs
SCHEMA='MHRN_D01_V5_NATIVE_ACTIVITY_CREDIT_V1';BASE='MHRN_D01_NATIVE_COINCIDENCE_V1'
def rng(seed,stream,index=0,schema=SCHEMA):return random.Random(int.from_bytes(hashlib.sha256(f'{schema}:{seed}:{stream}:{index}'.encode()).digest(),'big'))
def stim(a,b,aa,bb):return {'a':a,'b':b,'offsets_a':list(aa),'offsets_b':list(bb)}
def training(seed):
 for epoch in range(160):
  pp=pairs[:];rng(seed,'training-order',epoch,BASE).shuffle(pp)
  for a,b in pp:yield epoch,stim(a,b,[0]*4,[0]*4)
def heldout(seed,split):
 if split=='A':
  rr=rng(seed+100000,'holdout',schema=BASE)
  def offsets():
   drop=rr.randrange(4) if rr.random()<0.5 else -1;return [None if i==drop else rr.randrange(3) for i in range(4)]
 else:
  rr=random.Random(int.from_bytes(hashlib.sha256(f'MHRN_D01_NATIVE_TOPOLOGY_TRANSFER_V3:{seed}:strong-holdout'.encode()).digest(),'big'))
  def offsets():
   drop=rr.randrange(4);return [None if i==drop else rr.randrange(3) for i in range(4)]
 result=[stim(a,b,offsets(),offsets()) for a,b in pairs for _ in range(12)];rr.shuffle(result);return result
# Guard uses actual hidden spike IDs, verifies complete scheduled matrix and redoes pooled thresholds.
with gzip.open(r/'guard.jsonl.gz','rt',encoding='utf-8') as file: guard=[json.loads(line) for line in file]
ix={(x['variant'],x['seed'],x['split'],x['i']):x for x in guard};assert len(ix)==len(guard)==2304
for v in vs:
 for seed in seeds:
  for h in splits:
   for i,st in enumerate(heldout(seed,h)):
    x=ix[v,seed,h,i];assert x['stimulus']==st and x['pair']==[st['a'],st['b']] and len(x['spikes'])==12
    groups=[set(g) for g in x['hidden_groups']];assert len(groups)==4 and len(set.union(*groups))==16;allids=set.union(*groups);ticks=[set(t) for t in x['spikes']];assert all(len(t)==len(raw) and t<=allids for t,raw in zip(ticks,x['spikes'],strict=True));counts=[sum(len(t&g) for t in ticks) for g in groups];assert counts==x['hidden_counts'] and sum(counts)==x['hidden_spike_count']
strata=[]
for h in splits:
 for pair in pairs:
  vals=[[x['hidden_spike_count'] for x in guard if x['variant']==v and x['split']==h and tuple(x['pair'])==pair] for v in vs];assert all(len(x)==144 for x in vals);a,b=vals;strata.append({'split':h,'pair':list(pair),'mean_diff':abs(statistics.mean(a)-statistics.mean(b)),'silence_diff':abs(a.count(0)/len(a)-b.count(0)/len(b))})
med={v:statistics.median(x['hidden_spike_count'] for x in guard if x['variant']==v) for v in vs};md=abs(med['original']-med['partial-1']);g={'rows':2304,'strata':strata,'median':med,'median_diff':md,'passed':md<=1 and all(x['mean_diff']<=1 and x['silence_diff']<=.05 for x in strata),'no_learning_performed':True};assert g==j(r/'guard-analysis.json')
if not g['passed']:
 assert j(r/'guard-failed.json')['training_started'] is False and not (r/'analysis.json').exists() and not list((r/'arms').glob('*'))
 result={'classification':'READ_ONLY_GUARD_RECOUNT_NO_LEARNING_NO_EVID','guard':g,'freeze_sha256':freeze_sha,'evidence_promoted':False};out.open('x',encoding='utf-8').write(json.dumps(result,indent=2)+'\n');print(result);sys.exit(0)
a=j(r/'analysis.json');assert a['guard']==g and a['freeze_sha256']==freeze_sha and a['source_commit']==f['verification']['commit'] and a['evidence_promoted'] is False
raw_index={x['raw']:x for x in a['raw_receipts']};assert len(raw_index)==len(a['raw_receipts'])==168
scores=[];hashes={};native_trace_pairs=0;native_weight_updates=0;dose_rows=[]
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
for seed in seeds:
 for v in vs:
  activity_rewards=None;labels={}
  for i,pair in enumerate(pairs):
   labels[pair]=[0]*80+[1]*80;rng(seed,'random-label',i).shuffle(labels[pair])
  for arm in arms:
   name=f'{v}-{seed}-{arm}.jsonl.gz';path=r/'arms'/name;raw=path.read_bytes();assert sha(raw)==raw_index[name]['sha256'] and len(raw)==raw_index[name]['bytes'];hashes[name]=sha(raw);del raw
   with gzip.open(path,'rt',encoding='utf-8') as file:
    h=json.loads(next(file));assert h['phase']=='header' and (h['variant'],h['seed'],h['arm'])==(v,seed,arm) and h['reward_rate']==3.65 and h['epsilon']==1e-12 and h['weight_max']==200.
    state=h['initial_state'];assert state['seed']==seed and state['episode']==0 and len(state['weights'])==224;edges=[tuple(e) for e in h['edges']];assert len(edges)==224;oe=edges[128:];hidden=[set(g) for g in h['hidden_groups']];outputs=[set(g) for g in h['output_groups']];ids=set(h['neuron_ids']);assert len(ids)==38 and len(hidden)==4 and len(outputs)==2 and len(set.union(*hidden))==16 and len(set.union(*outputs))==6;group={n:i for i,g in enumerate(hidden) for n in g};assert all(a in group and b in set.union(*outputs) for a,b in oe)
    observed_rewards=[];req_dose=act_dose=0.
    if arm=='yoked':
     assert activity_rewards is not None;order=list(range(640));rng(seed,'yoked-activity-reward').shuffle(order);yoke=[activity_rewards[i] for i in order]
    for i,(epoch,st) in enumerate(training(seed)):
     x=json.loads(next(file));assert x['phase']=='train' and x['episode']==i and x['epoch']==epoch and x['stimulus']==st and x['before']==dig(state)
     ticks,counts,outs,action=commitment(x,hidden,outputs,ids);pair=(st['a'],st['b']);target=pair[0]^pair[1];label=labels[pair][epoch] if arm=='random-label' else target;reward=0. if arm in ('learning-off','zero') else yoke[i] if arm=='yoked' else -1. if action is None or action!=label else 1.;assert x['target_after_commit']==target and x['label_after_commit']==label and x['reward']==reward;observed_rewards.append(reward)
     traces=[0.]*96 if arm=='learning-off' else [trace(ticks,a,b) for a,b in oe];assert all(math.isclose(a,b,rel_tol=0,abs_tol=1e-12) for a,b in zip(traces,x['eligibility'],strict=True));native_trace_pairs+=96
     # Use independently recounted factor rules with the preserved exact native traces for exact weight arithmetic.
     traces=x['eligibility'];factors=[0.]*96 if arm=='learning-off' else [1.]*96
     if arm not in ('native','learning-off'):
      masses=[math.fsum(abs(e) for edge,e in zip(oe,traces,strict=True) if group[edge[0]]==k and abs(e)>1e-12) for k in range(4)];active=[k for k,c in enumerate(counts) if c>0];largest=max(counts);aa=[c/largest if largest else 0. for c in counts];values=[aa[k] for k in active];rr=random.Random(int.from_bytes(hashlib.sha256(f'MHRN-CREDIT-V5:{seed}:{i}'.encode()).digest(),'big'));rr.shuffle(values);bb=[0.]*4
      for k,val in zip(active,values,strict=True):bb[k]=val
      ma=math.fsum(x*y for x,y in zip(aa,masses,strict=True));mb=math.fsum(x*y for x,y in zip(bb,masses,strict=True));budget=min(ma,mb);aa=[x*budget/ma if ma else 0. for x in aa];bb=[x*budget/mb if mb else 0. for x in bb];chosen=bb if arm=='shuffled' else aa;factors=[chosen[group[a]] for a,b in oe];rec=x['allocation'];assert rec['counts']==counts and rec['group_masses']==masses and rec['native_eligibility']==traces and rec['allocation']=={'activity_factors':aa,'shuffled_factors':bb,'activity_mass':ma,'shuffled_mass':mb,'common_budget':budget} and rec['applied_factor']==chosen;pred=math.fsum(abs(e)*factor for e,factor in zip(traces,factors,strict=True) if abs(e)>1e-12)*abs(reward)*3.65;assert pred==rec['predicted_unclamped_mass'];req_dose+=pred
     else:assert x['allocation'] is None
     assert factors==x['factors'];before=state['weights'];new=before[:128]+[min(200.,max(0.,w+3.65*reward*e*factor)) if abs(e)>1e-12 else w for w,e,factor in zip(before[128:],traces,factors,strict=True)];delta=[[k,a,b] for k,(a,b) in enumerate(zip(before,new,strict=True)) if a!=b];assert delta==x['weight_deltas'] and len(delta)==x['native_reward_updates'];native_weight_updates+=len(delta)
     if x['allocation'] is not None:
      rec=x['allocation'];d=math.fsum(abs(a-b) for a,b in zip(before,new,strict=True));assert d==rec['actual_weight_l1_change'] and rec['updates']==len(delta) and d<=rec['predicted_unclamped_mass']+1e-9;act_dose+=d
     state={**state,'episode':i+1,'weights':new};assert dig(state)==x['after']
    if arm=='activity':activity_rewards=observed_rewards
    local=[]
    for split in splits:
     correct=covered=silent=row11=0
     for i,st in enumerate(heldout(seed,split)):
      x=json.loads(next(file));assert x['phase']=='holdout' and x['split']==split and x['i']==i and x['stimulus']==st and x['state_sha256']==dig(state);_,_,outs,action=commitment(x,hidden,outputs,ids);target=st['a']^st['b'];assert target==x['target_after_commit'];correct+=int(action==target);covered+=int(action is not None);silent+=int(outs==[0,0]);row11+=int(st['a']==st['b']==1 and action==target)
     local.append({'variant':v,'seed':seed,'arm':arm,'split':split,'correct':correct,'covered':covered,'silent':silent,'row11_correct':row11,'trials':48})
    end=json.loads(next(file));assert end['phase']=='footer' and end['final_state']==state and end['final_sha256']==dig(state) and end['scores']==local and end['unclamped_allocated_dose']==req_dose and end['realized_allocated_dose']==act_dose and next(file,None) is None
    assert req_dose==raw_index[name]['unclamped_allocated_dose'] and act_dose==raw_index[name]['realized_allocated_dose'];dose_rows.append({'seed':seed,'variant':v,'arm':arm,'requested':req_dose,'realized':act_dose});scores.extend(local)
assert len(scores)==336 and scores==a['scores'];idx={(x['variant'],x['seed'],x['arm'],x['split']):x['correct'] for x in scores};get=lambda v,s,arm,h:idx[v,s,arm,h];threshold=all(get('partial-1',s,'activity',h)>=44 and get('original',s,'native',h)>=44 and get('partial-1',s,'learning-off',h)<=23 and get('partial-1',s,'zero',h)<=23 and get('partial-1',s,'random-label',h)<=28 and get('partial-1',s,'yoked',h)<=28 for s in seeds for h in splits);diff={f'{arm}:{h}':[get('partial-1',s,'activity',h)-get('partial-1',s,arm,h) for s in seeds] for arm in ('native','shuffled') for h in splits};pv={k:sum(sum(a*b for a,b in zip(sign,d,strict=True))>=sum(d) for sign in itertools.product((-1,1),repeat=len(d)))/2**len(d) for k,d in diff.items()};holm={};last=0.
for i,(k,v) in enumerate(sorted(pv.items(),key=lambda x:x[1])):last=max(last,min(1.,v*(len(pv)-i)));holm[k]=last
primary=threshold and all(v<=.05 for v in holm.values());assert threshold==a['thresholds_met'] and diff==a['paired_differences'] and holm==a['holm_p'] and primary==a['all_primary_requirements_met'];result={'classification':'READ_ONLY_INDEPENDENT_DATA_RECOUNT_NOT_EVID','source_commit':a['source_commit'],'freeze_sha256':freeze_sha,'analysis_sha256':sha((r/'analysis.json').read_bytes()),'guard':g,'complete_arms':168,'training_episodes':107520,'holdout_episodes':16128,'native_eligibility_trace_pairs':native_trace_pairs,'native_weight_updates':native_weight_updates,'thresholds_met':threshold,'holm_p':holm,'all_primary_requirements_met':primary,'scores':scores,'dose_rows':dose_rows,'raw_sha256':hashes,'evidence_promoted':False};out.open('x',encoding='utf-8').write(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k not in ('scores','dose_rows','raw_sha256','guard')})