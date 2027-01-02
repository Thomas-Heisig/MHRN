"""One-use reference-model experiment, local only; no scientific evidence promotion."""
import argparse, copy, datetime, gzip, hashlib, json, pathlib, runpy, socket, subprocess, sys
from xml.etree import ElementTree as ET
import psutil
from src.playground.fuzzy_lut_hierarchy import FuzzyHierarchy
q=pathlib.Path(__file__).resolve().parent
P=runpy.run_path(str(q/'flut001-reference-plan-20270102.py'))
Q=P['Q'];SEEDS=P['SEEDS'];FUNCTIONS=P['FUNCTIONS'];ARMS=P['ARMS'];ANCHORS=P['ANCHORS']
sha=lambda b:hashlib.sha256(b).hexdigest()
dig=P['digest'];plan=P['protocol']()
def git(r,*a):return subprocess.check_output(['git','-C',str(r),*a])
def source(r):
    commit=git(r,'rev-parse','HEAD').decode().strip()
    assert commit==P['SOURCE_COMMIT'] and not git(r,'status','--porcelain').strip()
    names=['src/playground/fuzzy_lut_config.py','src/playground/fuzzy_lut_hierarchy.py']
    hs={x:sha((r/x).read_bytes()) for x in names}
    assert hs=={'src/playground/fuzzy_lut_config.py':'f043e88991d49b1e632fe87fe94b8fb7d5e34b9884b703907480756a86b037cb','src/playground/fuzzy_lut_hierarchy.py':'922e9dbce419c537c99cf4f6f083c5e263450b2121aee94aeda923ff97995aa4'}
    return {'commit':commit,'runtime_source_sha256':hs,'plan_file_sha256':sha((q/'flut001-reference-plan-20270102.py').read_bytes()),'runner_sha256':sha(pathlib.Path(__file__).read_bytes()),'recount_sha256':sha((q/'flut001-reference-independent-20270102.py').read_bytes())}
def fixture():
    # fixed engineering-only toy, no formal seeds or target functions
    m=FuzzyHierarchy(**plan['model'])
    for i,(x,y) in enumerate(((8192,0),(14336,Q))):m.observe_episode(i,((x,),),(y,))
    before=copy.deepcopy(m);v=m.recall((11264,));assert 0<v.value<Q and len(v.matched)==2 and m==before and len(m.prototypes)==2
    assert m.recall((0,)).value is None and m.recall((8192,)).value==0
    return True
def freeze(r,path,seed_receipt):
    assert socket.gethostname().casefold()=='thomas-pc' and fixture()
    audit=json.loads(seed_receipt.read_bytes());assert audit['seeds']==list(SEEDS) and not audit['collisions'] and not audit['invalid']
    archive=r/'research/reports/gate-local-verification-hom23-20270102/hom23-research-2f2430c2.junit.xml';b=archive.read_bytes();assert sha(b)=='a80392c83b68ba484ee4d2ccc148f41cf28f7efddf6cab16e077977e5d4271e0'
    nodes=[x for x in ET.fromstring(b).iter('testcase') if x.attrib['classname'] in ('tests.test_fuzzy_lut_hierarchy','tests.test_fuzzy_lut_config')]
    assert len(nodes)==16 and all(not any(x.find(k) is not None for k in ('failure','error','skipped')) for x in nodes)
    for n in ('tests/test_fuzzy_lut_hierarchy.py','tests/test_fuzzy_lut_config.py','src/playground/fuzzy_lut_hierarchy.py','src/playground/fuzzy_lut_config.py'):assert git(r,'show','2f2430c2:'+n)==git(r,'show','HEAD:'+n)
    data={'protocol':plan,'protocol_sha256':dig(plan),'source':source(r),'fixture_pass':True,'exact_prior_qa':{'path':archive.relative_to(r).as_posix(),'sha256':sha(b),'nodes':16},'seed_audit_sha256':sha(seed_receipt.read_bytes()),'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    path.open('x',encoding='utf-8').write(json.dumps(data,sort_keys=True,indent=2)+'\n');print(sha(path.read_bytes()))
def prediction(arm,m,anc,x):
    if arm in ('analog','guarded-analog'):
        if arm=='guarded-analog' and not ANCHORS[0]<=x<=ANCHORS[-1]:return None,[],None,None
        v=m.recall((x,));return v.value,list(v.matched),v.activation,v.confidence
    if not ANCHORS[0]<=x<=ANCHORS[-1]:return None,[],None,None
    if arm=='exact':return anc.get(x),[],None,None
    near=min(ANCHORS,key=lambda y:(abs(y-x),y))
    if arm=='nearest':return anc[near],[],None,None
    if arm=='binary':return (Q if anc[near]>=Q//2 else 0),[],None,None
    if arm=='linear':
        if x in anc:return anc[x],[],None,None
        l=max(a for a in ANCHORS if a<x);h=min(a for a in ANCHORS if a>x)
        return (anc[l]*(h-x)+anc[h]*(x-l))//(h-l),[],None,None
    raise ValueError(arm)
def run(r,packet,expect,out):
    assert socket.gethostname().casefold()=='thomas-pc' and sha(packet.read_bytes())==expect and not out.exists()
    frozen=json.loads(packet.read_bytes());assert frozen['protocol']==plan and frozen['protocol_sha256']==dig(plan) and frozen['source']==source(r) and frozen['fixture_pass']
    assert psutil.virtual_memory().available>=plan['budget']['ram_reserve_bytes'] and psutil.disk_usage(str(out.parent)).free>=plan['budget']['disk_reserve_bytes']
    used=packet.with_suffix('.consumed.json');used.open('x',encoding='utf-8').write(json.dumps({'freeze_sha256':expect,'output':out.name})+'\n')
    out.mkdir();(out/'frozen.json').write_bytes(packet.read_bytes());raw=out/'raw.jsonl.gz';rows=0
    try:
        with gzip.open(raw,'xt',encoding='utf-8') as f:
            def write(row):f.write(json.dumps(row,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
            for seed in SEEDS:
                for fn in FUNCTIONS:
                    m=FuzzyHierarchy(**plan['model'])
                    tr=P['train'](seed,fn);anc=dict(tr)
                    for i,(x,y) in enumerate(tr):m.observe_episode(i,((x,),),(y,))
                    assert len(m.archive)==len(m.prototypes)==9 and {p.center[0]:p.output for p in m.prototypes.values()}==anc
                    before=copy.deepcopy(m)
                    write({'phase':'train','seed':seed,'function':fn,'observations':tr,'prototypes':[{'id':p.identifier,'center':p.center[0],'output':p.output,'radius':p.radius,'support':p.support,'opposition':p.opposition} for p in m.prototypes.values()],'config':m.effective_config()})
                    for arm in ARMS:
                        for split,points in P['points'](seed).items():
                            for x in points:
                                value,matched,activation,confidence=prediction(arm,m,anc,x)
                                assert value is None or type(value) is int and 0<=value<=Q
                                write({'phase':'holdout','seed':seed,'function':fn,'arm':arm,'split':split,'x':x,'target':P['target'](seed,fn,x) if split=='inside' else None,'value':value,'matched':matched,'activation':activation,'confidence':confidence})
                                rows+=1
                    assert m==before
            assert rows==41472
        report={'classification':'LOCAL_CPU_REFERENCE_DATA_NOT_SNN_NOT_EVID','source_commit':P['SOURCE_COMMIT'],'freeze_sha256':expect,'raw_sha256':sha(raw.read_bytes()),'rows':rows,'blocks':36,'unchanged_after_holdout':True,'evidence_promoted':False}
        (out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(report)
    except BaseException as e:
        (out/'invalid.json').write_text(json.dumps({'reason':repr(e),'rows':rows,'evidence_promoted':False}),encoding='utf-8');raise
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('mode',choices=('freeze','run'));a.add_argument('repo',type=pathlib.Path);a.add_argument('packet',type=pathlib.Path);a.add_argument('arg');a.add_argument('output',nargs='?',type=pathlib.Path);x=a.parse_args()
    if x.mode=='freeze':freeze(x.repo,x.packet,pathlib.Path(x.arg))
    else:run(x.repo,x.packet,x.arg,x.output)
