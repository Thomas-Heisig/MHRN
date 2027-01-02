import pathlib,sys,json,hashlib,zipfile,collections
candidate,maintained,q=map(pathlib.Path,sys.argv[1:]);targets=set(range(42401,42404));seen=set();invalid=[];collisions=[];counts=collections.Counter();
def eligible(name):
 n=pathlib.PurePosixPath(name.replace("\\","/")).name.casefold();return n.endswith(".json") and (n in {"manifest.json","frozen.json","started.json","plan.json"} or "freeze" in n or "frozen" in n or "seed-collision-check" in n)
def walk(v,path=()):
 if isinstance(v,dict):
  for k,x in v.items():yield from walk(x,path+(str(k),))
 elif isinstance(v,list):
  for i,x in enumerate(v):yield from walk(x,path+(str(i),))
 elif type(v) is int and v in targets and any("seed" in k.casefold() for k in path):yield (v,"/".join(path))
def audit(b,name,origin):
 counts[origin]+=1;sha=hashlib.sha256(b).hexdigest()
 if sha in seen:return
 seen.add(sha)
 try: v=json.loads(b)
 except (ValueError,UnicodeError) as e:invalid.append({"path":name,"error":str(e)});return
 for seed,path in walk(v):collisions.append({"path":name,"seed":seed,"field":path})
for base,origin in ((candidate/'research','candidate'),(maintained/'research','maintained'),(maintained/'artifacts','local-artifacts'),(q,'QA')):
 if not base.exists():continue
 for f in base.rglob('*.json'):
  if f.is_file() and eligible(f.name) and not f.is_symlink():audit(f.read_bytes(),str(f),origin)
 for f in base.rglob('*.zip'):
  if not f.is_file() or f.is_symlink():continue
  with zipfile.ZipFile(f) as z:
   for info in z.infolist():
    if not info.is_dir() and eligible(info.filename):audit(z.read(info),str(f)+'!'+info.filename,origin)
result={"classification":"READ_ONLY_SEED_IDENTITY_CHECK_NOT_SCIENTIFIC_DATA","seeds":sorted(targets),"metadata_files_by_origin":dict(counts),"unique_parsed_metadata":len(seen),"invalid":invalid,"collisions":collisions,"scope":"Local maintained and candidate research, local artifacts, QA manifest/freeze/started/plan and seed-audit metadata and ZIP members; no original changes"};assert not invalid and not collisions and len(seen)>=589,result;target=q/'TIER50-CACHE-V2-CPU-SEED-COLLISION-CHECK.json';target.open('xb').write((json.dumps(result,indent=2)+'\n').encode());print(result)
