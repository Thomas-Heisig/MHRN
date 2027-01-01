"""Independent file-based D03 recount; no training, parameter search or EVID."""
import collections, gzip, hashlib, json, pathlib
from dataclasses import asdict
from src.research import d03_gain_diagnostic as d
from src.research.generalization_episode_v2 import ARMS, _observe_episode_core
from src.research.gen001_v2_plan import frozen_config
Q=pathlib.Path(r'C:\Users\T_hei\MHRN-Alpha7-Git-QA-20270101\overnight-qa-20270101'); R=Q/'EXP-LOCAL-D03-GAIN-FIX01-20270101'
load=lambda p: json.loads(p.read_bytes())
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
wire=lambda o: json.loads(json.dumps(o))
analysis=load(R/'analysis.json'); frozen=load(R/'frozen.json'); started=load(R/'started.json'); end=load(sorted((R/'progress').glob('*.json'))[-1]); assert end['status']=='COMPLETE' and end['complete_episodes']==d.TOTAL and not (R/'invalid.json').exists(); assert sha(R/'frozen.json')==analysis['frozen_sha256']==started['frozen_sha256']; assert frozen['protocol']==d.protocol(); assert d.source_identity()==started['source']==frozen['verification']['source']; assert analysis['source_commit']==started['source']['commit']; assert len(analysis['raw_files'])==12
recount=[]; controls=collections.Counter(); episodes=0; replay=0; hashes=[]; detailed=[]
for seed in d.SEEDS:
 raw=R/f'seed-{seed}.jsonl.gz'; rec={'path':raw.name,'sha256':sha(raw),'bytes':raw.stat().st_size}; assert rec in analysis['raw_files']; hashes.append(rec)
 with gzip.open(raw,'rt',encoding='utf-8') as f:
  rows=iter(map(json.loads,f)); p0,w0=d.measurement_control(seed); p=d.calibration_plan(seed); start=(.05,)*40; off_traces={}
  def read(ep_plan,ep,weights,cfg,role,arm,gain,replay_now=False):
   global episodes,replay
   row=next(rows); assert (row['role'],row['arm'],row['gain'])==(role,arm,gain); o=row['observation']; assert o['episode_id']==ep.episode_id and o['partition']==ep.partition and o['expected_output']==ep.expected_output and o['scale']==1.0; assert o['weights_before']==list(weights) and len(o['trace'])==ep_plan.ticks
   assert o['cue_sha256']==ep.stimulus_sha256(); assert list(range(ep_plan.ticks))==[t['tick'] for t in o['trace']]
   ids={n:i for i,n in enumerate(o['output_node_ids'])}; counts=collections.Counter(); native_inputs=set(o['input_node_ids']); input_count=0
   for t in o['trace']:
    delivered=[[x.channel,x.current] for x in ep.pulses if x.tick==t['tick']]; assert t['delivered_inputs']==delivered
    teacher=[ep.expected_output,ep_plan.teacher_current] if role=='train' and t['tick']==ep_plan.teacher_tick else None; assert t['delivered_teacher']==teacher
    actual=[ids[z] for z in t['observed_spikes'] if z in ids]; assert actual==t['observed_outputs']; counts.update(actual); input_count+=sum(z in native_inputs for z in t['observed_spikes'])
   outcome='no_output' if not counts else 'multiple_outputs' if len(counts)>1 else 'correct' if ep.expected_output in counts else 'wrong_output'; assert ('training_teacher' if role=='train' else outcome)==o['outcome'];
   if role!='train': assert not o['reward_submitted'] and o['reward_weight_updates']==0 and o['weights_after']==list(weights)
   if replay_now:
    obs=_observe_episode_core(cfg,ep_plan,ep,weights,arm=arm if role=='train' else None); assert wire(asdict(obs))==o,'same engine witness mismatch'; replay+=1
   episodes+=1; return o,outcome,input_count
  cfg=frozen_config(); cfg['network']['weight_max']=512.0
  for e in p0.partition('validation')+p0.partition('holdout'):
   o,oc,ic=read(p0,e,w0,cfg,'control',None,1,True); assert oc==('correct' if e.partition=='validation' else 'no_output'); controls[e.partition]+=1
  for arm in ARMS:
   w=start
   for i,e in enumerate(p.partition('train')):
    o,oc,ic=read(p,e,w,frozen_config(),'train',arm,1,i in (0,23));w=tuple(o['weights_after']); assert e.expected_output in o['trace'][p.teacher_tick]['observed_outputs']
   assert (w!=start if arm=='learning_on' else w==start)
   for gain in d.GAINS:
    cfg,scaled=d.scaled_inference(w,gain); counts=collections.Counter(); input_count=0
    for i,e in enumerate(p.partition('holdout')):
     o,oc,ic=read(p,e,scaled,cfg,'probe',arm,gain,i in (0,7) and gain in (1,256));counts[oc]+=1;input_count+=ic
     if arm!='learning_on':
      key=(gain,e.episode_id); trace=o['trace'];
      if key in off_traces: assert off_traces[key]==trace
      else:off_traces[key]=trace
    recount.append({'seed':seed,'arm':arm,'gain':gain,**{k:counts[k] for k in ('correct','wrong_output','multiple_outputs','no_output')}});detailed.append({'seed':seed,'arm':arm,'gain':gain,'native_input_spikes':input_count})
  assert next(rows,None) is None
assert episodes==d.TOTAL; result=d.analyze(recount,True); assert all(analysis[k]==v for k,v in result.items());
out={'classification':'AI_TECHNICAL_RECOUNT_NOT_HUMAN_REVIEW_NOT_EVID','source_commit':analysis['source_commit'],'frozen_sha256':analysis['frozen_sha256'],'analysis_sha256':sha(R/'analysis.json'),'episodes_recounted':episodes,'same_engine_replay_witnesses':replay,'controls':dict(controls),'hashes':hashes,'result':result,'diagnostic_input_spike_counts':detailed,'complete':True}; path=Q/'D03-RECOUNT-FIX01-20270101.json';assert not path.exists();path.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n',encoding='utf-8');print('VERIFIED',episodes,'replay',replay,'controls',dict(controls),'result',result['result'],sha(path))
for arm in ARMS:
 for g in d.GAINS:
  print(arm,g,{k:sum(r[k] for r in recount if r['arm']==arm and r['gain']==g) for k in ('correct','wrong_output','multiple_outputs','no_output')})