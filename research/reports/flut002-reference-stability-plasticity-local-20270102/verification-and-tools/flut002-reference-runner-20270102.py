"""One-use reference-model experiment, local only; no scientific evidence promotion."""
import argparse, copy, datetime, gzip, hashlib, json, pathlib, runpy, socket, subprocess, sys
from xml.etree import ElementTree as ET
import psutil
from src.playground.fuzzy_lut_hierarchy import FuzzyHierarchy
q=pathlib.Path(__file__).resolve().parent
P=runpy.run_path(str(q/'flut002-reference-plan-20270102.py'))
Q=P['Q'];SEEDS=P['SEEDS'];MATRIX=P['MATRIX']
sha=lambda b:hashlib.sha256(b).hexdigest()
dig=P['digest'];plan=P['protocol']()
def git(r,*a):return subprocess.check_output(['git','-C',str(r),*a])
def source(r):
    commit=git(r,'rev-parse','HEAD').decode().strip()
    assert commit==P['SOURCE_COMMIT'] and not git(r,'status','--porcelain').strip()
    names=['src/playground/fuzzy_lut_config.py','src/playground/fuzzy_lut_hierarchy.py']
    hs={x:sha((r/x).read_bytes()) for x in names}
    assert hs=={'src/playground/fuzzy_lut_config.py':'f043e88991d49b1e632fe87fe94b8fb7d5e34b9884b703907480756a86b037cb','src/playground/fuzzy_lut_hierarchy.py':'922e9dbce419c537c99cf4f6f083c5e263450b2121aee94aeda923ff97995aa4'}
    return {'commit':commit,'runtime_source_sha256':hs,'plan_file_sha256':sha((q/'flut002-reference-plan-20270102.py').read_bytes()),'runner_sha256':sha(pathlib.Path(__file__).read_bytes()),'recount_sha256':sha((q/'flut002-reference-independent-20270102.py').read_bytes())}
def fixture():
    # fixed engineering-only toy; no formal data.
    m=FuzzyHierarchy(**P['config'](("manhattan","centroid","fixed",1)))
    m.observe_episode(0,((0,0),),(0,))
    m.observe_episode(1,((1000,1000),),(Q,))
    before=copy.deepcopy(m)
    assert m.recall((500,500)).value==Q//2 and m==before and len(m.prototypes)==1
    assert m.recall((Q,Q)).value is None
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
def proto(p):
    return {"id":p.identifier,"center":list(p.center),"radius":p.radius,"count":p.count,"sums":p.sums,"analog_count":p.analog_count,"analog_sum":p.analog_sum,"support":p.support,"opposition":p.opposition,"output":p.output}
def run(r,packet,expect,out):
    assert socket.gethostname().casefold()=="thomas-pc" and sha(packet.read_bytes())==expect and not out.exists()
    frozen=json.loads(packet.read_bytes());assert frozen["protocol"]==plan and frozen["protocol_sha256"]==dig(plan) and frozen["source"]==source(r) and frozen["fixture_pass"]
    assert psutil.virtual_memory().available>=plan["budget"]["ram_reserve_bytes"] and psutil.disk_usage(str(out.parent)).free>=plan["budget"]["disk_reserve_bytes"]
    used=packet.with_suffix(".consumed.json");used.open("x",encoding="utf-8").write(json.dumps({"freeze_sha256":expect,"output":out.name})+"\n")
    out.mkdir();(out/"frozen.json").write_bytes(packet.read_bytes());(out/"progress").mkdir();raw=out/"raw.jsonl.gz";rows=0;cells=0
    try:
        with gzip.open(raw,"xt",encoding="utf-8") as f:
            def write(row):f.write(json.dumps(row,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n")
            for seed in SEEDS:
                data=P["data"](seed)
                for cell in MATRIX:
                    cfg=P["config"](cell);m=FuzzyHierarchy(**cfg);ep=0
                    write({"phase":"header","seed":seed,"cell":cell,"config":m.effective_config()})
                    def train(which):
                        nonlocal ep,rows
                        for z,label,cluster in data[which]:
                            pre=m.recall(tuple(z));assigned=m.observe_episode(ep,(tuple(z),),(label,))
                            assert assigned is not None and not m.pending and len(m.archive)==ep+1
                            a=m.archive[-1];assert a.recalled==pre.value and a.prototype_id==assigned[0]
                            write({"phase":"train","stage":which,"episode":ep,"z":z,"label":label,"cluster":cluster,"recalled":pre.value,"outcome":a.outcome,"assigned":a.prototype_id,"prototype_after":proto(m.prototypes[a.prototype_id]),"category_count":len(m.prototypes)})
                            ep+=1;rows+=1
                    def holdout(stage,which):
                        nonlocal rows
                        before=copy.deepcopy(m)
                        for z,label,cluster in data[which]:
                            v=m.recall(tuple(z));write({"phase":"holdout","stage":stage,"z":z,"label":label,"cluster":cluster,"value":v.value,"matched":list(v.matched),"activation":v.activation,"confidence":v.confidence});rows+=1
                        assert before==m
                    train("train0");holdout("old-before","old");train("train1");holdout("old-after","old");holdout("new-after","new")
                    assert ep==192 and len(m.raw_episodes)==192 and not m.pending
                    write({"phase":"footer","prototypes":[proto(x) for x in m.prototypes.values()],"pending":len(m.pending),"raw_count":m.raw_count})
                    cells+=1;(out/"progress"/f"{cells:03}.json").write_text(json.dumps({"cells":cells,"total":288,"rows":rows,"seed":seed,"cell":cell}),encoding="utf-8")
            assert rows==138240 and cells==288
        report={"classification":"LOCAL_CPU_REFERENCE_DATA_NOT_SNN_NOT_EVID","source_commit":P["SOURCE_COMMIT"],"freeze_sha256":expect,"raw_sha256":sha(raw.read_bytes()),"rows":rows,"cells":cells,"unchanged_after_holdout":True,"evidence_promoted":False}
        (out/"receipt.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");print(report)
    except BaseException as e:
        (out/"invalid.json").write_text(json.dumps({"reason":repr(e),"rows":rows,"cells":cells,"evidence_promoted":False}),encoding="utf-8");raise
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('mode',choices=('freeze','run'));a.add_argument('repo',type=pathlib.Path);a.add_argument('packet',type=pathlib.Path);a.add_argument('arg');a.add_argument('output',nargs='?',type=pathlib.Path);x=a.parse_args()
    if x.mode=='freeze':freeze(x.repo,x.packet,pathlib.Path(x.arg))
    else:run(x.repo,x.packet,x.arg,x.output)
