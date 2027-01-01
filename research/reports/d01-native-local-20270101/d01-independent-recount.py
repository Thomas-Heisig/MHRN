import json,gzip,hashlib,collections,pathlib,statistics,dataclasses
from src.research import d01_native_runner as runner, d01_native_plan as plan
from src.playground.native_hidden_coincidence import initialize, build_circuit, HIDDEN_EDGES, MAX_WEIGHT
q=pathlib.Path(r'C:\Users\T_hei\MHRN-Alpha7-Git-QA-20270101\overnight-qa-20270101')
r=q/'EXP-LOCAL-D01-NATIVE-20270101'
load=lambda p: json.loads(p.read_bytes())
hashfile=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
a=load(r/'analysis.json'); frozen=load(r/'frozen.json'); started=load(r/'started.json'); end=load(sorted((r/'progress').glob('*.json'))[-1])
assert end['status']=='COMPLETE' and end['completed_arms']==180 and end['completed_training_episodes']==57600 and end['completed_holdout_episodes']==8640 and not (r/'invalid.json').exists()
assert hashfile(r/'frozen.json')==a['frozen_sha256']==started['frozen_sha256']==hashfile(q/'d01-frozen-f13d34a7.json')
assert runner.source_identity()==started['source']==frozen['source']; assert a['source_commit']==started['source']['commit']; assert len(a['arm_receipts'])==180
scores=[]; stats=[]; file_checks=[]; independent=collections.defaultdict(collections.Counter)
for task in plan.TASKS:
 for seed in plan.SEEDS:
  ref=()
  c=build_circuit(initialize(seed)); outputs=[set(map(str,g)) for g in c.outputs]; hidden=[set(map(str,g)) for g in c.hidden]
  for cond in plan.CONDITIONS:
   folder=r/'arms'/f'{task}-{seed}-{cond}'; rec=load(folder/'receipt.json'); raw=folder/'observations.jsonl.gz'; rp=(folder/'receipt.json').relative_to(r).as_posix()
   assert hashfile(raw)==rec['observations_sha256'] and raw.stat().st_size==rec['observations_bytes']; assert {'path':rp,'sha256':hashfile(folder/'receipt.json')} in a['arm_receipts']
   score,rewards=runner.recount_arm(raw,task,seed,cond,ref); assert dataclasses.asdict(score)==rec['score']; scores.append(score)
   if cond=='learn': ref=rewards
   with gzip.open(raw,'rt',encoding='utf-8') as f:
    header=json.loads(next(f)); weights=header['initial_state']['weights']; original=weights.copy(); tr=ha=hc=0; start_correct=end_correct=0
    for row in map(json.loads,f):
     st=row['stimulus']; pair=f"{st['a']}{st['b']}"; t=(st['a'] and st['b']) if task=='AND' else (st['a'] or st['b']) if task=='OR' else st['a']^st['b']
     spikes=row['commitment']['spikes']; out=[sum(z in group for tick in spikes for z in tick) for group in outputs]; h=[sum(z in group for tick in spikes for z in tick) for group in hidden]; action=None if out[0]==out[1] else int(out[1]>out[0]); assert out==row['commitment']['output_counts'] and h==row['commitment']['hidden_counts'] and action==row['commitment']['action'] and t==row['external_true_target_after_commit']
     if row['phase']=='train':
      tr+=1
      if row['episode']<40:start_correct+=int(action==t)
      if row['episode']>=280:end_correct+=int(action==t)
      for i,old,new in row['weight_deltas']: assert weights[i]==old;weights[i]=new
     else:
      ha+=int(action is not None);hc+=int(action==t); assert not row['weight_deltas'] and not any(row['commitment']['exploration_currents']); ct=independent[(task,cond,pair)];ct['trials']+=1;ct['correct']+=int(action==t);ct['abstain']+=int(action is None);ct['silent_both']+=int(out==[0,0]);ct['tie_nonzero']+=int(out[0]==out[1] and out[0]>0);ct['expected_hidden_spikes']+=h[int(pair,2)];ct['unexpected_hidden_spikes']+=sum(h)-h[int(pair,2)];ct['out0_spikes']+=out[0];ct['out1_spikes']+=out[1]
    assert (tr,ha,hc)==(320,score.covered,score.correct)
    assert runner._state_digest(runner.HiddenPolicyState(seed,320,tuple(weights)))==rec['final_state_sha256']
    stats.append({'task':task,'seed':seed,'condition':cond,'first40_train_correct':start_correct,'last40_train_correct':end_correct,'hidden_changed':sum(a!=b for a,b in zip(weights[:HIDDEN_EDGES], original[:HIDDEN_EDGES])),'hidden_at_max':sum(a==MAX_WEIGHT for a in weights[:HIDDEN_EDGES]),'output_changed':sum(a!=b for a,b in zip(weights[HIDDEN_EDGES:],original[HIDDEN_EDGES:])),'output_at_max':sum(a==MAX_WEIGHT for a in weights[HIDDEN_EDGES:]),'output_at_zero':sum(a==0 for a in weights[HIDDEN_EDGES:])})
   file_checks.append({'path':raw.relative_to(r).as_posix(),'sha256':hashfile(raw),'bytes':raw.stat().st_size})
recomputed=plan.analyze(scores); assert all(a[k]==v for k,v in recomputed.items()); assert len(scores)==180
result={'classification':'AI_TECHNICAL_RECOUNT_NOT_HUMAN_REVIEW_NOT_EVID','source_commit':a['source_commit'],'run_id':r.name,'analysis_sha256':hashfile(r/'analysis.json'),'frozen_sha256':a['frozen_sha256'],'progress_complete_sha256':hashfile(sorted((r/'progress').glob('*.json'))[-1]),'complete_progress':end,'verified_arm_files':file_checks,'complete':True,'raw_recount_and_replay_witnesses':180,'same_engine_replay_witnesses':720,'training_recount':57600,'holdout_recount':8640,'all_analysis_fields_equal':True,'posthoc_by_input':[{'task':k[0],'condition':k[1],'pair':k[2],**v} for k,v in sorted(independent.items())],'posthoc_weight_and_train_diagnostics':stats,'limits':'same native engine replay; posthoc diagnostics only; no human or independent external review, no new experiment or formal causality'}
out=q/'D01-RECOUNT-20270101.json'; assert not out.exists();out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n',encoding='utf-8')
for x in result['posthoc_by_input']:
 if x['condition']=='learn':print(x)
for task in plan.TASKS:
 rows=[x for x in stats if x['condition']=='learn' and x['task']==task];print(task,{k:statistics.mean(x[k] for x in rows) for k in ('first40_train_correct','last40_train_correct','hidden_at_max','output_at_max','output_at_zero')})
print('VERIFIED',len(scores),hashfile(out))