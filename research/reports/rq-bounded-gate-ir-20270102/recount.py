from pathlib import Path
import hashlib,json,sys,struct,math
r=Path(sys.argv[1]);q=Path(sys.argv[2]);reports=r/'research/reports';sha=lambda b:hashlib.sha256(b).hexdigest();j=lambda p:json.loads(p.read_bytes()); refs={}; result=[]
def check(p,h):assert p.is_file() and sha(p.read_bytes())==h,(p,h);return h
def ref(p):refs[p.relative_to(r).as_posix()]=sha(p.read_bytes())
def flat(x):
 if isinstance(x,list):
  for y in x:yield from flat(y)
 else:yield x
s=reports/'c03-scalar-gate-20270101';m=j(s/'manifest.json');assert m['status']=='PASS' and m['DATA'] is False and m['EVID'] is False;assert m['launches']==1000
for n,h in m['files'].items():check(s/n,h)
c=j(s/'cpu_reference.json');g=j(s/'gpu_outputs.json');assert len(c)==len(g)==1000
for i,(a,b) in enumerate(zip(c,g,strict=True)):
 assert b['case']==i and a['bits']==b['gpu_bits']==b['cpu_bits'] and b['equal'] is True and struct.pack('>d',a['value']).hex()==a['bits'] and struct.pack('>d',b['gpu']).hex()==b['gpu_bits']
ref(s/'manifest.json');ref(s/'TECHNICAL-RECOUNT.json');
base=reports/'c03-scalar-graphs-20270101';n2=reports/'c03-n2-and-focused-cluster-20270101';dirs=[base/'c03-graphs-0760de88'/g for g in ('base-44','learning-149','threshold-181')]+[n2/'c03-n2-3e0edff8'/'n2-active-14',n2/'c03-focused-110-1ceba4d7'/'focused-cluster-110'];total=0
for d in dirs:
 m=j(d/'manifest.json');assert m['status']=='PASS' and m['classification']=='Engineering Verification' and m['DATA'] is False and m['EVID'] is False and m['runs']==100 and m['ticks_per_run']==12 and m['matching_runs']==100
 for n,h in m['artifact_sha256'].items():check(d/n,h)
 num=0
 for kind in ('bits','types'):
  a=j(d/f'cpu_trace_{kind}.json');b=j(d/f'gpu_trace_{kind}.json');assert a==b
  count=sum(1 for _ in flat(a));assert len(a)==100 and count==100*12*len(m['signals_order']);num=count
  del a,b
 assert j(d/'mismatches.json')==[]
 total+=num;ref(d/'manifest.json');result.append({'graph':m['graph'],'gates':m['gates'],'runs':m['runs'],'ticks_per_run':12,'numeric_and_type_values_each':num,'mismatches':0,'contract':m['contract']})
assert total==597600
ref(base/'TECHNICAL-RECOUNT.json');ref(n2/'TECHNICAL-RECOUNT.json');
out={'classification':'ENGINEERING_VERIFICATION_ONLY_NOT_DATA_OR_EVID','scalar_matches':1000,'scalar_mismatches':0,'graph_cases':result,'graph_runs':500,'graph_ticks':6000,'numeric_values_verified':total,'type_tags_verified':total,'original_manifest_and_recount_sha256':refs,'historical_failed_variants_preserved':True,'scope':'Physical RTX3060, fixed typed binary64 gate IR and exact tested graphs; only engineering reference parity. No full native recurrent network or RNG/restoration/learning semantics proof, no general CUDA determinism or scientific evidence.'};(q/'C03-RQ-RAW-RECOUNT-20270102.json').open('x',encoding='utf-8').write(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items() if k!='original_manifest_and_recount_sha256'})