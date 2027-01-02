"""Generate bounded local research atlas and original explanatory SVG figures.

Reads only project sources, does not execute experiments or promote evidence.
The input revision is the exact Research candidate before the editorial addition.
"""
from pathlib import Path
from collections import Counter
import hashlib, html, json, os, subprocess
import yaml
ROOT = Path(__file__).resolve().parents[4]
EDITION = Path(__file__).resolve().parents[1]
BASE = 'fa50649d1ada50506422ee806d699af91c2623fb'
HASHES = {}
def read(path):
    p=ROOT/path; b=p.read_bytes(); HASHES[path]=hashlib.sha256(b).hexdigest(); return b.decode('utf-8')
def link(path, label=None):
    return f'[{label or path}]({os.path.relpath(ROOT/path, EDITION).replace(os.sep,"/")})'
def safe(v):
    return str(v or 'nicht angegeben').replace('|','\\|').replace('\n',' ')
def rows(prefix):
    for p in sorted((ROOT/'research/registry').glob(prefix+'*.yaml')):
        rel=p.relative_to(ROOT).as_posix()
        for item in yaml.safe_load(read(rel)):
            if isinstance(item,dict): yield rel,item
def write(path, text):
    p=EDITION/path; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(text,encoding='utf-8',newline='\n')
qs=list(rows('questions')); hs=list(rows('hypotheses')); cs=list(rows('claims'))
qids=[q['id'] for _,q in qs]; assert len(qids)==len(set(qids))
assert len(qs)==160 and len(hs)==160
out=['# Aktueller Forschungs- und Ergebnisatlas – 2. Januar 2027','',f'Quellstand `{BASE}`. Redaktionelle Momentaufnahme der lokalen Research-Registry; kein Ersatz für die kanonische Registry und keine neue DATA/EVID. Die nachfolgenden Statusangaben werden unverändert aus den Quelldateien projiziert; offene, negative, zurückgezogene und ungültige Einträge bleiben sichtbar.','', '## Status und Umfang','',f'- Fragen: {len(qs)} – '+', '.join(f'{k}: {v}' for k,v in sorted(Counter(q.get('status','unknown') for _,q in qs).items())),f'- Hypothesen: {len(hs)} – '+', '.join(f'{k}: {v}' for k,v in sorted(Counter(q.get('status','unknown') for _,q in hs).items())),f'- Claims: {len(cs)} – '+', '.join(f'{k}: {v}' for k,v in sorted(Counter(q.get('status','unknown') for _,q in cs).items())), '', '## Kanonische EVID-Records und Rücknahme','', '| Kennung | Zugeordneter Claim / Experiment | Registrierter Ausgang | Review-/Geltungsgrenze |','|---|---|---|---|']
for p in sorted((ROOT/'research/registry/evidence').glob('EVID-*.json')):
    rel=p.relative_to(ROOT).as_posix(); x=json.loads(read(rel)); rv=x.get('verification',{}).get('human_review',{}); limit=x.get('limitations') or 'Keine explizite Limitation im Alt-Record; nicht als unabhängige Replikation werten.'
    review=f"Dokumentierter Human Review: {rv.get('decision')}" if rv.get('decision') else 'Kein expliziter Human Review im Record.'
    out.append(f"| {link(rel,x['evidence_id'])} | {safe(x.get('claim_id'))} / {safe(x.get('experiment_id'))} | {safe(x.get('status'))} | {safe(review+' '+limit)} |")
ret='research/registry/evidence/retired_ids.json'; rd=json.loads(read(ret));out+=['', 'Zurückgenommene Kennungen (nicht wiederverwenden): '+', '.join(x['evidence_id']+' – '+x['reason'] for x in rd['retired_evidence_ids'])+'; '+link(ret,'Rücknahmeregister')+'.', '', '## Alle Forschungsfragen mit ihren aktuellen Antworten','']
for rel,q in sorted(qs,key=lambda x:(x[1].get('domain',''),x[1]['id'])):
    a=q.get('answer') or {}; e=q.get('evidence') or []
    out += [f"### {q['id']} – {q.get('domain','')}",'',q.get('question',''),'',f"**Registerstatus:** `{q.get('status','unknown')}` · **Antwortkonfidenz:** `{a.get('confidence','none')}` · {link(rel,'Registry-Quelle')}.",'',f"**Antwort:** {a.get('current') or 'Noch keine quellengebundene Antwort registriert.'}",'',f"**Grenze:** {a.get('limitations') or 'Keine zusätzliche Begrenzung im aktuellen Antwortfeld registriert. Keine Aussage über nicht geprüfte Bedingungen.'}",'', 'Hypothesen: '+(', '.join(q.get('hypotheses') or []) or 'keine registrierte Zuordnung')+'. EVID-Verweise: '+(', '.join(link('research/registry/evidence/'+i+'.json',i) if (ROOT/'research/registry/evidence'/f'{i}.json').is_file() else i+' (nicht verfügbar)' for i in e) or 'keine')+'.','']
out += ['## Alle versionierten Experimentmanifeste','', 'Jede Zeile bezeichnet genau ein Manifest, nicht automatisch ein unabhängiges Experiment. Status und Gültigkeit werden wörtlich projiziert; ein abgeschlossener Audit oder ein technisch gültiger Lauf ist kein positiver wissenschaftlicher Befund. Pfad und SHA-256 werden für die technische Zuordnung erfasst.','', '| Manifest / ID | Frage(n) | Protokoll / Klasse | Status | valid / dirty | DATA-Hash (falls deklariert) |','|---|---|---|---|---|---|']
files=subprocess.check_output(['git','-C',str(ROOT),'ls-files','research/experiments'],text=True).splitlines(); manifests=[f for f in files if f.endswith('/manifest.json')]; status=Counter(); invalid=0
for rel in manifests:
    try: x=json.loads(read(rel))
    except (ValueError,OSError) as exc: out.append(f'| {link(rel)} | – | Manifest nicht lesbar | unbekannt | – | – |');continue
    if not isinstance(x,dict): continue
    contract=x.get('execution_contract') or {}; valid=(x.get('validity') or {}).get('valid'); dirty=(x.get('git') or {}).get('dirty'); st=x.get('experiment_status',x.get('status','unbekannt')); status[str(st)]+=1; invalid+=valid is False
    protocol=contract.get('protocol') or (x.get('results') or {}).get('protocol') or 'nicht klassifiziert'; rq=x.get('research_questions') or []
    digest=(x.get('provenance_digests') or {}).get('data')
    out.append(f"| {link(rel,safe(x.get('experiment_id') or Path(rel).parent.name))} | {safe(', '.join(rq) if isinstance(rq,list) else rq)} | {safe(protocol)} | {safe(st)} | {valid} / {dirty} | {safe(digest)} |")
out += ['', f'**Umfang:** {len(manifests)} versionierte Manifestpfade; lesbare Statuszählung {dict(status)}; explizit `valid=false`: {invalid}. Nicht enthalten: unversionierte lokale Laufdateien oder andere Manifestnamen. Keine Hochstufung.','']
write('RESULT_ATLAS_20270102.md','\n'.join(out).rstrip()+'\n')
# Measured figures: values transcribed from the exact source records and explicitly checked.
V12='research/reports/d01v12-readout-gain-local-20270102/TECHNICAL-SCIENTIFIC-REVIEW.md'; text=read(V12); assert 'learned-high | A | 576' in text and '1,728/1,728' in text
HOM='research/reports/hom003-native-recurrent-scaling-128-local-20270102/TECHNICAL-SCIENTIFIC-REVIEW.md'; text=read(HOM); assert all(v in text for v in ['2.432485','9.009452','5.920139'])
TOPO='research/registry/evidence/EVID-2026-19.json'; topo=json.loads(read(TOPO))['effect_size']['first_output_latency_censored_median_delta']
GATE='research/reports/rq-bounded-gate-ir-20270102/REPORT.md'; read(GATE); read('src/playground/signal_gate_graph.py')
GEN='research/reports/gen001-v2-local-winfix-20270101/TECHNICAL-SCIENTIFIC-REVIEW.md'; read(GEN)
A0='research/reports/a0-local-immutable-20270101/TECHNICAL-REVIEW.md';read(A0)
FLUT='research/reports/flut004-reversible-credit-local-20270102/TECHNICAL-SCIENTIFIC-REVIEW.md'; read(FLUT)
def svg(title,sub,body,w=900,h=520):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{html.escape(title)}</title><rect width="100%" height="100%" fill="#f7fafb"/><g font-family="Arial,sans-serif" fill="#16313b"><text x="28" y="38" font-size="24" font-weight="bold">{html.escape(title)}</text><text x="28" y="63" font-size="14">{html.escape(sub)}</text>{body}</g></svg>\n'
def txt(x,y,text,size=15,color='#16313b',weight='normal'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}">{html.escape(text)}</text>'
def bar_chart(name,title,sub,labels,values,maximum,unit,foot,negative=False):
    y=112; elems=[]
    for label,value in zip(labels,values):
        width=abs(value)/maximum*475; elems+=[txt(28,y+20,label), f'<rect x="300" y="{y}" width="{width:.3f}" height="30" rx="4" fill="{"#b36a31" if negative else "#187d83"}"/>',txt(310+width,y+21,f'{value:g} {unit}',15,weight='bold')]; y+=59
    elems.append(txt(28,y+24,foot,13)); write('figures/'+name,svg(title,sub,''.join(elems),900,max(340,y+48)))
bar_chart('20270102-homeostasis.svg','HOM003: mittlerer Zielfehler','128 native Neuronen · 12 Seeds · Ziel 20 Hz',['Closed-Live','Fixed-Off','Open-Yoked'],[2.432485,9.009452,5.920139],10,'Hz','Geringer ist besser. DATA, keine automatische EVID.')
bar_chart('20270102-topology-latency.svg','EVID-19: erste Ausgabelatenz','64 Neuronen / 246 Kanten · 20 Seeds · registrierte Kontraste',[k.replace('_to_',' → ') for k in topo],list(topo.values()),10,'Ticks','Balkenlänge = Betrag; Vorzeichen im Label. Kein Nachweis einer 5D-Überlegenheit.',True)
# Grouped split-specific bars, same denominator and independent labels.
elems=[]; colors=['#187d83','#5c78b4','#b36a31']; values={'learned-high':[576,576,576],'blind':[433,576,139],'shuffled':[144,384,425],'off':[576,576,0],'fixed-high':[0,0,576]}
for i,(label,vs) in enumerate(values.items()):
    y=122+i*68; elems.append(txt(28,y+18,label));
    for j,val in enumerate(vs):
        yy=y+j*19; elems.append(f'<rect x="170" y="{yy}" width="{val/576*550:.3f}" height="15" rx="2" fill="{colors[j]}"/>'); elems.append(txt(728,yy+12,str(val)+'/576',12))
for j,(label,c) in enumerate(zip(['A','B','C'],colors)):
    elems.append(f'<rect x="{170+j*125}" y="87" width="16" height="14" fill="{c}"/>'); elems.append(txt(194+j*125,99,'Split '+label,13))
elems.append(txt(28,492,'Native CPU-XOR; externe Rückmeldung und externe gelernte Gain-Auswahl. DATA, nicht EVID.',13));write('figures/20270102-v12-xor.svg',svg('V12: Holdout je Reizsplit','Beide Trainingsvarianten; je 12 Seeds, 576 Fälle pro Split',''.join(elems),900,520))
# Reference function-gate schematic; conceptual routing, not measured native hardware.
boxes=[(34,110,150,62,'Reiz / Spike','G_INDEX'),(220,110,150,62,'Synapsensumme','G_ADD · G_MUL'),(406,110,160,62,'Membranzustand','G_FMA · G_SEL'),(602,110,155,62,'Schwelle / Reset','G_CMP · G_SEL'),(602,265,155,62,'Ausgabe / Spike','Readout'),(406,265,160,62,'Zeit / Eligibility','Trace'),(220,265,150,62,'Plastizität','Credit ±'),(34,265,150,62,'Nächster Tick','G_BAR / Sync')]
body=['<defs><marker id="arr" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto"><path d="M0 0 L9 3 L0 6 Z" fill="#36717b"/></marker></defs>']
for x,y,w,h,t,u in boxes:body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="#e2f1f0" stroke="#36717b"/>');body.append(txt(x+10,y+25,t,14,weight='bold'));body.append(txt(x+10,y+45,u,12))
for x1,y1,x2,y2 in [(184,141,220,141),(370,141,406,141),(566,141,602,141),(680,172,680,265),(602,296,566,296),(406,296,370,296),(220,296,184,296)]:body.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="#36717b" stroke-width="2" fill="none" marker-end="url(#arr)"/>')
body.append('<path d="M109 265 L109 172" stroke="#36717b" stroke-width="2" fill="none" stroke-dasharray="6 4" marker-end="url(#arr)"/>');body.append(txt(34,373,'Signalpfad, Rückkopplung, Zustand und Lernregel sind getrennte Verträge.',15));body.append(txt(34,397,'Schematische Gate-IR-Referenz, keine vollständig nachgewiesene Hardware-/CUDA-Lernimplementierung.',13));write('figures/20270102-signal-gates.svg',svg('MHRN: funktionale Signalhierarchie','Erklärschema · Gate-Namen aus typisierter CPU-Referenz · Zustandsgrenze gestrichelt',''.join(body),900,430))
# Conceptual governance diagram: not a measured improvement in review accuracy.
METHOD='src/research/evidence_engine.py';read(METHOD)
b=['<defs><marker id="g" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto"><path d="M0 0 L9 3 L0 6 Z" fill="#36717b"/></marker></defs>']
for i,(t,u) in enumerate([('Technical reproducibility','same declared computation'),('Test adequacy','endpoint and controls'),('Provenance','source / seed / raw bytes'),('Scientific evidence','scoped human decision')]):
 x=38+i*215;b.append(f'<rect x="{x}" y="122" width="195" height="76" rx="8" fill="#e2f1f0" stroke="#36717b"/>');b.append(txt(x+8,151,t,13,weight='bold'));b.append(txt(x+8,176,u,12))
 if i<3:b.append(f'<path d="M{x+195} 160 L{x+215} 160" stroke="#36717b" stroke-width="2" marker-end="url(#g)"/>')
b.append(txt(38,245,'Each boundary is necessary for the declared scope; none proves the next level by itself.',15));b.append(txt(38,280,'Negative or invalid outcome → preserve original record, revise the prospective test, do not promote.',14));b.append(txt(38,320,'Design argument. The reduction of review errors requires a controlled reviewer study.',13));write('figures/20270102-evidence-flow.svg',svg('Four-level research separation','Explanatory method diagram · not a measured reduction in errors',''.join(b),900,360))
write('sources/result_atlas_20270102_sources.json',json.dumps({'source_revision':BASE,'classification':'editorial_projection_not_data_or_evidence','sources':HASHES,'manifest_count':len(manifests),'status_counts':dict(status),'explicit_invalid':invalid,'figures':{'20270102-homeostasis.svg':HOM,'20270102-topology-latency.svg':TOPO,'20270102-v12-xor.svg':V12,'20270102-signal-gates.svg':GATE,'20270102-evidence-flow.svg':METHOD}},ensure_ascii=False,indent=2)+'\n')
print('atlas:',len(qs),'questions;',len(manifests),'manifest paths;',len(HASHES),'source hashes')