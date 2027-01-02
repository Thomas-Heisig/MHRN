from pathlib import Path
import gzip,hashlib,json,sys,subprocess,collections,statistics,math,itertools
r=Path(sys.argv[1]);q=Path(sys.argv[2]);root=r/'research/experiments/EXP-EMP-20260913-A3';sha=lambda b:hashlib.sha256(b).hexdigest();j=lambda p:json.loads(p.read_bytes());source='531f12335ebeebd7242beb4ba0bd95e81b3dfb8e';source_paths=['src/research/experiment_suite.py','src/research/network_probe.py','research/preregistrations/operational/catalog_completion_v1.json'];source_blob_hashes={p:sha(subprocess.check_output(['git','-C',str(r),'show',source+':'+p])) for p in source_paths}
results={}
def load(name,rq,count):
 p=root/name;m=j(p/'manifest.json');re=j(p/'receipt.json');sel=j(p/'selection.json');assert m['git']['commit']==source and m['git']['dirty'] is False and m['experiment_status']=='completed' and rq in m['research_questions'] and sel['research_question']==rq and sel['scientific_evidence'] is False and sel['execution_mode']=='EXPLORATORY_REEXECUTION';assert re['status']=='completed' and re['error'] is None and re['run_count']==count and re['protocol']==sel['protocol'];compressed=(p/'runs.json.gz').read_bytes();uncompressed=gzip.decompress(compressed);assert sha(compressed)==re['compressed_data_sha256'] and sha(uncompressed)==re['uncompressed_data_sha256'];v=json.loads(uncompressed);assert v['protocol']==sel['protocol'] and v['status']=='completed' and not v['runtime_errors'] and not v['coverage_errors'] and not v['nonfinite_paths'];rows=v['runs'];assert len(rows)==count and all(x['runtime_error'] is None for x in rows);result={'source_artifacts':{(p/n).relative_to(r).as_posix():sha((p/n).read_bytes()) for n in ('manifest.json','receipt.json','selection.json','runs.json.gz')},'question':rq,'protocol':sel['protocol'],'source_commit':source,'seeds':sel['seeds'],'runs':count};results[name]=result;return rows,result
rows,o=load('037-network_impulse_reproducibility_v1','RQ-PING-001',12);index={(x['seed'],x['condition']):x for x in rows};pairs=0;events=0
for seed,on in itertools.product((42,43,44),('on','off')):
 a=index[seed,f'recurrence_{on}_replica_a'];b=index[seed,f'recurrence_{on}_replica_b'];assert a['metrics']==b['metrics'] and a['state_digest_before']==b['state_digest_before'] and a['state_digest_after']==b['state_digest_after'];pairs+=1
 for row in (a,b):
  m=row['metrics'];seq=[(x['tick'],x['neuron_id']) for x in m['spike_sequence']];assert len(seq)==m['total_spikes'] and len(seq)==len(set(seq)) and all(0<=t<256 and n in (0,1,2) for t,n in seq);output=[t for t,n in seq if n==2];returned=[t for t,n in seq if n==0 and t>0];assert m['last_response_latency']==output[-1] and m['first_response_latency']==output[0] and m['recurrent_events']==len(returned) and m['propagation_depth']==output[-1]-output[0]+1 and m['ticks_executed']==256 and m['total_spikes']==(33 if on=='on' else 3);events+=len(seq)
o.update({'exact_replica_pairs':pairs,'spikes_recounted':events,'with_recurrence_total_spikes':33,'without_recurrence_total_spikes':3,'with_recurrence_last_output_tick':62,'without_recurrence_last_output_tick':2,'returned_source_events_on':10,'returned_source_events_off':0})
rows,o=load('054-temporal_state_registered_v1','RQ-TEMP-001',3);horizons={'fast':2,'medium':4,'slow':6};complete=collections.Counter();missing=collections.Counter();tlast={};all_comparisons=0
for x in rows:
 m=x['metrics'];assert m['ticks_executed']==m['ticks_requested']==256 and m['total_spikes']==0 and m['novelty']=='not_registered' and m['prediction_error']=='not_available';c=m['comparisons'];assert len(c)==768;ix={(v['current_tick'],v['horizon']):v for v in c};assert len(ix)==768 and set(ix)==set(itertools.product(range(1,257),horizons));tlast[str(x['seed'])]={}
 for (tick,h),v in ix.items():
  offset=horizons[h];all_comparisons+=1
  if tick<=offset:assert v['reference_tick'] is None and v['discrepancy'] is None and v['digest_changed'] is None;missing[h]+=1
  else:assert v['reference_tick']==tick-offset and math.isfinite(v['discrepancy']) and v['discrepancy']>=0;complete[h]+=1
  if tick==256:tlast[str(x['seed'])][h]=v['discrepancy']
o.update({'all_comparison_records':all_comparisons,'valid_reference_rows':dict(complete),'warmup_missing_reference_rows':dict(missing),'final_recorded_discrepancies':tlast,'spikes':0,'scope':'Checked reference timing and recorded nonnegative comparison values; underlying frames not independently stored, cannot recalc discrepancies from original frame values; no novelty or prediction.'})
rows,o=load('055-learning_timescale_registered_v1','RQ-TIME-001',12);table={}
for tick in (100,1000,10000,100000):
 a=[x['metrics'] for x in rows if x['condition']==str(tick)];assert len(a)==3
 for m in a:assert m['ticks']==tick and m['duration_seconds']>0 and math.isclose(tick/m['duration_seconds'],m['ticks_per_second'],rel_tol=0,abs_tol=1e-10)
 table[str(tick)]={'median_seconds':statistics.median(m['duration_seconds'] for m in a),'median_ticks_per_second':statistics.median(m['ticks_per_second'] for m in a),'min_ticks_per_second':min(m['ticks_per_second'] for m in a),'max_ticks_per_second':max(m['ticks_per_second'] for m in a)}
o.update({'runtime_recount':table,'total_ticks':3*sum((100,1000,10000,100000)),'learning_metric_present':False})
rows,o=load('046-stdp_pair_timing_registered_v1','RQ-STDP-001',3);curves=[]
for x in rows:
 m=x['metrics'];assert m['scientific_evidence'] is False and m['summary']['independent_runs']==0;curve=[]
 for y in m['measurements']:
  dt=y['delta_t_ms'];dv=.1*math.exp(-dt/20) if dt>0 else -.12*math.exp(dt/20) if dt<0 else 0;expected=(.5+dv)-.5;assert expected==y['mean_delta_weight']==y['min_delta_weight']==y['max_delta_weight'];curve.append([dt,expected])
 curves.append(curve)
assert curves[0]==curves[1]==curves[2];o.update({'exact_formula_checks':33,'distinct_curves':1,'independent_runs':0,'scope':'Seed-labelled repeats of same deterministic isolated component; direct exploratory protocol but not 3 independent trials.'})
rows,o=load('044-stdp_weight_matrix_v1','RQ-SNN-004',3);vals=[]
for x in rows:
 m=x['metrics'];assert math.isclose(m['final_mean_weight']-m['initial_mean_weight'],m['mean_weight_delta'],abs_tol=1e-15,rel_tol=0) and m['holdout_episodes_executed']==m['validation_episodes_executed']==0;vals.append({k:m[k] for k in ('initial_mean_weight','final_mean_weight','mean_weight_delta','reward_weight_updates','rewards_applied','holdout_episodes_executed','baseline_target_spiked','trained_target_spiked')})
o.update({'seed_reported_weight_summary':vals,'scope':'Reported arithmetic and counters only; no full weight matrix or measured holdout; no independently verified native trajectory.'})
result={'classification':'EXISTING_CLEAN_EXPLORATORY_DATA_RECOUNT_NOT_NEW_EVID','source_blob_hashes_retrieved_from_frozen_commit':source_blob_hashes,'results':results,'human_review_completed':False,'evidence_promoted':False};out=q/'A3-PING-TEMP-TIME-STDP-RECOUNT-20270102.json';out.open('x',encoding='utf-8').write(json.dumps(result,indent=2)+'\n');print({k:{kk:vv for kk,vv in x.items() if kk not in ('source_artifacts',)} for k,x in results.items()})