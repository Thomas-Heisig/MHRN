"""Independent exact raw native-output recount of the fixed gain16 campaign."""
import collections,gzip,hashlib,json,pathlib
from dataclasses import asdict
from src.research import gen16_confirmation as g, d03_gain_diagnostic as d
from src.research.generalization_episode_v2 import HOLDOUT_SCALES, _observe_episode_core
from src.research.gen001_v2_plan import frozen_config
Q=pathlib.Path(r'C:\Users\T_hei\MHRN-Alpha7-Git-QA-20270101\overnight-qa-20270101'); R=Q/'EXP-LOCAL-GEN16-CONFIRM-20270102'; load=lambda p:json.loads(p.read_bytes()); sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest(); wire=lambda x:json.loads(json.dumps(x))
a=load(R/'analysis.json');frozen=load(R/'frozen.json');start=load(R/'started.json');end=load(sorted((R/'progress').glob('*.json'))[-1]);assert end['status']=='COMPLETE' and end['complete_episodes']==g.TOTAL and not (R/'invalid.json').exists();assert sha(R/'frozen.json')==a['frozen_sha256']==start['frozen_sha256'];assert frozen['protocol']==g.protocol() and frozen['protocol_sha256']==g.digest(g.protocol());assert g.source_identity()==start['source']==frozen['verification']['source'];assert a['source_commit']==start['source']['commit'];assert len(a['raw_files'])==24
recount=[];controls=collections.Counter();episodes=0;replays=0;files=[];test_scale_counts=collections.Counter()
for seed in g.SEEDS:
 raw=R/f'seed-{seed}.jsonl.gz';receipt={'path':raw.name,'sha256':sha(raw),'bytes':raw.stat().st_size};assert receipt in a['raw_files'];files.append(receipt)
 with gzip.open(raw,'rt',encoding='utf-8') as file:
  rows=iter(map(json.loads,file));p=g.schedule(seed);rp=g.label_control(p);c,cw=g.control_schedule(seed);true={e.episode_id:e.expected_output for e in p.episodes};base=(.05,)*40;wlearn=None;off={}
  def read(cfg,plan,ep,weights,role,condition,arm,scale,true_target,replay=False):
   global episodes,replays
   row=next(rows);o=row['observation'];assert (row['role'],row['condition'],row['native_arm'],row['true_target'],row['scale'])==(role,condition,arm,true_target,scale);assert o['episode_id']==ep.episode_id and o['partition']==ep.partition and o['expected_output']==ep.expected_output and o['scale']==scale;assert o['weights_before']==list(weights) and o['cue_sha256']==ep.stimulus_sha256(scale);assert [t['tick'] for t in o['trace']]==list(range(plan.ticks));ids={v:i for i,v in enumerate(o['output_node_ids'])};counts=collections.Counter();real=ep.realized(scale);input_ids=set(o['input_node_ids']);native_input_spikes=0
   for t in o['trace']:
    assert t['delivered_inputs']==[[x.channel,x.current] for x in real if x.tick==t['tick']]; teacher=[ep.expected_output,plan.teacher_current] if role=='train' and t['tick']==plan.teacher_tick else None;assert t['delivered_teacher']==teacher
    actual=[ids[z] for z in t['observed_spikes'] if z in ids];assert actual==t['observed_outputs'];counts.update(actual);native_input_spikes+=sum(z in input_ids for z in t['observed_spikes'])
   result='no_output' if not counts else 'multiple_outputs' if len(counts)>1 else 'correct' if ep.expected_output in counts else 'wrong_output';assert o['outcome']==('training_teacher' if role=='train' else result)
   if role=='train':assert ep.expected_output in o['trace'][plan.teacher_tick]['observed_outputs']
   else:assert not o['reward_submitted'] and o['reward_weight_updates']==0 and o['weights_after']==list(weights)
   if replay:
    witness=_observe_episode_core(cfg,plan,ep,weights,arm=arm,scale=scale);assert wire(asdict(witness))==o,'same-engine witness mismatch';replays+=1
   episodes+=1;return o,result,native_input_spikes
  cfg=frozen_config();cfg['network']['weight_max']=512.
  for ep in c.partition('validation')+c.partition('holdout'):
   o,oc,ic=read(cfg,c,ep,cw,'control',None,None,1.,ep.expected_output,True);assert oc==('correct' if ep.partition=='validation' else 'no_output');controls[ep.partition]+=1
  for cond in g.CONDITIONS:
   if cond=='permuted_weights':
    assert wlearn is not None;w=g.permute_weights(seed,wlearn)
   else:
    w=base;tp=rp if cond=='random_label' else p;arm='learning_on' if cond=='random_label' else cond
    for i,ep in enumerate(tp.partition('train')):
     o,oc,ic=read(frozen_config(),tp,ep,w,'train',cond,arm,1.,true[ep.episode_id],i in (0,23));w=tuple(o['weights_after'])
    if cond=='learning_on':assert w!=base;wlearn=w
    elif cond in ('learning_off','sham_replay'):assert w==base
   cfg,scaled=d.scaled_inference(w,g.GAIN)
   for sc in HOLDOUT_SCALES:
    counts=collections.Counter()
    for i,ep in enumerate(p.partition('holdout')):
     o,oc,ic=read(cfg,p,ep,scaled,'probe',cond,None,sc,ep.expected_output,i in (0,7));counts[oc]+=1;test_scale_counts[(cond,str(sc))]+=ic
     if cond in ('learning_off','sham_replay'):
      key=(ep.episode_id,sc)
      if key in off:assert off[key]==o['trace']
      else:off[key]=o['trace']
    recount.append({'seed':seed,'condition':cond,'scale':sc,**{k:counts[k] for k in g.OUTCOMES}})
  assert next(rows,None) is None
assert episodes==g.TOTAL; result=g.analyze(recount,True); assert all(a[k]==v for k,v in result.items());
# Independent integer-array convolution check of the four paired seed tests.
for c in g.CONTROLS:
 diffs=[x-y for x,y in zip(result['correct_by_seed']['learning_on'],result['correct_by_seed'][c],strict=True)];span=sum(abs(x) for x in diffs);arr=[0]*(2*span+1);arr[span]=1
 for delta in diffs:
  nxt=[0]*len(arr)
  for i,n in enumerate(arr):
   if n: nxt[i+delta]+=n;nxt[i-delta]+=n
  arr=nxt
 expected=sum(arr[span+sum(diffs):])/2**len(diffs);assert expected==result['raw_p'][c]
out={'classification':'AI_TECHNICAL_RECOUNT_NOT_HUMAN_REVIEW_NOT_EVID','source_commit':a['source_commit'],'frozen_sha256':a['frozen_sha256'],'analysis_sha256':sha(R/'analysis.json'),'episodes_recounted':episodes,'same_engine_replay_witnesses':replays,'controls':dict(controls),'hashes':files,'result':result,'native_input_spikes_by_condition_scale':[{'condition':c,'scale':sc,'spikes':n} for (c,sc),n in sorted(test_scale_counts.items())],'independent_seed_signflip_recount':True,'complete':True};path=Q/'GEN16-RECOUNT-20270102.json';assert not path.exists();path.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n',encoding='utf-8');print('VERIFIED',episodes,'replays',replays,'controls',dict(controls),'SHA',sha(path));print(json.dumps({k:v for k,v in result.items() if k not in ('cells','correct_by_seed')},indent=2))