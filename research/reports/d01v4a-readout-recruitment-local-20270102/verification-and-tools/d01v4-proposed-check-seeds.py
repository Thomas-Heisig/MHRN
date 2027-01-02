from pathlib import Path
import json,re,hashlib,sys,zipfile,collections
qa=Path(sys.argv[1]); candidate=Path(sys.argv[2]); active=Path('F:/MHRN'); wanted=set(range(41401,41413)); seen=set(); matches=[]; invalid=[]; count=0; origins=collections.Counter();
key_rx=re.compile(r'(?<!\d)414(?:0[1-9]|1[0-2])(?!\d)')
def walk(x,loc=''):
 if isinstance(x,dict):
  for k,v in x.items():
   if k.lower() in ('seed','seeds','seed_expression','default_seed_expression') or k.lower().endswith(('_seed','_seeds')):
    if isinstance(v,int) and not isinstance(v,bool) and v in wanted:yield (loc+'/'+k,v)
    elif isinstance(v,list):
     for i,z in enumerate(v):
      if isinstance(z,int) and not isinstance(z,bool) and z in wanted:yield (loc+'/'+k+f'/{i}',z)
    elif isinstance(v,str):
     for n in key_rx.findall(v):yield(loc+'/'+k,int(n))
   yield from walk(v,loc+'/'+k)
 elif isinstance(x,list):
  for i,v in enumerate(x):yield from walk(v,loc+f'/{i}')
def inspect(label,b,origin):
 global count
 digest=hashlib.sha256(b).hexdigest(); origins[origin]+=1
 if digest in seen:return
 seen.add(digest)
 try:a=json.loads(b)
 except Exception:invalid.append(label);return
 count+=1; hits=list(walk(a))
 if hits:matches.append({'source':label,'matches':hits,'sha256':digest})
for origin,root in [('candidate',candidate/'research'),('maintained',active/'research'),('local-artifacts',active/'artifacts'),('QA',qa)]:
 paths=set(root.rglob('manifest.json')); paths.update(root.rglob('*frozen*.json')); paths.update(root.rglob('*freeze*.json')); paths.update(root.rglob('started.json'))
 for p in sorted(paths):
  if p.is_symlink() or p.stat().st_size>64*1024**2:invalid.append(str(p));continue
  inspect(origin+':'+p.relative_to(root).as_posix(),p.read_bytes(),origin)
 if origin in ('candidate','maintained'):
  for z in (root/'reports').rglob('*.zip'):
   with zipfile.ZipFile(z) as archive:
    for member in archive.infolist():
     name=Path(member.filename).name.lower()
     if name=='manifest.json' or name=='started.json' or (name.endswith('.json') and ('frozen' in name or 'freeze' in name)):
      if member.file_size>64*1024**2:invalid.append(str(z)+':'+member.filename);continue
      inspect(origin+':'+z.relative_to(root).as_posix()+'!'+member.filename,archive.read(member),origin+'-zip')
result={'classification':'READ_ONLY_SEED_IDENTITY_CHECK_NOT_SCIENTIFIC_DATA','seeds':sorted(wanted),'metadata_files_by_origin':dict(origins),'unique_parsed_metadata':count,'invalid':invalid,'collisions':matches,'scope':'Local Research candidate and maintained research, local artifacts, QA manifest/freeze/started metadata and corresponding ZIP entries; no raw scientific result changes.'}
(qa/'D01V4-PROPOSED-SEED-COLLISION-CHECK.json').open('x',encoding='utf-8').write(json.dumps(result,indent=2)+'\n');print(json.dumps(result));assert not invalid and not matches