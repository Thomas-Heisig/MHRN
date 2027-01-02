import sys,pathlib,json,gzip,hashlib,collections,statistics
q=pathlib.Path(sys.argv[1]);r=q/'EXP-LOCAL-D01V4C2-LEARNING-20270102';a=json.loads((r/'analysis.json').read_bytes());sha=lambda b:hashlib.sha256(b).hexdigest();arms={}
for variant in ('original','partial-1'):
 e=next(x for x in a['raw_files'] if x['scores'][0]['variant']==variant and x['scores'][0]['seed']==41801 and x['scores'][0]['condition']=='learn');p=r/e['path'];assert sha(p.read_bytes())==e['sha256'];train=collections.defaultdict(collections.Counter);probes={};updates=collections.Counter();snap={}
 with gzip.open(p,'rt',encoding='utf-8')as f:
  h=json.loads(f.readline());w=h['initial_state']['weights'][:];initial=w[:]
  for line in f:
   x=json.loads(line);stim=x['stimulus'];truth=f"{stim['a']}{stim['b']}";commit=x['commitment']
   if x['phase']=='train':
    for i,old,new in x['weight_deltas']:
     assert w[i]==old;w[i]=new
     if i>=200:updates[truth]+=1
    epoch=x['epoch'];key=(truth,'all' if epoch<140 else 'last20');train[truth,'all_epochs'][str(commit['action'])]+=1;train[key][str(commit['action'])]+=1
    if x['episode'] in (319,639):snap[str(x['episode']+1)]=w[:]
   else:
    probes[x['split'],x['index']]={'truth':truth,'stimulus':stim,'hidden_counts':commit['hidden_counts'],'hidden_trace':[[n for n in tick if int(n)&255==1]for tick in commit['spikes']],'output_counts':commit['output_counts'],'correct':x['correct']}
 def summary(weights):
  return {str(g):{str(rail):{'sum':sum(weights[128+g*24+cell*6+rail*3+o]for cell in range(4)for o in range(3)),'min':min(weights[128+g*24+cell*6+rail*3+o]for cell in range(4)for o in range(3)),'max':max(weights[128+g*24+cell*6+rail*3+o]for cell in range(4)for o in range(3))}for rail in (0,1)}for g in range(4)}
 arms[variant]={'sha256':e['sha256'],'hidden_wiring':h['hidden_wiring'],'weight_summaries':{'initial':summary(initial),'epoch80':summary(snap['320']),'epoch160':summary(snap['640'])},'group11_weight_updates_by_truth':dict(updates),'train_actions_by_truth':{'/'.join(k):dict(v)for k,v in train.items()},'probes':probes}
orig=arms['original'];part=arms['partial-1'];matched=[]
for k,x in orig['probes'].items():
 y=part['probes'][k];assert x['stimulus']==y['stimulus'];matched.append({'split':k[0],'index':k[1],'truth':x['truth'],'hidden_counts_equal':x['hidden_counts']==y['hidden_counts'],'hidden_trace_equal':x['hidden_trace']==y['hidden_trace'],'original_output':x['output_counts'],'partial_output':y['output_counts'],'original_correct':x['correct'],'partial_correct':y['correct']})
for a in arms.values():del a['probes']
summary={t:{'n':sum(x['truth']==t for x in matched),'hidden_counts_equal':sum(x['truth']==t and x['hidden_counts_equal']for x in matched),'hidden_trace_equal':sum(x['truth']==t and x['hidden_trace_equal']for x in matched),'both_correct':sum(x['truth']==t and x['original_correct'] and x['partial_correct']for x in matched)}for t in ('00','01','10','11')};result={'classification':'POSTHOC_DIAGNOSTIC_NOT_CONFIRMATORY_NOT_EVID','seed':41801,'scope':'Same saved paired traces and weights, no counterfactual execution or causal claim. Output voltage/current is not present directly (only trace hashes).','arms':arms,'matched_holdouts':matched,'summary':summary};target=q/'D01V4C2-SEED41801-POSTHOC-DIAGNOSTIC.json';target.open('xb').write((json.dumps(result,indent=2,sort_keys=True)+'\n').encode());print('paired',summary);print('group11 original',orig['weight_summaries']['epoch160']['3'],'partial',part['weight_summaries']['epoch160']['3']);print('training group11 update counts',orig['group11_weight_updates_by_truth'],part['group11_weight_updates_by_truth']);print('SHA',sha(target.read_bytes()))