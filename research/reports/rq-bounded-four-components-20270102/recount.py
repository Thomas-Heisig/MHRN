import sys,pathlib,json,gzip,hashlib,statistics,math,collections
root=pathlib.Path(sys.argv[1])/'research/experiments';q=pathlib.Path(sys.argv[2]);spec={'PERF001':('EXP-LOCAL-PERF001-20270101','EXP-BATCH-20260914074039-41'),'LIFE001':('EXP-LOCAL-LIFE001-20270101','EXP-BATCH-20260914074039-43'),'PROFILE001':('EXP-LOCAL-PROFILE001-20270101',),'REG001':('EXP-LOCAL-REG001-20270101','EXP-BATCH-20260914074039-10')};sha=lambda b:hashlib.sha256(b).hexdigest();records={}
for typ,names in spec.items():
 group={}
 for n in names:
  d=root/n;mf=d/'manifest.json';idx=d/'DATA/runs_index.json';m=json.loads(mf.read_bytes());i=json.loads(idx.read_bytes());assert m['git']['dirty'] and m['experiment_status']=='completed' and i['run_count']==len(i['runs']);assert set(x['path']for x in i['runs'])=={x.relative_to(d).as_posix()for x in (d/'DATA/raw').glob('*.gz')};rows=[];counts=collections.Counter();errors=[]
  for x in i['runs']:
   p=d/x['path'];b=p.read_bytes();assert len(b)==x['size_bytes'] and sha(b)==x['sha256'];rb=gzip.decompress(b);assert len(rb)==x['uncompressed_bytes'];a=json.loads(rb);assert (a['condition'],a['seed'],a['experiment_id'],a['runtime_error'])==(x['condition'],x['seed'],n,None);v=a['metrics'];key=(a['condition'],a['seed']);row={'condition':key[0],'seed':key[1],'raw_sha256':x['sha256'],'raw_path':x['path'],'metrics':v}
   def eq(field,calc,stored):
    if calc==stored or (isinstance(calc,(float,int))and isinstance(stored,(float,int)) and math.isclose(calc,stored,rel_tol=1e-12,abs_tol=1e-12)):counts[field+'_match']+=1
    else:counts[field+'_mismatch']+=1;errors.append({'condition':key[0],'seed':key[1],'field':field,'computed':calc,'stored':stored})
   if typ=='PERF001':
    assert v['ticks_executed']==10000 and all(v[k]>0 for k in ('construction_seconds','core_step_seconds','digest_seconds'));eq('time_sum',sum(v[k]for k in('construction_seconds','core_step_seconds','digest_seconds')),v['measured_total_seconds']);eq('rate',v['ticks_executed']/v['core_step_seconds'],v['ticks_per_second']);row['core_fraction']=v['core_step_seconds']/v['measured_total_seconds'];counts['reported_ticks']+=v['ticks_executed']
   elif typ=='LIFE001':
    assert 'independent task instances' in v['interpretation_limit'] and len(v['task_successes'])==len(v['task_final_mean_weights'])==3;eq('success_fraction',sum(v['task_successes'])/3,v['retained_success_fraction']);eq('weight_range',max(v['task_final_mean_weights'])-min(v['task_final_mean_weights']),v['weight_range']);counts['reported_task_outputs']+=3
   elif typ=='PROFILE001':
    assert v['claim_scope']=='component_engineering_screen_not_snn_learning' and not v['snn_involved'] and not v['scientific_evidence'] and not v['psychological_personality_claim'];eq('accuracy_from_aggregate',v['correct']/v['trials'],v['accuracy']);eq('update_count',len(v['final_profile']['update_log']),v['update_count']);counts['reported_trials']+=v['trials']
   elif typ=='REG001':
    assert v['drives']['tick']==v['functional_state']['tick']==v['regulatory_state']['tick']==a['seed'];eq('mean_uncertainty',statistics.mean(v['drives']['uncertainty'].values()),v['functional_state']['uncertainty']);counts['component_snapshots']+=1
   rows.append(row)
  summary={}
  for c in sorted({x['condition']for x in rows}):
   rs=[x for x in rows if x['condition']==c];v={'n':len(rs)}
   if typ=='PERF001':v.update(core_fraction_min=min(x['core_fraction']for x in rs),core_fraction_max=max(x['core_fraction']for x in rs),core_fraction_mean=statistics.mean(x['core_fraction']for x in rs),tps_median=statistics.median(x['metrics']['ticks_per_second']for x in rs),reported_spikes=sum(x['metrics']['total_spikes']for x in rs))
   elif typ=='LIFE001':v.update(reported_success=sum(sum(x['metrics']['task_successes'])for x in rs),reported_tasks=3*len(rs),weight_range_max=max(x['metrics']['weight_range']for x in rs))
   elif typ=='PROFILE001':v.update(correct=sum(x['metrics']['correct']for x in rs),trials=sum(x['metrics']['trials']for x in rs),updates=sum(x['metrics']['update_count']for x in rs),selection_digests=[x['metrics']['selection_digest']for x in rs])
   elif typ=='REG001':v.update(functional_states=[x['metrics']['functional_state']for x in rs],integrity=[x['metrics']['drives']['drives']['sensory_integrity']for x in rs],pressure=[x['metrics']['drives']['drives']['resource_pressure']for x in rs],continuity=[x['metrics']['drives']['drives']['continuity_risk']for x in rs])
   summary[c]=v
  group[n]={'git':m['git'],'source_freeze_sha':m['source_freeze_sha'],'manifest_sha256':sha(mf.read_bytes()),'index_sha256':sha(idx.read_bytes()),'rows':rows,'counts':dict(counts),'discrepancies':errors,'summary':summary}
 a=group[names[0]];comp={}
 if len(names)==2:
  b=group[names[1]];pairs={(x['condition'],x['seed']):x for x in b['rows']};assert set(pairs)=={(x['condition'],x['seed'])for x in a['rows']};comp={'pairs':len(pairs)}
  if typ=='PERF001':comp['reported_total_spikes_equal']=sum(x['metrics']['total_spikes']==pairs[x['condition'],x['seed']]['metrics']['total_spikes']for x in a['rows'])
  else:comp['all_metrics_equal']=sum(x['metrics']==pairs[x['condition'],x['seed']]['metrics']for x in a['rows'])
 records[typ]={'sources':group,'paired_archived_fields':comp};print(typ,'comparison',comp,'counts',a['counts'],'summary',a['summary'],'discrepancies',len(a['discrepancies']),flush=True)
result={'classification':'BOUNDED_HISTORICAL_DESCRIPTIVE_RECOUNT_NOT_EVID','records':records,'originals_unchanged':True,'new_experiment_run':False,'evidence_promoted':False,'human_review':False};target=q/'RQ-FOUR-COMPONENT-LEGACY-RECOUNT-20270102.json';target.open('xb').write((json.dumps(result,indent=2,sort_keys=True)+'\n').encode());print('Original arms',sum(len(v['rows'])for x in records.values()for v in x['sources'].values()),'all source gzip hashes verified; receipt',sha(target.read_bytes()),flush=True)