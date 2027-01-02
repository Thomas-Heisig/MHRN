"""Independent data-only HOM001 recount. No native simulation or new measurement."""
import pathlib,sys,json,hashlib,gzip,math,itertools,statistics
q=pathlib.Path(sys.argv[1]);r=q/'EXP-LOCAL-HOM002-SYN-SCALING-128-20270102';sha=lambda b:hashlib.sha256(b).hexdigest();dig=lambda v:sha(json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode());j=lambda p:json.loads(p.read_bytes());assert not (r/'invalid.json').exists();f=j(r/'frozen.json');a=j(r/'analysis.json');plan=f['protocol'];assert f['protocol_sha256']==dig(plan)=='6a2b10ab97a48638566bc0826d357572ae08e4af53fbfb8c51430ead3ac34b3e' and sha((r/'frozen.json').read_bytes())==a['frozen_sha256'] and f['verification']['commit']==a['source_commit'];assert sha((r/'seed-check.json').read_bytes())==f['seed_receipt']['sha256']
S=plan['seeds'];C=plan['conditions'];schedules={x['seed']:x for x in plan['schedule']};assert S==list(range(42501,42513)) and len(schedules)==12 and C==['off_fixed','closed_live','open_yoked'];rows={(x['condition'],x['seed']):x for x in a['raw_files']};assert len(rows)==len(a['raw_files'])==36 and set(rows)==set(itertools.product(C,S));assert {x.name for x in (r/'arms').glob('*.jsonl.gz')}=={x['path'] for x in rows.values()};results={};windows=0;native=0;edges_checked=0;total_spikes=0
params=plan['scaling'];target=params['target_rate_hz'];window=params['window_ticks'];
def factor(n):
 return math.exp(min(math.log(params['factor_max']),max(math.log(params['factor_min']),params['learning_rate']*(target-1000*n/window)/target)))
for c in plan['execution_order']:
 for seed in S:
  item=rows[c,seed];schedule=schedules[seed];path=r/'arms'/item['path'];b=path.read_bytes();assert sha(b)==item['raw_sha256'] and len(b)==item['raw_bytes'];weights={(x[0],x[1]):x[2] for x in schedule['wiring']};assert len(weights)==384;counts=[0]*96;counts_phase=[[0]*96 for _ in range(3)];fs=[]
  with gzip.open(path,'rt',encoding='utf-8') as inp:
   header=json.loads(inp.readline());assert header['seed']==seed and header['condition']==c and header['wiring']==schedule['wiring'] and header['source_ids']==list(range(32)) and header['target_ids']==list(range(32,128));assert header['donor_seed']==(schedule['donor'] if c=='open_yoked' else None)
   for tick in range(1800):
    z=json.loads(inp.readline());assert z['kind']=='tick' and z['tick']==tick and z['pulse']==schedule['pulse_train'][tick] and len(set(z['spikes']))==len(z['spikes']) and all(type(i) is int and 0<=i<128 for i in z['spikes']);assert type(z['delivered']) is int and z['delivered']>=0 and type(z['queued']) is int and z['queued']>=0;native+=1;total_spikes+=len(z['spikes']);assert all(len(z[k])==128 and all(math.isfinite(x)for x in z[k])for k in ('voltage','adaptation'))
    for i in z['spikes']:
     if i>=32:
      counts[i-32]+=1
      if tick//100 in plan['measured_windows']:counts_phase[tick//600][i-32]+=1
    if (tick+1)%100==0:
     w=tick//100;row=json.loads(inp.readline());assert row['kind']=='window' and row['window']==w and row['counts']==counts and type(row['process_rss_bytes']) is int and row['process_rss_bytes']>0;fac=[factor(x) for x in counts] if c=='closed_live' else [1.0]*96 if c=='off_fixed' else results['closed_live',schedule['donor']]['factors'][w];assert row['factors']==fac;assert len(row['edges'])==384 and {(e[0],e[1]) for e in row['edges']}==set(weights)
     for pre,post,before,after,k in row['edges']:
      assert before==weights[pre,post] and k==fac[post-32];expected=before if k==1 else min(params['weight_max'],max(params['weight_min'],before*k));assert after==expected;weights[pre,post]=after;edges_checked+=1
     fs.append(fac);counts=[0]*96;windows+=1
   footer=json.loads(inp.readline());assert not inp.readline()
  rates=[[1000*x/300 for x in z]for z in counts_phase];error=statistics.mean(abs(x-target)for row in rates for x in row);computed={'seed':seed,'condition':c,'phase_counts':counts_phase,'rates':rates,'absolute_error_hz':error,'non_silence':all(sum(x)>0 for x in counts_phase),'factors':fs,'ticks':1800,'finite':True};assert footer=={'kind':'footer',**computed} and all(item[k]==v for k,v in computed.items());results[c,seed]=computed
live=[results['closed_live',s]['absolute_error_hz']for s in S];comparisons={}
for c in ('off_fixed','open_yoked'):
 v=[results[c,s]['absolute_error_hz']for s in S];delta=[a-b for a,b in zip(v,live)];obs=sum(delta);p=sum(sum(sign*x for sign,x in zip(signs,delta))>=obs-1e-12 for signs in itertools.product((-1,1),repeat=len(delta)))/4096;base=statistics.mean(v);comparisons[c]={'mean_live_error':statistics.mean(live),'mean_control_error':base,'mean_gain_hz':statistics.mean(delta),'relative_reduction':statistics.mean(delta)/base if base>0 else None,'p_one_sided_exact_signflip':p,'paired_seed_n':12}
previous=0.0
for rank,c in enumerate(sorted(comparisons,key=lambda x:comparisons[x]['p_one_sided_exact_signflip'])):
 previous=min(1.,max(previous,(2-rank)*comparisons[c]['p_one_sided_exact_signflip']));comparisons[c]['p_holm']=previous
nonsilence=all(results['closed_live',s]['non_silence'] for s in S);passed=nonsilence and all(isinstance(z['relative_reduction'],float) and z['relative_reduction']>=0.2 and z['p_holm']<=.05 for z in comparisons.values());assert comparisons==a['comparisons'] and nonsilence==a['non_silence_all_closed_seeds'] and passed==a['all_primary_requirements_met'] and a['complete_arms']==36 and a['native_ticks']==native==64800 and not a['evidence_promoted']
ret={'classification':'AI_TECHNICAL_DATA_RECOUNT_NOT_EVID','source_commit':a['source_commit'],'freeze_sha256':a['frozen_sha256'],'analysis_sha256':sha((r/'analysis.json').read_bytes()),'complete_arms':36,'native_ticks':native,'total_spikes':total_spikes,'windows':windows,'weight_rows':edges_checked,'all_primary_requirements_met':passed,'non_silence_all_closed_seeds':nonsilence,'comparisons':comparisons,'independent_raw_recount':True,'evidence_promoted':False};target=q/'HOM002-SYN-SCALING-128-RECOUNT-20270102.json';target.open('xb').write((json.dumps(ret,indent=2,sort_keys=True)+'\n').encode());print(ret)
