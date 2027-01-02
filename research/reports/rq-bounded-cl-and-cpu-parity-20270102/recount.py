import sys,pathlib,zipfile,hashlib,json,itertools,statistics,math,collections
q=pathlib.Path(sys.argv[1]);p=pathlib.Path('F:/MHRN/artifacts/cloud-import-20270101/originals');sha=lambda b:hashlib.sha256(b).hexdigest();digest=lambda x:sha(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode());close=lambda a,b:math.isclose(a,b,abs_tol=1e-12,rel_tol=0)
def signflip(x):
 obs=abs(sum(x));return sum(abs(sum(a*b for a,b in zip(x,s,strict=True)))>=obs-1e-12 for s in itertools.product((-1,1),repeat=len(x)))/2**len(x)
result={'classification':'READ_ONLY_INDEPENDENT_ORIGINAL_DATA_RECOUNT_NOT_NEW_EVID','new_measurement':False,'evidence_promoted':False,'results':{}}
f=p/'MHRN-V76-CL002-CL003-Rohdaten-und-Review.zip';zipsha=sha(f.read_bytes());assert zipsha=='64f051b10c51b76acb02142b13729b357923dc7b6a596f1e3a86238cfc750e7c';
with zipfile.ZipFile(f) as z:
 assert z.testzip() is None; review=json.loads(z.read('review-v76.json'));assert review['complete'] and len(review['reviews'])==2
 for number,seeds,conditions in [(2,range(201,210),('B1_naive_online','B2_raw_replay','B3_semantic_prototype','B4_random_prototype')),(3,range(301,313),('R05','R20','R40','S05','S20','S40','X20'))]:
  prefix=f'actual-v76-clreplay-{number}/';summary=json.loads(z.read(prefix+'replay-result.json'));ref=review['reviews'][number-2];rows=[];hashes={};pred=updates=0;accuracy_fields=0
  for seed in seeds:
   name=prefix+f'seed-{seed}.json';b=z.read(name);hashes[name]=sha(b);j=json.loads(b);assert j['seed']==seed and j['native_step_returns']==0 and j['plan_sha256']==summary['plan_sha256'];pred+=j['prediction_returns'];updates+=j['readout_update_returns'];assert set(x['condition'] for x in j['rows'])==set(conditions) and len(j['rows'])==len(conditions)
   for row in j['rows']:
    assert row['seed']==seed and not row['aborted'];matrix=row['task_accuracy_matrix'];assert len(matrix)==5 and all(len(a)==5 for a in matrix);assert all((v is None if col>i else isinstance(v,(int,float)) and 0<=v<=1) for i,a in enumerate(matrix) for col,v in enumerate(a));acc=statistics.mean(matrix[-1]);forget=statistics.mean(max(matrix[i][k] for i in range(k,4))-matrix[-1][k] for k in range(4));assert close(acc,row['final_average_accuracy']) and close(forget,row['mean_forgetting']);accuracy_fields+=15;rows.append(row)
  assert rows==summary['result']['runs'] and pred==ref['actual_predictions']==summary['counts']['predictions'] and updates==ref['actual_readout_updates']==summary['counts']['readout_updates'] and ref['native_returns']==summary['counts']['native_returns']==0
  by={(x['seed'],x['condition']):x for x in rows};mean={c:{field:statistics.mean(by[s,c][field] for s in seeds) for field in ('final_average_accuracy','mean_forgetting','current_task_updates','replay_updates')} for c in conditions};assert all(close(v,ref['means'][c][k]) for c,d in mean.items() for k,v in d.items());
  if number==2: contrasts=[('C1_accuracy_semantic_minus_raw','final_average_accuracy','B3_semantic_prototype','B2_raw_replay'),('C2_forgetting_raw_minus_semantic','mean_forgetting','B2_raw_replay','B3_semantic_prototype'),('C3_accuracy_semantic_minus_random','final_average_accuracy','B3_semantic_prototype','B4_random_prototype')]
  else:
   assert all(x['current_task_updates']+x['replay_updates']==x['total_updates']==10000 for x in rows)
   contrasts=[('C1_S20_minus_R20_accuracy','final_average_accuracy','S20','R20'),('C2_R20_minus_S20_forgetting','mean_forgetting','R20','S20'),('C3_S20_minus_X20_accuracy','final_average_accuracy','S20','X20'),('C4_dose_interaction_accuracy','final_average_accuracy','S20','R20','S05','R05'),('S40_minus_R40_accuracy','final_average_accuracy','S40','R40'),('R40_minus_S40_forgetting','mean_forgetting','R40','S40')]
  rr=[]
  for name,k,a,b,*extra in contrasts:
   d=[by[s,a][k]-by[s,b][k]-(by[s,extra[0]][k]-by[s,extra[1]][k] if extra else 0) for s in seeds];old=next(v for v in ref['independent_contrasts'] if v['name']==name);m=statistics.mean(d);pv=signflip(d);assert close(m,old['mean']) and close(pv,old['sign_flip_p']),(name,m,pv,old);rr.append({'name':name,'mean':m,'sign_flip_p':pv,'minimum_effect':old['minimum_effect'],'recorded_pass':old['passed']})
  result['results'][f'CL00{number}']={'original_archive_sha256':zipsha,'source_review_sha256':sha(z.read('review-v76.json')),'source_replay_result_sha256':sha(z.read(prefix+'replay-result.json')),'seed_artifact_hashes':hashes,'seeds':list(seeds),'arms':len(rows),'accuracy_matrix_observations':accuracy_fields,'predictions':pred,'readout_updates':updates,'native_returns':0,'means':mean,'contrasts':rr,'scope':'Same historical seed schedules, imported cloud repeat; supervised softmax-rate readout, not native SNN. No fresh local simulation or human review.'}
f=p/'MHRN-V83-Rohdaten.zip';zipsha=sha(f.read_bytes());assert zipsha=='cad2ff71664421b816eb6822f777cd3ffdb07b41a1fbf7467e0f667ce47bcdf1';
with zipfile.ZipFile(f) as z:
 hashes=json.loads(z.read('SHA256SUMS.json'));assert len(hashes)==39 and set(hashes)|{'SHA256SUMS.json'}==set(z.namelist());assert all(sha(z.read(k))==v for k,v in hashes.items());rev=json.loads(z.read('review-v83.json'));plan=json.loads(z.read('protocol-v83-CPU-PAR-candidate.json'));assert plan['seeds']==list(range(910001,910021));tot=spikes=events=0;rows=[]
 for seed in plan['seeds']:
  name=f'actual-v83-bundle/{seed}.json';j=json.loads(z.read(name));assert j['seed']==seed and j['actual_steps']==2000 and j['exact'] and j['first_mismatch'] is None and not j['state_fields_differ'];a,b=j['A'],j['B'];assert a==b
  for run in (a,b):
   assert run['seed']==seed and run['n']==256 and run['ticks']==run['actual_returns']==1000 and len(run['trace'])==len(run['tick_digests'])==1000 and len(run['connections'])==2048;assert len(set(tuple(x[:2]) for x in run['connections'] if x[4]))==sum(x[4] for x in run['connections']);assert digest(run['final_state'])==run['final_digest'] and digest(run['final_state']['events'])==run['event_queue_digest'];num_spikes=0;num_events=0;out=collections.defaultdict(list);pending=collections.defaultdict(list);counts=collections.Counter();last={};queue=0
   for src,dst,w,d,ok in run['connections']:
    if ok:out[src].append((dst,w,d))
   for tick,(t,ids,delivered,queued) in enumerate(run['trace']):
    assert t==tick and len(set(ids))==len(ids) and digest(ids)==run['tick_digests'][tick];due=pending.pop(tick,[]);assert len(due)==delivered;num_events+=delivered;queue-=delivered
    for a_id in ids:
     counts[a_id]+=1;last[a_id]=tick;num_spikes+=1
     for dest,w,d in out[a_id]:pending[tick+d].append({'source_id':a_id,'target_id':dest,'weight':w,'delivery_tick':tick+d});queue+=1
    assert queue==queued
   terminal=sorted((e for group in pending.values() for e in group),key=lambda e:(e['delivery_tick'],e['source_id'],e['target_id']));state=run['final_state'];assert terminal==state['events'] and num_spikes==state['global']['total_spikes'] and num_events==state['global']['total_events_processed'];assert all(n['spike_counter']==counts[n['neuron_id']] and (n['neuron_id'] not in last or n['last_spike_tick']==last[n['neuron_id']]) for n in state['neurons']);tot+=1000;spikes+=num_spikes;events+=num_events
  rows.append({'seed':seed,'raw_sha256':hashes[name],'identical_complete_record':True,'native_ticks':2000,'ordered_spike_ticks_equal':1000,'end_state_digest':a['final_digest']})
 assert tot==40000==rev['native_returns'] and len(rows)==20==rev['primary_pairs_passed'];result['results']['V83']={'original_archive_sha256':zipsha,'archive_member_hashes_verified':len(hashes),'source_review_sha256':hashes['review-v83.json'],'source_plan_sha256':hashes['protocol-v83-CPU-PAR-candidate.json'],'pairs':20,'native_ticks':tot,'spike_entries':spikes,'delivered_events':events,'rows':rows,'scope':'Imported historical same-process independent-build A/B CPU self-parity only; initial state represented by digest; no CUDA, cross-process, learning or independent human review.'}
(q/'V76-V83-RQ-RAW-RECOUNT-20270102.json').open('x',encoding='utf-8').write(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print({k:{x:y for x,y in v.items() if x in ('arms','native_returns','contrasts','pairs','native_ticks','spike_entries','delivered_events')} for k,v in result['results'].items()})
