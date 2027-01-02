import pathlib,runpy,hashlib,json
q=pathlib.Path(__file__).parent
r=runpy.run_path(str(q/'flut003-reference-runner-20270102.py'))
i=runpy.run_path(str(q/'flut003-reference-independent-20270102.py'))
assert r['fixture']()
for arm,cfg in r['plan']['configurations'].items():
    m=r['FuzzyHierarchy'](**cfg)
    assert all(m.effective_config()['settings'][k]==v for k,v in cfg.items())
for s in r['SEEDS']:
    assert r['dig'](r['P']['data'](s))==hashlib.sha256(i['canonical'](i['schedule'](s))).hexdigest()
# Separate non-formal schedule; no experimental seed or result inspected.
data=i['schedule'](17)
m=r['FuzzyHierarchy'](**r['P']['config']('signed'))
rows=[];ep=0
def obs(indices,reward=None):
    global ep
    ids=m.observe_episode(ep,tuple((r['CENTERS'][x],) for x in indices),ticks=(0,)*len(indices))
    if reward is not None:m.apply_feedback(ep,reward,delay_ticks=20)
    rows.append(dict(type='episode',ep=ep,indices=list(indices),assigned=list(ids),eligibility=list(m.eligibility[ep][1]),coeligibility=list(m.coactivation_eligibility[ep]),reward=reward,actual_feedback=list(m.feedback[ep]) if ep in m.feedback else None,state=r['snapshot'](m)))
    ep+=1
for x in data['singleton']:obs([x])
for p in data['phases']:
    for pair,reward in zip(p['pairs'],p['rewards']):obs(pair,reward)
    rows.append(dict(type='phase',ep=ep,state=r['snapshot'](m)))
assert len(rows)==154
i['reconstruct'](17,20,'signed',iter(rows),data)
print('Fixture, six configurations, 12 schedule hashes, independent non-formal sentinel all passed.')