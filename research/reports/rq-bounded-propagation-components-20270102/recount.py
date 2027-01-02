import sys,pathlib,json,gzip,hashlib,statistics,collections,math
root=pathlib.Path(sys.argv[1])/'research/experiments';q=pathlib.Path(sys.argv[2]);spec={'5D002':('EXP-LOCAL-5D002-20270101','EXP-BATCH-20260914074039-16'),'HOM001':('EXP-LOCAL-AUDIT-HOM001-20270101','EXP-BATCH-20260914074039-13'),'EVAL001':('EXP-LOCAL-EVAL001-20270101','EXP-BATCH-20260914074039-78'),'MEM002':('EXP-LOCAL-MEM002-20270101',),'REG002':('EXP-LOCAL-REG002-20270101','EXP-BATCH-20260914074039-39','EXP-REG-0002-R1'),'WM001':('EXP-LOCAL-WM001-20270101',)}
sha=lambda b:hashlib.sha256(b).hexdigest();dig=lambda d:sha(json.dumps(d,sort_keys=True,separators=(',',':'),allow_nan=False).encode());records={}
for typ,names in spec.items():
 group={}
 for n in names:
  d=root/n;mf=d/'manifest.json';idx=d/'DATA/runs_index.json';m=json.loads(mf.read_bytes());i=json.loads(idx.read_bytes());assert m['git']['dirty'] and m['experiment_status']=='completed' and i['run_count']==len(i['runs']);assert len({(x['condition'],x['seed'])for x in i['runs']})==len(i['runs']);assert set(x['path'] for x in i['runs'])=={x.relative_to(d).as_posix() for x in (d/'DATA/raw').glob('*.gz')};rows=[];counts=collections.Counter();errors=[]
  for x in i['runs']:
   p=d/x['path'];b=p.read_bytes();assert len(b)==x['size_bytes'] and sha(b)==x['sha256'];rb=gzip.decompress(b);assert len(rb)==x['uncompressed_bytes'];a=json.loads(rb);assert (a['condition'],a['seed'],a['experiment_id'],a['runtime_error'])==(x['condition'],x['seed'],n,None);v=a['metrics'];key=(a['condition'],a['seed']);row={'condition':key[0],'seed':key[1],'raw_sha256':x['sha256'],'raw_path':x['path'],'state_digest_before':a['state_digest_before'],'state_digest_after':a['state_digest_after']}
   def eq(field,calc,stored):
    if calc==stored:counts[field+'_match']+=1
    else:counts[field+'_mismatch']+=1;errors.append({'condition':key[0],'seed':key[1],'field':field,'computed':calc,'stored':stored})
   if typ=='5D002':
    trace=v['spike_sequence'];eq('total_spikes',len(trace),v['total_spikes']);eq('activated_neurons',len({f['neuron_id']for f in trace}),v['activated_neurons']);assert all(0<=f['tick']<256 for f in trace);row.update({k:v[k] for k in ('total_spikes','activated_neurons','propagation_depth','first_response_latency','last_response_latency','total_synapses','delivered_synaptic_events','ticks_executed','dimensions','control')},trace_sha=dig(trace));counts['native_ticks']+=v['ticks_executed']
   elif typ=='EVAL001':
    tr=v['spike_trace'];assert len(tr)==v['ticks_executed']==256 and all(len(set(t))==len(t) and all(0<=j<v['neurons'] for j in t)for t in tr);per=[len(t) for t in tr];out=[len(set(t)&set(v['output_indices'])) for t in tr];eq('spikes_per_tick',per,v['spikes_per_tick']);eq('total_spikes',sum(per),v['total_spikes']);eq('output_spikes',sum(out),v['output_spikes']);eq('first_output_tick',next((j for j,z in enumerate(out)if z),None),v['first_output_tick']);eq('active_neuron_fraction',len(set(j for t in tr for j in t))/v['neurons'],v['active_neuron_fraction']);eq('response_digest',dig(tr),v['response_digest']);eq('graph_digest',dig(v['edges']),v['graph_digest']);assert v['neurons']==128 and v['synapses']==len(v['edges'])==1024 and all(z==8 for z in collections.Counter(e[0]for e in v['edges']).values()) and len({(e[0],e[1])for e in v['edges']})==1024 and v['finite_state'] and not v['learning_enabled'];row.update(output_spikes_recount=sum(out),output_spikes_stored=v['output_spikes'],first_output_tick=v['first_output_tick'],total_spikes=v['total_spikes'],response_digest=v['response_digest'],graph_digest=v['graph_digest'],dimensions_external_geometry=v['dimensions_external_geometry'],core_id_dimensions=v['core_id_dimensions']);counts['native_ticks']+=256
   elif typ=='HOM001':
    assert v['audit_complete'] and not v['direct_test_of_hypothesis'] and not v['scientific_evidence'] and not v['automatic_evidence_promotion'];row.update(v);counts['audit_only']+=1
   elif typ=='MEM002':
    assert v['claim_scope']=='component_engineering_screen_not_snn_learning' and not v['snn_involved'] and not v['scientific_evidence'] and v['trials']==24;eq('accuracy_from_aggregate',v['correct']/v['trials'],v['accuracy']);row.update(v);counts['aggregate_trial_count']+=v['trials']
   elif typ=='REG002':
    assert v['ticks_executed']==128;eq('recovery_ratio_from_aggregate',v['recovery_phase_spikes']/max(1,v['pressure_phase_spikes']),v['recovery_ratio']);row.update(v);counts['reported_native_ticks']+=128
   elif typ=='WM001':
    assert v['claim_scope']=='component_engineering_screen_not_snn_learning' and not v['snn_involved'] and not v['scientific_evidence'];row.update(v);counts['reported_prediction_count']+=v['evaluated_predictions']
   rows.append(row)
  summary={}
  for c in sorted({x['condition']for x in rows}):
   rr=[x for x in rows if x['condition']==c];v={'n':len(rr)}
   for field in ('total_spikes','activated_neurons','propagation_depth','output_spikes_recount','output_spikes_stored','correct','trials','retrievals','accuracy','mean_prediction_error','recovery_ratio','pressure_phase_spikes','recovery_phase_spikes','evaluated_predictions','held_out'):
    if field in rr[0] and all(isinstance(z[field],(int,float))for z in rr):v[field]={'min':min(z[field]for z in rr),'max':max(z[field]for z in rr),'mean':statistics.mean(z[field]for z in rr),'sum':sum(z[field]for z in rr)}
   summary[c]=v
  fixed=[]
  if typ=='EVAL001':
   for seed in sorted({x['seed']for x in rows}):
    a=[x for x in rows if x['seed']==seed and x['condition'].startswith('fixed_graph_label_')];fixed.append({'seed':seed,'graph_equal':len({x['graph_digest']for x in a})==1,'spike_trace_equal':len({x['response_digest']for x in a})==1,'output_equal':len({x['output_spikes_recount']for x in a})==1})
  group[n]={'git':m['git'],'source_freeze_sha':m['source_freeze_sha'],'manifest_sha256':sha(mf.read_bytes()),'index_sha256':sha(idx.read_bytes()),'rows':rows,'counts':dict(counts),'discrepancies':errors,'summary':summary,'label_controls':fixed}
 a=group[names[0]];comp={}
 if len(names)>=2:
  b=group[names[1]];pairs={(x['condition'],x['seed']):x for x in b['rows']};assert set(pairs)=={(x['condition'],x['seed'])for x in a['rows']};fields=('trace_sha','total_spikes','activated_neurons','propagation_depth') if typ=='5D002' else ('response_digest','graph_digest','total_spikes','output_spikes_recount') if typ=='EVAL001' else ('recovery_ratio','pressure_phase_spikes','recovery_phase_spikes','total_spikes') if typ=='REG002' else ('audit_complete','direct_test_of_hypothesis','scientific_evidence');comp={field:sum(x[field]==pairs[x['condition'],x['seed']][field]for x in a['rows'])for field in fields};comp['pairs']=len(pairs)
 records[typ]={'sources':group,'paired_archived_fields':comp}
 print(typ,'comparison',comp,'local counts',a['counts'],'local summary',a['summary'],'discrepancies',len(a['discrepancies']),flush=True)
result={'classification':'BOUNDED_HISTORICAL_DESCRIPTIVE_RECOUNT_NOT_EVID','records':records,'originals_unchanged':True,'new_experiment_run':False,'evidence_promoted':False,'human_review':False};target=q/'RQ-SIX-LEGACY-RAW-RECOUNT-20270102.json';target.open('xb').write((json.dumps(result,indent=2,sort_keys=True)+'\n').encode());print('Original arms',sum(len(v['rows'])for x in records.values()for v in x['sources'].values()),'all source gzip hashes verified; receipt',sha(target.read_bytes()),flush=True)