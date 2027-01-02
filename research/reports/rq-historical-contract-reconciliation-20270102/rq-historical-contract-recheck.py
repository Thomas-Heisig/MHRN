import pathlib, json, hashlib, subprocess, gzip, sys
root=pathlib.Path(sys.argv[1]); q=pathlib.Path(sys.argv[2])
def sha(b):return hashlib.sha256(b).hexdigest()
def get(rel):
 p=root/rel
 assert p.resolve().is_relative_to(root.resolve()) and not p.is_symlink() and p.is_file(),str(p)
 return p.read_bytes()
def git_show(commit,path):return subprocess.check_output(['git','-C',str(root),'show',f'{commit}:{path}'])
def audit_record(rec):
 id=rec['experiment_id']; base=f'research/experiments/{id}/'; mb=get(base+'manifest.json'); m=json.loads(mb)
 assert sha(mb)==rec['manifest_sha256']
 expected=m['provenance_digests']['data']; commit=m['git']['commit']
 row={'experiment_id':id,'source_commit':commit,'manifest_sha256':sha(mb),'expected_data_sha256':expected,'status':'unresolved'}
 try:
  if rec['aggregate_status']=='aggregate_not_resolved':
   assert m['software']['os'].startswith('Windows')
   src=git_show(commit,'src/research/data_v2.py')
   wf=git_show(commit,'src/dashboard/experiment_workflow.py')
   assert b'path.write_text(' in src and b'ai_packet_path.write_bytes(packet_bytes + b"\\n")' in src and b'data_digest=_sha256_files(' in wf
   crlf={'DATA/runs_compact.json','DATA/runs_index.json','analysis/ai_packet_digest.json'}
   files={}
   for f in rec['files']:
    rel=f['path']; raw=get(base+rel); assert sha(raw)==f['sha256']
    files[rel]=raw.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n') if rel in crlf else raw
   packet=json.loads(files['analysis/ai_packet.json']); digest=json.loads(files['analysis/ai_packet_digest.json'])
   assert sha(files['DATA/runs_index.json'])==packet['raw_index']['sha256']==digest['raw_index_sha256']
   assert sha(files['analysis/ai_packet.json'])==digest['sha256'] and len(files['analysis/ai_packet.json'])==digest['size_bytes']
   index=json.loads(files['DATA/runs_index.json'])
   assert len(index['runs'])==index['run_count']
   for entry in index['runs']:
    data=files[entry['path']]
    assert sha(data)==entry['sha256'] and len(data)==entry['size_bytes'] and len(gzip.decompress(data))==entry['uncompressed_bytes']
   h=hashlib.sha256()
   for n,b in sorted(files.items()): h.update(n.encode()+b'\0'+b+b'\0')
   row.update(contract='historical Windows text writer CRLF reconstructed in memory only, binary JSON packet and gzip unchanged',historical_writer_sha256=sha(src),historical_workflow_sha256=sha(wf),computed_data_sha256=h.hexdigest(),raw_index_entries_verified=len(index['runs']),current_files_unchanged=True, reconstructed_text_files=[{'path':x,'current_sha256':sha(get(base+x)),'reconstructed_sha256':sha(files[x])} for x in sorted(crlf)])
   assert h.hexdigest()==expected,'aggregate mismatch after writer-based CRLF reconstruction'
  elif id.startswith('EXP-LOCAL-EMB1000-'):
   src=git_show(commit,'scripts/empirical_campaign.py')
   assert b'data_digest=sha(raw)' in src and b'stream.write(raw)' in src
   raw=get(base+'runs.json.gz'); data=gzip.decompress(raw); receipt=json.loads(get(base+'receipt.json')); payload=json.loads(data)
   assert sha(data)==expected==receipt['uncompressed_data_sha256'] and sha(raw)==receipt['compressed_data_sha256']
   assert len(payload['runs'])==receipt['run_count']==m['results']['run_count']
   assert payload['status']=='completed' and receipt['status']=='completed'
   row.update(contract='historical empirical campaign uncompressed JSON byte digest',historical_writer_sha256=sha(src),computed_data_sha256=sha(data),compressed_sha256=sha(raw),run_count=len(payload['runs']),current_files_unchanged=True)
  elif id=='EXP-LOCAL-EVAL003-V2-20270101':
   src=git_show(commit,'src/research/eval003_precision_workflow.py')
   assert b'data_sha = file_digest(data / "raw_index.json")' in src and b'data_digest=data_sha' in src
   idx=get(base+'DATA/raw_index.json'); a=json.loads(idx)
   assert sha(idx)==expected and a['experiment_id']==id
   for key in ('raw_files','generated_code_files'):
    assert all(sha(get(base+p))==digest for p,digest in a[key].items())
   assert sha(get(base+'analysis/statistics.json'))==a['analysis_sha256']
   row.update(contract='historical EVAL003 index byte hash plus all raw/code/statistics hashes',historical_writer_sha256=sha(src),computed_data_sha256=sha(idx),raw_files_verified=len(a['raw_files']),generated_code_files_verified=len(a['generated_code_files']),current_files_unchanged=True)
  else:return None
  row['status']='verified_exact_contract'
 except Exception as e:row['reason']=str(e) or type(e).__name__
 return row
prior='research/reports/rq-aggregate-data-provenance-20270102/AGGREGATE-RECHECK.json'
inp=get(prior)
rows=[r for rec in json.loads(inp)['records'] if (r:=audit_record(rec)) is not None] if False else []
for rec in json.loads(inp)['records']:
 if rec['aggregate_status']=='aggregate_not_resolved' or rec['experiment_id'].startswith('EXP-LOCAL-EMB1000-') or rec['experiment_id']=='EXP-LOCAL-EVAL003-V2-20270101':
  rows.append(audit_record(rec))
out={'schema_version':1,'kind':'HISTORICAL_CONTRACT_RECONCILIATION_NO_NEW_MEASUREMENT_NO_EVID','source_prior_sha256':sha(inp),'scientific_evidence':False,'automatic_evid_promotion':False,'records':rows}
f=q/'rq-historical-contract-recheck-20270102.json'; assert not f.exists(); f.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for x in rows:print(x['experiment_id'],x['status'],x.get('reason',''),x.get('run_count',''),x.get('raw_files_verified',''))
print('verified',sum(x['status']=='verified_exact_contract' for x in rows),'of',len(rows),'sha',sha(f.read_bytes()))


