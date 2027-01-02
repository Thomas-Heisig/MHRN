"""Retrospective descriptive localization of V8 silence from immutable original traces."""
import sys,pathlib,json,gzip,hashlib,collections,statistics,math
q=pathlib.Path(sys.argv[1]);r=q/'EXP-LOCAL-D01V8-AVAILABILITY-NORMALIZATION-20270102';rr=q/'D01V8-RAW-RECOUNT-20270102.json';result=q/'D01V8-RETROSPECTIVE-SIGNAL-DIAGNOSTIC-20270102.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();j=lambda p:json.loads(p.read_bytes());assert not result.exists();rec=j(rr);assert rec['complete_arms']==96 and not rec['evidence_promoted'] and rec['analysis_sha256']==sha(r/'analysis.json')
rows=collections.defaultdict(list);by_seed=[];observed=0
for name,h in rec['raw_sha256'].items():
 p=r/'arms'/name;assert sha(p)==h
 with gzip.open(p,'rt',encoding='utf-8') as f:
  head=json.loads(next(f));inp=set(head['input_order']);hidden=set(head['hidden_order']);out=set(n for group in head['output_groups'] for n in group);assert len(inp)==len(hidden)==16 and len(out)==6
  local=collections.defaultdict(list)
  for line in f:
   x=json.loads(line)
   if x['phase']!='holdout':continue
   c=x['commitment'];ticks=[set(y) for y in c['spikes']];arr=x['native_arrays'];idx={n:i for i,n in enumerate(arr['neuron_ids'])}
   counts=[sum(len(t&g) for t in ticks) for g in (inp,hidden,out)];assert counts[1]==sum(c['hidden_counts']) and counts[2]==sum(c['output_counts'])
   # Values are observed extrema, not voltage threshold measurements or causal proof.
   hv=max(v[idx[n]] for v in arr['voltage'] for n in hidden);ov=max(v[idx[n]] for v in arr['voltage'] for n in out);assert math.isfinite(hv) and math.isfinite(ov)
   item={'input_spikes':counts[0],'hidden_spikes':counts[1],'output_spikes':counts[2],'hidden_vmax':hv,'output_vmax':ov,'first_silent_stage':'input' if counts[0]==0 else 'hidden' if counts[1]==0 else 'output' if counts[2]==0 else 'none'}
   rows[(head['variant'],head['arm'],x['split'])].append(item);local[x['split']].append(item);observed+=1
  assert set(local)=={'A','B','C'} and all(len(v)==48 for v in local.values())
  for split,xs in local.items():by_seed.append({'variant':head['variant'],'arm':head['arm'],'seed':head['seed'],'split':split,'trials':len(xs),'first_silent_stage':dict(collections.Counter(x['first_silent_stage'] for x in xs))})
assert observed==13824
summary=[]
for (v,a,s),rs in sorted(rows.items()):
 assert len(rs)==576
 summary.append({'variant':v,'arm':a,'split':s,'trials':len(rs),'mean_input_spikes':statistics.mean(x['input_spikes'] for x in rs),'mean_hidden_spikes':statistics.mean(x['hidden_spikes'] for x in rs),'mean_output_spikes':statistics.mean(x['output_spikes'] for x in rs),'mean_hidden_vmax':statistics.mean(x['hidden_vmax'] for x in rs),'mean_output_vmax':statistics.mean(x['output_vmax'] for x in rs),'first_silent_stage':dict(collections.Counter(x['first_silent_stage'] for x in rs))})
res={'classification':'RETROSPECTIVE_DESCRIPTIVE_DIAGNOSTIC_NO_NEW_RUN_OR_EVID','source_commit':rec['source_commit'],'source_recount_sha256':sha(rr),'holdout_episodes':observed,'summary':summary,'seed_strata':by_seed,'interpretation_limit':'Localization of observed silence in existing recordings, not a causal intervention, nor an independent replicate. No threshold change, exclusions or altered analysis.'}
result.open('x',encoding='utf-8').write(json.dumps(res,indent=2)+'\n');print(json.dumps(summary,indent=1))