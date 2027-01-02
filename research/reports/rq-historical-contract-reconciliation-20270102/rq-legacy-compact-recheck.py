import pathlib,json,hashlib,gzip,subprocess,sys
root=pathlib.Path(sys.argv[1]); q=pathlib.Path(sys.argv[2])
def sha(b):return hashlib.sha256(b).hexdigest()
def get(rel):
 p=root/rel
 assert p.resolve().is_relative_to(root.resolve()) and not p.is_symlink() and p.is_file(),str(p)
 return p.read_bytes()
def compact(v,n=16):
 if isinstance(v,dict):return {str(k):compact(x,n) for k,x in v.items()}
 if isinstance(v,list):
  if len(v)<=2*n:return [compact(x,n) for x in v]
  return {'_projection':'bounded_sequence','item_count':len(v),'head':[compact(x,n) for x in v[:n]],'tail':[compact(x,n) for x in v[-n:]]}
 return v
prior='research/reports/rq-aggregate-data-provenance-20270102/AGGREGATE-RECHECK.json'
inp=get(prior); rows=[]
for rec in json.loads(inp)['records']:
 if rec.get('reason')!='missing or unsafe artifact: DATA/runs.json':continue
 id=rec['experiment_id']; base=f'research/experiments/{id}/'; mb=get(base+'manifest.json'); m=json.loads(mb)
 assert sha(mb)==rec['manifest_sha256']
 commit=m['git']['commit']; expected=m['provenance_digests']['data']
 row={'experiment_id':id,'source_commit':commit,'manifest_sha256':sha(mb),'expected_data_sha256':expected,'status':'unresolved'}
 try:
  src=subprocess.check_output(['git','-C',str(root),'show',f'{commit}:src/research/data_v2.py'])
  wf=subprocess.check_output(['git','-C',str(root),'show',f'{commit}:src/dashboard/experiment_workflow.py'])
  assert b'SEQUENCE_PREVIEW_ITEMS = 16' in src and b'runs_path = data_dir / "runs.json"' in src and b'summary["_raw_artifact"] = raw_ref' in src and b'json.dumps(serialized_runs, indent=2, sort_keys=True, default=list) + "\\n"' in wf
  assert not (root/(base+'DATA/runs.json')).exists()
  windows=m['software']['os'].startswith('Windows')
  def text(b):return b.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n') if windows else b
  files={n:(text(get(base+n)) if n!='analysis/ai_packet.json' else get(base+n)) for n in ('DATA/runs_index.json','analysis/ai_packet_digest.json','analysis/ai_packet.json')}
  packet=json.loads(files['analysis/ai_packet.json']); digest=json.loads(files['analysis/ai_packet_digest.json'])
  assert sha(files['DATA/runs_index.json'])==packet['raw_index']['sha256']==digest['raw_index_sha256']
  assert sha(files['analysis/ai_packet.json'])==digest['sha256'] and len(files['analysis/ai_packet.json'])==digest['size_bytes']
  index=json.loads(files['DATA/runs_index.json']); summaries=[]
  assert len(index['runs'])==index['run_count']
  for i,entry in enumerate(index['runs']):
   assert i==entry['run_index']
   raw=get(base+entry['path']); data=gzip.decompress(raw)
   assert sha(raw)==entry['sha256'] and len(raw)==entry['size_bytes'] and len(data)==entry['uncompressed_bytes']
   run=json.loads(data); assert run['seed']==entry['seed'] and run['condition']==entry['condition']
   summary=compact(run); summary['_raw_artifact']={k:entry[k] for k in ('path','format','sha256','size_bytes','uncompressed_bytes')}
   summaries.append(summary); files[entry['path']]=raw
  assert compact(summaries,8)==packet['run_preview'],'compact preview mismatch'
  files['DATA/runs.json']=text((json.dumps(summaries,indent=2,sort_keys=True,default=list)+'\n').encode())
  h=hashlib.sha256()
  for name,data in sorted(files.items()):h.update(name.encode()+b'\0'+data+b'\0')
  row.update(contract='historical compact projection regenerated in memory from immutable gzip raw records in index order; original OS line endings, original workflow serialization',historical_writer_sha256=sha(src),historical_workflow_sha256=sha(wf),raw_index_records_verified=len(summaries),reconstructed_compact_sha256=sha(files['DATA/runs.json']),reconstructed_compact_bytes=len(files['DATA/runs.json']),computed_data_sha256=h.hexdigest(),original_files_unchanged=True)
  assert h.hexdigest()==expected,'aggregate mismatch'
  row['status']='verified_exact_contract'
 except Exception as e:row['reason']=str(e) or type(e).__name__
 rows.append(row); print(id,row['status'],row.get('reason',''),row.get('raw_index_records_verified',''))
out={'schema_version':1,'kind':'HISTORICAL_MISSING_COMPACT_PROJECTION_RECONCILIATION_NO_NEW_MEASUREMENT_NO_EVID','source_prior_sha256':sha(inp),'scientific_evidence':False,'automatic_evid_promotion':False,'records':rows}
f=q/'rq-legacy-compact-recheck-20270102.json'; assert not f.exists(); f.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('verified',sum(x['status']=='verified_exact_contract' for x in rows),'of',len(rows),'sha',sha(f.read_bytes()))


