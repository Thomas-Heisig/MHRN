import sys,pathlib,json,hashlib,collections,urllib.request,subprocess
r,q=map(pathlib.Path,sys.argv[1:]);sha=lambda x:hashlib.sha256(x).hexdigest();g=lambda *a:subprocess.check_output(['git','-C',str(r),*a]);assert not g('status','--porcelain').strip();head=g('rev-parse','HEAD').decode().strip();assert head=='90dd21098e131c12ab2092df0b554340b513fff2'
with urllib.request.urlopen('http://127.0.0.1:8767/api/experiment/workflow/catalog',timeout=30)as f:cat=json.load(f)
questions={x['id']:x for x in cat['questions'] if x['answer_state']=='unknown'};assert len(questions)==103
by=collections.defaultdict(list);errors=[];scanned=0
for p in sorted((r/'research/experiments').rglob('manifest.json')):
 if p.is_symlink():continue
 b=p.read_bytes();scanned+=1
 try:d=json.loads(b)
 except ValueError as e:errors.append({'path':p.relative_to(r).as_posix(),'error':str(e)});continue
 if not isinstance(d,dict):continue
 rq=d.get('research_questions',[]);rq=[rq]if isinstance(rq,str)else rq
 con=d.get('execution_contract',{});sem=d.get('execution_semantics',{});res=d.get('results',{});sim=d.get('simulation',{});valid=d.get('validity',{});git=d.get('git',{});data=d.get('artifacts',{});status=d.get('experiment_status');protocol=con.get('protocol',res.get('protocol',sim.get('protocol')));runner=con.get('resolved_runner',res.get('runner'));direct=sem.get('direct_test_of_hypothesis');kind=sem.get('kind');scope=sem.get('claim_scope');snn=sem.get('snn_involved');state='INCOMPLETE_OR_INVALID'
 if status=='completed' and valid.get('valid') is not False:
  if direct is False or runner=='run_boundary_audit' or kind=='boundary_audit':state='BOUNDARY_OR_METHOD_ONLY'
  elif protocol=='runtime_ticks_v1':state='GENERIC_RUNTIME_TICKS_NOT_TARGETED'
  elif direct is True:state='DIRECT_ASSERTED_NEEDS_RAW_RECOUNT'
  else:state='COMPLETED_UNCLASSIFIED_NEEDS_SCOPE_CHECK'
 item={'path':p.relative_to(r).as_posix(),'sha256':sha(b),'id':d.get('experiment_id'),'protocol':protocol,'runner':runner,'recorded_status':status,'validity':valid.get('valid'),'scope':scope,'kind':kind,'direct_declared':direct,'snn_declared':snn,'dirty_source':git.get('dirty'),'classification':state,'artifact_refs':{k:v for k,v in data.items() if k in ('data','data_index','raw_run_index','statistics')}}
 for x in rq:
  if x in questions:by[x].append(item)
rows=[]
for id,z in questions.items():
 ms=by[id];c=collections.Counter(x['classification']for x in ms);a='NO_TARGETED_COMPLETED_MANIFEST_FOUND'
 if c['DIRECT_ASSERTED_NEEDS_RAW_RECOUNT']:a='PRIORITIZE_DIRECT_CANDIDATE_RAW_RECOUNT'
 elif c['COMPLETED_UNCLASSIFIED_NEEDS_SCOPE_CHECK']:a='VERIFY_LEGACY_PROTOCOL_SCOPE_BEFORE_RECOUNT'
 elif c['BOUNDARY_OR_METHOD_ONLY']or c['GENERIC_RUNTIME_TICKS_NOT_TARGETED']:a='DESIGN_REAL_MEASUREMENT_NO_INFERENCE_FROM_AUDIT'
 if z['execution_status']=='BLOCKED_ADAPTER_AND_REVIEW_REQUIRED':a='ADAPTER_OR_REVIEW_REQUIRED'
 rows.append({'rq':id,'domain':z['domain'],'execution_status':z['execution_status'],'dashboard_progress':z['experiment_progress'],'dashboard_completed_manifest_count':z['completed_manifest_count'],'manifest_scope_counts':dict(c),'next_action':a,'exact_manifests':ms})
ret={'classification':'READ_ONLY_OPEN_RQ_MANIFEST_SCOPE_AUDIT_NOT_EVID','source_commit':head,'unknown_count':len(rows),'manifest_files_scanned':scanned,'parse_errors':errors,'next_action_counts':dict(collections.Counter(x['next_action']for x in rows)),'direct_candidate_rq':[x['rq']for x in rows if x['next_action']=='PRIORITIZE_DIRECT_CANDIDATE_RAW_RECOUNT'],'rows':rows,'evidence_promoted':False,'limitations':'Manifest declarations are not measurements. Exact hash references only. No scientific answer inferred; each raw source must be assessed separately. Dashboard counts may reflect shared/catalog records.'};out=q/'OPEN-RQ-MANIFEST-SCOPE-AUDIT-20270102.json';out.open('xb').write((json.dumps(ret,indent=2,ensure_ascii=False)+'\n').encode());print({k:v for k,v in ret.items()if k not in ('rows',)})
