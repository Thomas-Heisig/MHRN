import sys,pathlib,json,gzip,hashlib,collections,statistics,math
r,q=map(pathlib.Path,sys.argv[1:]);sha=lambda b:hashlib.sha256(b).hexdigest();j=lambda p:json.loads(p.read_bytes());names={'E01':'EXP-BATCH-20260914074039-90','E02':'EXP-BATCH-20260914074039-91','E03':'EXP-LOCAL-MSBAE03-20270101','E04':'EXP-LOCAL-MSBAE04-20270101','E05':'EXP-BATCH-20260914074039-94'};rows={};sources={};total=0
for k,n in names.items():
 p=r/'research/experiments'/n;m=j(p/'manifest.json');i=j(p/'DATA/runs_index.json');assert m['experiment_status']=='completed' and m['validity']['valid'] and m['git']['dirty'] and m['execution_contract']['question_id']=='RQ-MSBA-'+k;assert i['run_count']==len(i['runs'])==m['results']['run_count'];rows[k]=[];sources[k]={'paths':{x.relative_to(r).as_posix():sha(x.read_bytes())for x in (p/'manifest.json',p/'DATA/runs_index.json')},'raw':{}}
 for x in i['runs']:
  f=p/x['path'];b=f.read_bytes();assert sha(b)==x['sha256'] and len(b)==x['size_bytes'];bb=gzip.decompress(b);assert len(bb)==x['uncompressed_bytes'];a=json.loads(bb);assert a['experiment_id']==n and a['seed']==x['seed'] and a['condition']==x['condition'] and a['runtime_error'] is None and a['state_digest_after']==a['state_digest_before'];z=a['metrics'];assert z['research_question']=='RQ-MSBA-'+k and z['canonical_snn_synapse_state']=='not_accessed' and z['production_peripheral_activation_enabled'] is False;sources[k]['raw'][f.relative_to(r).as_posix()]=sha(b);total+=1
  if k=='E01':
   assert z['energy_source_type']=='NORMALIZED_MODEL_ESTIMATE' and math.isclose(z['correct_decisions']/z['matched_task_count'],z['task_accuracy']) and math.isclose(z['normalized_energy_units']/z['correct_decisions'],z['normalized_energy_units_per_correct_decision']) and math.isclose(z['synaptic_events']/z['correct_decisions'],z['synaptic_events_per_correct_decision']);v={a:z[a]for a in ('correct_decisions','matched_task_count','normalized_energy_units','normalized_energy_units_per_correct_decision','synaptic_events','synaptic_events_per_correct_decision')}
  elif k=='E02':
   assert z['resource_budget_consumed']<=z['resource_budget'] and z['equal_budget_verified'] and math.isclose(z['utility_captured']/z['time_to_budget_exhaustion'],z['task_accuracy']);v={a:z[a]for a in ('resource_budget','resource_budget_consumed','utility_captured','task_accuracy','time_to_budget_exhaustion')}
  elif k=='E03':
   assert math.isclose(z['task_accuracy']*48/z['visual_energy_units'],z['correct_per_energy_unit']);v={a:z[a]for a in ('roi_overlap_with_task_relevant_region','task_accuracy','visual_energy_units','correct_per_energy_unit')}
  elif k=='E04':
   h=z['checksums'];assert z['admitted_symbol_count']==len(h) and math.isclose(z['admitted_symbol_rate'],len(h)/z['input_count']);mism=sum(x['input_sha256']!=x['output_sha256']or x['input_sha256']!=x['recorded_sha256']for x in h);assert mism==z['checksum_mismatches'];v={a:z[a]for a in ('admitted_symbol_count','input_count','admitted_symbol_rate','checksum_mismatches','exact_payload_mismatches','exact_integrity_pass')};v['checksum_digest_rows']=len(h);v['checksum_records']=h
  else:
   assert math.isclose(sum(z['baseline_allocation'].values()),1) and math.isclose(sum(z['post_lesion_allocation'].values()),1);v={a:z[a]for a in ('baseline_allocation','post_lesion_allocation','sensor_lesion','task_recovery','incremental_energy_cost','compensatory_gate_change')}
  rows[k].append({'condition':a['condition'],'seed':a['seed'],'metrics':v})
 assert len({(x['condition'],x['seed'])for x in rows[k]})==len(rows[k])
assert total==51
aggregates={}
for k,rs in rows.items():
 d=collections.defaultdict(list)
 for x in rs:d[x['condition']].append(x['metrics'])
 aggregates[k]={c:{key:{'mean':statistics.mean(z[key]for z in zs),'min':min(z[key]for z in zs),'max':max(z[key]for z in zs),'sum':sum(z[key]for z in zs)}for key,val in zs[0].items()if type(val) in (float,int)}for c,zs in d.items()}
ret={'classification':'READ_ONLY_COMPONENT_DATA_RECOUNT_NOT_EVID','source_sets':sources,'arms':total,'aggregates':aggregates,'rows':rows,'evidence_promoted':False,'scope':'Dirty historical deterministic component references, canonical SNN not accessed. Per-arm source hashes plus arithmetic checks, no actual hardware energy, no SNN learning, no independent re-execution. E04 equality of stored hashes only, payload bytes not independently rehashed.'};o=q/'MSBA-COMPONENT-RAW-RECOUNT-20270102.json';o.open('xb').write((json.dumps(ret,indent=2,ensure_ascii=False)+'\n').encode());print(json.dumps(aggregates,indent=2,ensure_ascii=False))
