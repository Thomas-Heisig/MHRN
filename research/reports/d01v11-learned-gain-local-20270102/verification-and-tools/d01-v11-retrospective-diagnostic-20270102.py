import json,gzip,sys,pathlib,hashlib,collections
q=pathlib.Path(sys.argv[1]);r=q/'EXP-LOCAL-D01V11-LEARNED-GAIN-20270102';ind=q/'D01V11-RAW-RECOUNT-20270102.json';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();d=json.loads(ind.read_bytes());assert sha(ind)=='f4f32693d7ce5500e73ba572cf4ef95e38bb6346426324ed2360257bf48c95a8'
results=[]
for seed in (43501,43502):
 p=r/'arms'/f'{seed}.jsonl.gz';h=d['raw_sha256'];print('raw hash',seed,sha(p));records=[json.loads(line) for line in gzip.open(p,'rt')];idx={(x['arm'],x['split'],x['i']):x for x in records if x.get('phase')=='holdout'};fails=[]
 for (arm,split,i),x in idx.items():
  if arm not in ('learned','oracle') or x['outcome_reward']==1:continue
  y=idx['oracle' if arm=='learned' else 'learned',split,i];assert x['stimulus']==y['stimulus'];c=x['commitment'];other=y['commitment'];row={'arm':arm,'split':split,'i':i,'truth':[x['stimulus']['a'],x['stimulus']['b']],'target':x['target_after_commit'],'context':x['context'],'gain':x['gain'],'hidden_counts':c['hidden_counts'],'output_counts':c['output_counts'],'matched_policy_gain':y['gain'],'matched_policy_hidden_counts':other['hidden_counts'],'matched_policy_output_counts':other['output_counts'],'matched_reward':y['outcome_reward']};fails.append(row)
 counts=collections.Counter((x['arm'],x['split'],str(x['truth']),x['context'],x['gain'],x['matched_policy_gain'],str(x['hidden_counts']),str(x['output_counts']),x['matched_reward']) for x in fails);print(seed,'failure rows & observed conditions:',counts)
 results.append({'seed':seed,'raw_sha256':sha(p),'failures':fails,'policy_table':next(x['tables'] for x in d['tables'] if x['seed']==seed)})
out={'classification':'RETROSPECTIVE_READ_ONLY_DIAGNOSTIC_NOT_CAUSAL_PROOF_NOT_EVID','source_recount_sha256':sha(ind),'seed_diagnostics':results,'scope':'Identify exact observed missing output by truth, context, selected gain and matched oracle. No rerun, no retrospective result exclusion or causal attribution.'};p=q/'D01V11-RETROSPECTIVE-FAILURE-DIAGNOSTIC-20270102.json';p.open('x',encoding='utf-8').write(json.dumps(out,indent=2)+'\n');print('diagnostic SHA',sha(p))
