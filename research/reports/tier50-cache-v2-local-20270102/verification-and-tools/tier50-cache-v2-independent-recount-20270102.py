from pathlib import Path
import hashlib,json,math,statistics,sys
r=Path(sys.argv[1]); dest=Path(sys.argv[2]); sha=lambda b:hashlib.sha256(b).hexdigest(); j=lambda p:json.loads(p.read_bytes()); a=j(r/'analysis.json'); f=j(r/'frozen.json')
assert not (r/'invalid.json').exists() and a['evidence_promoted'] is False and a['all_six_parity_pairs'] is True
assert f['protocol_sha256']=='28246b743018b94c692fcad9e7cd130487b61a0a33ae897632c84a5c522ce490' and a['freeze_sha256']==sha((r/'frozen.json').read_bytes()) and a['source_commit']==f['verification']['commit']
assert sha((r/'seed-check.json').read_bytes())==f['seed_receipt']['sha256']
seeds=[42401,42402,42403]; sizes=[5000,10000]; modes=['off','on']; reps=[0,1]
checkpoints={'0','32','96','160','224','288'}
assert len(list((r/'parity').glob('*.json')))==6 and len(list((r/'arms').glob('*.jsonl')))==24
refs={}; index={(x['neurons'],x['seed'],x['repeat'],x['mode']):x for x in a['arms']}; assert len(index)==len(a['arms'])==24
assert set(index)=={(n,s,i,m) for n in sizes for s in seeds for i in reps for m in modes}
for n in sizes:
 for seed in seeds:
  x=j(r/'parity'/f'n{n}-s{seed}.json'); assert x['seed']==seed and x['neurons']==n and x['all_semantic_ticks_equal']==len(x['trace'])==288
  assert set(x['checkpoint_digests'])==checkpoints and all(v['off']==v['on'] and len(v['off'])==64 for v in x['checkpoint_digests'].values())
  assert all(t['tick']==i and t['semantic_sha256_off']==t['semantic_sha256_on'] and len(t['semantic_sha256_off'])==len(t['spike_id_sha256'])==64 for i,t in enumerate(x['trace']))
  refs[n,seed]=x

def dist(v):
 s=sorted(v);return {'mean_ns':statistics.mean(v),'p50_ns':statistics.median(v),'p95_ns':s[math.ceil(.95*len(s))-1],'p99_ns':s[math.ceil(.99*len(s))-1],'max_ns':s[-1],'misses':sum(x>20_000_000 for x in v),'ticks_per_second':len(v)*1e9/sum(v),'total_ns':sum(v)}
summaries={}; rows=[]
for (n,seed,i,mode), orig in sorted(index.items()):
 path=r/'arms'/f'n{n}-s{seed}-r{i}-{mode}.jsonl'; raw=path.read_bytes(); assert sha(raw)==orig['raw_sha256'] and len(raw)==orig['raw_bytes'] and path.name==orig['raw_name']
 h,*ticks,end=[json.loads(line) for line in raw.splitlines()]; assert h==orig['header'] and end==orig['footer'] and h['seed']==end['seed']==seed and h['neurons']==end['neurons']==n and h['synapses']==end['synapses']==4*n and h['repeat']==i and h['mode']==mode and end['ticks']==len(ticks)==288 and end['finite_state'] is True
 ref=refs[n,seed]; assert end['canonical_state_sha256']==ref['checkpoint_digests']['288'][mode]
 for k,(tick,expected) in enumerate(zip(ticks,ref['trace'],strict=True)):
  assert tick['tick']==expected['tick']==k and tick['spike_count']==expected['spike_count'] and tick['spike_id_sha256']==expected['spike_id_sha256'] and tick['events_processed']==expected['delivered_events'] and tick['queue_count']==expected['queued_events']
  assert tick['compute_ns']>0 and tick['wall_ns']>=tick['compute_ns'] and tick['rss_bytes']>0 and tick['kind']==('warmup' if k<32 else 'measured')
 assert sum(t['spike_count'] for t in ticks)==end['total_spikes'] and sum(t['events_processed'] for t in ticks)==end['total_events']
 t=ticks[32:]; c=dist([x['compute_ns'] for x in t]); w=dist([x['wall_ns'] for x in t]); span=end['measured_wall_span_ns']; assert span>=w['total_ns']
 s={'compute':c,'wall':w,'spikes':sum(x['spike_count'] for x in t),'events':sum(x['events_processed'] for x in t),'sampled_peak_rss_bytes':max(x['rss_bytes'] for x in t),'deadline_candidate':c['misses']==w['misses']==0 and w['ticks_per_second']>=50 and 256e9/span>=50,'actual_wall_span_ticks_per_second':256e9/span,'process_cpu_utilization_ratio':end['process_cpu_seconds']/(span/1e9)}
 assert s==orig['summary']; summaries[n,seed,i,mode]=(s,span); rows.append({'neurons':n,'seed':seed,'repeat':i,'mode':mode,'summary':s,'raw_sha256':sha(raw)})
results={}
for n in sizes:
 reductions=[]
 for seed in seeds:
  off=statistics.mean(summaries[n,seed,i,'off'][1] for i in reps); on=statistics.mean(summaries[n,seed,i,'on'][1] for i in reps); reductions.append(1-on/off)
 misses={m:sum(summaries[n,s,i,m][0]['wall']['misses'] for s in seeds for i in reps) for m in modes}; pass_all={m:all(summaries[n,s,i,m][0]['deadline_candidate'] for s in seeds for i in reps) for m in modes}
 results[str(n)]={'seed_relative_wall_reductions':reductions,'median_relative_wall_reduction':statistics.median(reductions),'misses':misses,'finite_deadline_candidate_all_six':pass_all}
z=results['5000']; criterion=z['median_relative_wall_reduction']>=0.1 and z['misses']['on']<=z['misses']['off']; assert results==a['results'] and criterion==a['predeclared_optimization_criterion_met'] and a['complete_arms']==24 and a['measured_ticks']==6144 and a['warmup_ticks']==768
out={'classification':'READ_ONLY_ENGINEERING_RECOUNT_NOT_EVID','source_commit':a['source_commit'],'freeze_sha256':a['freeze_sha256'],'analysis_sha256':sha((r/'analysis.json').read_bytes()),'parity_file_hashes':{p.name:sha(p.read_bytes()) for p in sorted((r/'parity').glob('*.json'))},'parity_pairs':6,'semantic_tick_digest_pairs_checked':1728,'full_state_digest_pairs_checked':36,'complete_arms':24,'measured_ticks':6144,'warmup_ticks':768,'results':results,'predeclared_optimization_criterion_met':criterion,'rows':rows,'evidence_promoted':False}
with dest.open('x',encoding='utf-8') as file:file.write(json.dumps(out,indent=2)+'\n')
print({k:v for k,v in out.items() if k not in ('rows','parity_file_hashes')})