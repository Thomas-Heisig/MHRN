import gzip,json,hashlib,collections,statistics,sys
from pathlib import Path
q=Path(sys.argv[1]); root=Path(sys.argv[2]); src=q/'EXP-LOCAL-D01V3-TOPOLOGY-20270102'; a=json.loads((src/'analysis.json').read_bytes())
rows=[]
for item in a['raw_files']:
 s=item['scores'][0]
 if s['condition']!='learn' or not ((s['task']=='AND' and s['variant']=='original/output_only') or (s['task']=='XOR' and s['variant'] in ('original/output_only','degree_matched/output_only','degree_matched/all'))):continue
 raw=src/item['path']; assert hashlib.sha256(raw.read_bytes()).hexdigest()==item['sha256']
 stats=collections.defaultdict(collections.Counter)
 with gzip.open(raw,'rt',encoding='utf-8') as fp:
  head=json.loads(next(fp))
  for line in fp:
   m=json.loads(line); c=m['commitment']; st=m['stimulus']; phase=m.get('split') or ('late_train' if m.get('epoch',0)>=60 else 'early_train')
   k=(phase,str(st['a'])+str(st['b'])); d=stats[k]; d['n']+=1
   d['hidden_spikes']+=sum(c['hidden_counts']); d['hidden_zero']+=not any(c['hidden_counts'])
   d['out0']+=c['output_counts'][0]; d['out1']+=c['output_counts'][1]
   d['output_silent']+=not any(c['output_counts']); d['abstention']+=c['action'] is None
   d['correct']+=c['action']==m['external_true_target_after_commit']; d['updates']+=m['native_reward_updates']
   for i,x in enumerate(c['hidden_counts']): d[f'hidden_{i}']+=x
 rows.append({'source':item['path'],'sha256':item['sha256'],'variant':s['variant'],'task':s['task'],'seed':s['seed'],'stats':[{'phase':k[0],'input':k[1],**v} for k,v in sorted(stats.items())]})
assert len(rows)==48
p=root/'research/reports/d01v3-diagnostic-posthoc-20270102'; p.mkdir()
(p/'.gitattributes').write_bytes(b'* -text\n** -text\n')
data={'classification':'EXPLORATORY_POSTHOC_EXISTING_DATA_NOT_NEW_EXPERIMENT_NOT_EVID','source_analysis_sha256':hashlib.sha256((src/'analysis.json').read_bytes()).hexdigest(),'source_arms':len(rows),'rows':rows}
(p/'DIAGNOSTIC.json').write_bytes((json.dumps(data,indent=2,sort_keys=True)+'\n').encode())
bad=next(x for x in rows if x['task']=='AND' and x['seed']==41308)
print('AND 41308',json.dumps([x for x in bad['stats'] if x['phase']=='A']))
for v in ('original/output_only','degree_matched/output_only','degree_matched/all'):
 subset=[x for r in rows if r['variant']==v and r['task']=='XOR' for x in r['stats'] if x['phase']=='A']
 print(v, {key:sum(x[key] for x in subset) for key in ('n','hidden_spikes','hidden_zero','output_silent','abstention','correct','out0','out1')})
