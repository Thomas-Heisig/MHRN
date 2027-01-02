import pathlib,sys,gzip,json,collections,hashlib
q=pathlib.Path(sys.argv[1]);r=q/'EXP-LOCAL-D01V9-OBSERVED-SPIKE-BUFFER-20270102';recpath=q/'D01V9-RAW-RECOUNT-20270102.json';rec=json.loads(recpath.read_bytes());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(recpath)=='ddd1462b9174f5c49445935c2f518fef73174df8cfd4ff33adf91cea7f18476c'
p=r/'arms/partial-1-43108-matched.jsonl.gz';assert sha(p)==rec['raw_sha256'][p.name]
rows=collections.defaultdict(list);train=collections.defaultdict(list)
with gzip.open(p,'rt',encoding='utf-8')as f:
 h=json.loads(next(f))
 for line in f:
  x=json.loads(line)
  if x['phase']=='footer':break
  a=x['stimulus']['a'];b=x['stimulus']['b'];c=x['commitment'];row={'label':a^b,'action':c['action'],'hidden':sum(c['hidden_counts']),'output':sum(c['output_counts']),'hidden_groups':c['hidden_counts'],'output_groups':c['output_counts']}
  if x['phase']=='train':train[(a,b)].append(row)
  elif x['phase']=='holdout':rows[(x['split'],a,b)].append(row)
out=[]
for (split,a,b),rs in sorted(rows.items()):
 out.append({'split':split,'pair':[a,b],'n':len(rs),'correct':sum(x['action']==x['label']for x in rs),'silent':sum(x['output']==0 for x in rs),'hidden_silent':sum(x['hidden']==0 for x in rs),'hidden_patterns':dict(collections.Counter(str(x['hidden_groups'])for x in rs)),'output_patterns':dict(collections.Counter(str(x['output_groups'])for x in rs))})
res={'classification':'RETROSPECTIVE_SINGLE_FAILED_SEED_DESCRIPTIVE_NO_NEW_DATA_OR_EVID','source_recount_sha256':sha(recpath),'source_run_sha256':sha(p),'seed':43108,'scope':'Record actual failing truth row and first silent stage only, no causal intervention or claim','holdout_summary':out,'training_correct_by_pair':{str(k):sum(x['action']==x['label']for x in v) for k,v in train.items()}}
path=q/'D01V9-SEED43108-DESCRIPTIVE-20270102.json';path.open('x',encoding='utf-8').write(json.dumps(res,indent=2)+'\n');print(json.dumps(res,indent=1))
