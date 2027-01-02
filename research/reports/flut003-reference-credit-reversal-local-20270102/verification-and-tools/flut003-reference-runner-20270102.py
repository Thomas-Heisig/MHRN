"""One-use reference-model experiment, local only; no scientific evidence promotion."""
import argparse, copy, datetime, gzip, hashlib, json, pathlib, runpy, socket, subprocess, sys
from xml.etree import ElementTree as ET
import psutil
from src.playground.fuzzy_lut_hierarchy import FuzzyHierarchy
q=pathlib.Path(__file__).resolve().parent
P=runpy.run_path(str(q/'flut003-reference-plan-20270102.py'))
Q=P['Q'];SEEDS=P['SEEDS'];DELAYS=P['DELAYS'];ARMS=P['ARMS'];CENTERS=P['CENTERS']
sha=lambda b:hashlib.sha256(b).hexdigest()
dig=P['digest'];plan=P['protocol']()
def git(r,*a):return subprocess.check_output(['git','-C',str(r),*a])
def source(r):
    commit=git(r,'rev-parse','HEAD').decode().strip()
    assert commit==P['SOURCE_COMMIT'] and not git(r,'status','--porcelain').strip()
    names=['src/playground/fuzzy_lut_config.py','src/playground/fuzzy_lut_hierarchy.py']
    hs={x:sha((r/x).read_bytes()) for x in names}
    assert hs=={'src/playground/fuzzy_lut_config.py':'f043e88991d49b1e632fe87fe94b8fb7d5e34b9884b703907480756a86b037cb','src/playground/fuzzy_lut_hierarchy.py':'922e9dbce419c537c99cf4f6f083c5e263450b2121aee94aeda923ff97995aa4'}
    return {'commit':commit,'runtime_source_sha256':hs,'plan_file_sha256':sha((q/'flut003-reference-plan-20270102.py').read_bytes()),'runner_sha256':sha(pathlib.Path(__file__).read_bytes()),'recount_sha256':sha((q/'flut003-reference-independent-20270102.py').read_bytes())}
def fixture():
    m=FuzzyHierarchy(**P['config']('signed'))
    for i in range(6):m.observe_episode(i,((0 if i%2==0 else Q,),))
    assert m.promoted==(0,1)
    for i in range(6,9):
        assert m.observe_episode(i,((0,),(Q,)),ticks=(0,0))==(0,1)
        m.apply_feedback(i,Q,delay_ticks=1)
    assert m.promoted_coactivations==((0,1),)
    m.observe_episode(9,((0,),(Q,)),ticks=(0,0))
    m.apply_feedback(9,-Q,delay_ticks=1)
    assert m.coactivations[(0,1)].credit==0 and m.promoted_coactivations==((0,1),)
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
def snapshot(m):
    return {'lower':[[p.identifier,p.center[0],p.credit,len(p.episodes)] for p in m.prototypes.values()],
            'higher':[[list(k),n.identifier,n.credit,len(n.episodes),len(n.positive_episodes)] for k,n in m.coactivations.items()],
            'promoted':list(m.promoted),'promoted_bindings':[list(k) for k in m.promoted_coactivations]}
def run(r,packet,expect,out):
    assert socket.gethostname().casefold()=='thomas-pc' and sha(packet.read_bytes())==expect and not out.exists()
    frozen=json.loads(packet.read_bytes());assert frozen['protocol']==plan and frozen['protocol_sha256']==dig(plan) and frozen['source']==source(r) and frozen['fixture_pass']
    assert psutil.virtual_memory().available>=plan['budget']['ram_reserve_bytes'] and psutil.disk_usage(str(out.parent)).free>=plan['budget']['disk_reserve_bytes']
    packet.with_suffix('.consumed.json').open('x',encoding='utf-8').write(json.dumps({'freeze_sha256':expect,'output':out.name})+'\n')
    out.mkdir();(out/'frozen.json').write_bytes(packet.read_bytes());(out/'progress').mkdir();raw=out/'raw.jsonl.gz';rows=cells=0
    try:
        with gzip.open(raw,'wt',encoding='utf-8') as f:
            def write(v):f.write(json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
            for seed in SEEDS:
                data=P['data'](seed)
                for delay in DELAYS:
                    for arm in ARMS:
                        m=FuzzyHierarchy(**P['config'](arm));ep=0
                        write({'type':'header','seed':seed,'delay':delay,'arm':arm,'config':m.effective_config()})
                        def observe(indices,reward=None):
                            nonlocal ep,rows
                            assigned=m.observe_episode(ep,tuple((CENTERS[i],) for i in indices),ticks=(0,)*len(indices))
                            assert assigned is not None and not m.pending
                            if reward is not None:
                                if arm=='intrinsic-proxy':m.apply_intrinsic_error(ep,max(0,reward),max(0,-reward),delay_ticks=delay)
                                else:m.apply_feedback(ep,reward,delay_ticks=delay)
                            write({'type':'episode','ep':ep,'indices':list(indices),'assigned':list(assigned),'eligibility':list(m.eligibility[ep][1]),'coeligibility':list(m.coactivation_eligibility[ep]),'reward':reward,'actual_feedback':list(m.feedback[ep]) if ep in m.feedback else None,'state':snapshot(m)})
                            ep+=1;rows+=1
                        for i in data['singleton']:observe([i])
                        for phase in data['phases']:
                            for i,pair in enumerate(phase['pairs']):
                                reward=phase['rewards'][i]
                                if arm=='no-feedback':reward=None
                                elif arm=='positive-only':reward=max(0,reward)
                                elif arm=='shuffled':reward=phase['shuffled'][i]
                                observe(pair,reward)
                            write({'type':'phase','ep':ep,'state':snapshot(m)})
                        assert ep==152 and len(m.raw_episodes)==152 and m.raw_count==280 and not m.pending
                        cells+=1;(out/'progress'/f'{cells:03}.json').write_text(json.dumps({'cells':cells,'total':504,'rows':rows}),encoding='utf-8')
            assert rows==76608 and cells==504
        report={'classification':'LOCAL_CPU_REFERENCE_DATA_NOT_SNN_NOT_EVID','source_commit':P['SOURCE_COMMIT'],'freeze_sha256':expect,'raw_sha256':sha(raw.read_bytes()),'rows':rows,'cells':cells,'evidence_promoted':False}
        (out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(report)
    except BaseException as e:
        (out/'invalid.json').write_text(json.dumps({'reason':repr(e),'rows':rows,'cells':cells,'evidence_promoted':False}),encoding='utf-8');raise
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('mode',choices=('freeze','run'));a.add_argument('repo',type=pathlib.Path);a.add_argument('packet',type=pathlib.Path);a.add_argument('arg');a.add_argument('output',nargs='?',type=pathlib.Path);x=a.parse_args()
    if x.mode=='freeze':freeze(x.repo,x.packet,pathlib.Path(x.arg))
    else:run(x.repo,x.packet,x.arg,x.output)
