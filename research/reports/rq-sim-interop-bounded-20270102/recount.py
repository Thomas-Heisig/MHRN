from pathlib import Path
import hashlib,json,gzip,csv,math,sys
r=Path(sys.argv[1]);out=Path(sys.argv[2]);sha=lambda b:hashlib.sha256(b).hexdigest();j=lambda p:json.loads(p.read_bytes())
v1=r/'research/experiments/EXP-LOCAL-EVAL003-CLI-20270101/001-brian2_single_neuron_v1'; x=r/'research/reports/benchmark-exchange-brian2-20270101'; v2=r/'research/experiments/EXP-LOCAL-EVAL003-V2-20270101'
manifest=j(x/'manifest.json'); receipt=j(v1/'receipt.json'); raw=(v1/'runs.json.gz').read_bytes(); assert sha(raw)==receipt['compressed_data_sha256']==manifest['source_sha256']['runs.json.gz']; unpack=gzip.decompress(raw);assert sha(unpack)==receipt['uncompressed_data_sha256']==manifest['source_uncompressed_sha256']
for p,h in manifest['source_sha256'].items():assert sha((v1/p).read_bytes())==h
for p,h in manifest['outputs'].items():assert sha((x/p).read_bytes())==h
runs=json.loads(unpack)['runs']; assert len(runs)==3; v1rows=[]
with (x/'trace.csv').open(newline='',encoding='utf-8') as file:traces=list(csv.DictReader(file))
with (x/'spikes.csv').open(newline='',encoding='utf-8') as file:spikes=list(csv.DictReader(file))
assert len(traces)==15000 and len(spikes)==787
idx={(int(z['seed']),int(z['source_tick']),int(z['cell_index'])):z for z in traces};assert len(idx)==15000
for item in runs:
 seed=item['seed'];m=item['metrics'];assert seed in (20001,20002,20003) and m['cells']==5 and m['ticks_executed']==1000 and m['brian2_version']=='2.10.1'
 ns={tuple(y) for y in m['native_spikes']};bs={tuple(y) for y in m['brian2_spikes']}; assert len(ns)==len(m['native_spikes']) and len(bs)==len(m['brian2_spikes'])
 for tick in range(1000):
  for cell in range(5):
   z=idx[seed,tick,cell];assert float(z['dt_ms'])==m['dt_ms']
   for field,key in [('input_model_units','input_currents'),('native_v','native_voltages'),('brian2_v','brian2_voltages'),('native_u','native_recovery'),('brian2_u','brian2_recovery')]:assert float(z[field])==m[key][tick][cell]
   assert int(z['native_spike'])==int((tick,cell) in ns) and int(z['brian2_spike'])==int((tick,cell) in bs)
 for engine,key in [('native','native_spikes'),('brian2','brian2_spikes')]:
  entries=sorted((int(z['source_event_index']),int(z['source_tick']),int(z['cell_index'])) for z in spikes if int(z['seed'])==seed and z['engine']==engine);assert entries==[(i,*row) for i,row in enumerate(m[key])]
 v=max(abs(a-b) for u,w in zip(m['native_voltages'],m['brian2_voltages'],strict=True) for a,b in zip(u,w,strict=True));u=max(abs(a-b) for u,w in zip(m['native_recovery'],m['brian2_recovery'],strict=True) for a,b in zip(u,w,strict=True));assert v==m['max_abs_voltage_error'] and u==m['max_abs_recovery_error'] and m['spike_events_equal']==(m['native_spikes']==m['brian2_spikes']) is False and m['conformance_within_1e_8'] is False
 v1rows.append({'seed':seed,'max_v_error':v,'max_u_error':u,'native_spikes':len(ns),'brian2_spikes':len(bs),'spikes_equal':False})
index=j(v2/'DATA/raw_index.json');stats=j(v2/'analysis/statistics.json');assert sha((v2/'analysis/statistics.json').read_bytes())==index['analysis_sha256'];assert len(index['raw_files'])==132 and len(index['generated_code_files'])==60 and index['scientific_evidence'] is False
for files in (index['raw_files'],index['generated_code_files']):
 for p,h in files.items():assert sha((v2/p).read_bytes())==h
statmaps={stage:{(z['seed'],z.get('envelope',stage)):z for z in stats[statname]} for stage,statname in [('local_common_state','local_common_state'),('common_predecessor_replay','common_predecessor_replay'),('free_matched_legacy_envelope','free'),('free_seeded_envelope','free')]}
rows=[]
for p,h in index['raw_files'].items():
 z=json.loads(gzip.decompress((v2/p).read_bytes()));stage=z['stage'];assert z['scientific_evidence'] is False
 if stage not in statmaps:continue
 a,b=z['native'],z['brian'];assert a['actual_initial']==b['actual_initial']==z['initial'] and a['consumed_inputs']==b['consumed_inputs']==z['inputs'] and a['interval_indices']==b['interval_indices']
 n=sum(len(v) for v in a['post_v']);errs={}
 for field in ('pre_v','pre_u','post_v','post_u'):
  ds=[abs(x-y) for u,w in zip(a[field],b[field],strict=True) for x,y in zip(u,w,strict=True)];assert len(ds)==n and all(math.isfinite(x) for x in ds);errs[field]=max(ds)
 same=a['spikes']==b['spikes']; ar=statmaps[stage][z['seed'],z['envelope']];assert ar['max_errors']==errs and ar['spike_events_equal']==same
 strict=same and max(errs['post_v'],errs['post_u'])<=1e-8
 assert ar['strict_free_supported']==strict
 if stage in ('local_common_state','common_predecessor_replay'):assert same and ar['local_supported'] and not a['helper_step_disagreements'] and max(errs.values())<=1e-8
 rows.append({'stage':stage,'envelope':z['envelope'],'seed':z['seed'],'transitions':n,'errors':errs,'spikes_equal':same,'strict_post_pass':strict,'raw_sha256':h})
assert len(rows)==60
summ={s:{'groups':len(z),'transitions':sum(a['transitions'] for a in z),'same_spikes':sum(a['spikes_equal'] for a in z),'strict_pass':sum(a['strict_post_pass'] for a in z),'max_errors':{f:max(a['errors'][f] for a in z) for f in ('pre_v','pre_u','post_v','post_u')}} for s in statmaps for z in [[a for a in rows if a['stage']==s]]}
assert summ['local_common_state']['groups']==12 and summ['local_common_state']['transitions']==768 and summ['local_common_state']['strict_pass']==12 and summ['common_predecessor_replay']['groups']==24 and summ['common_predecessor_replay']['transitions']==120000 and summ['common_predecessor_replay']['strict_pass']==24 and summ['free_matched_legacy_envelope']['strict_pass']==0 and summ['free_seeded_envelope']['strict_pass']==10
result={'classification':'READ_ONLY_INTEROP_RECOUNT_NOT_NEW_DATA_OR_EVID','v1_source_commit':manifest['source_commit'],'v1':v1rows,'verified_csv_rows':15000,'verified_spike_csv_rows':787,'v2_raw_files_hash_verified':132,'v2_generated_code_hash_verified':60,'v2_comparison_rows':rows,'v2_summary':summ,'v2_analysis_sha256':index['analysis_sha256'],'v2_raw_index_sha256':sha((v2/'DATA/raw_index.json').read_bytes()),'v1_manifest_sha256':sha((v1/'manifest.json').read_bytes()),'v1_export_manifest_sha256':sha((x/'manifest.json').read_bytes()),'evidence_promoted':False,'independent_authorship_replication':False}
with out.open('x',encoding='utf-8') as f:f.write(json.dumps(result,indent=2)+'\n')
print({k:v for k,v in result.items() if k!='v2_comparison_rows'})