#!/usr/bin/env python3
"""Deterministic editor-only exports; no science runner, no registry mutation."""
from pathlib import Path
import hashlib, json, re, collections
import yaml
ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
OLD = ROOT/'research/publications/2026-09-17_recursive-epistemics_v1.8'
REG = ROOT/'research/registry'
BASE='f0079d0b3e961418904d574717f4a3dc7b87ebdb'

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p): return str(p.relative_to(ROOT))
def link(p, label=None): return f'[{label or p.name}](../../../{rel(p)})'
def dump(obj): return json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True)+'\n'
def load(p): return yaml.safe_load(p.read_text(encoding='utf-8'))
paths=sorted(set(REG.glob('questions*.yaml'))|set(REG.glob('hypotheses*.yaml'))|{REG/'claims.yaml',REG/'philosophical_questions_claims.yaml',REG/'directions.yaml',REG/'catalog_audit_allow_list.yaml',OLD/'sources/synthesis_claims.json'})
docs={rel(p):{'sha256':sha(p),'data':load(p)} for p in paths}
# Preserve historical design goals only; test fixtures and unrelated proposal allow-list categories are not research goals. The exact original source digest remains bound.
allow_path=rel(REG/'catalog_audit_allow_list.yaml')
docs[allow_path]['data']={'historical_only':docs[allow_path]['data']['historical_only']}
docs[allow_path]['projection_scope']='historical_only; separate unrelated categories remain in original source'
q=[];h=[];c=[];syn=[]
for p in paths:
    x=docs[rel(p)]['data']
    if p.name.startswith('questions'): q += [(p,v) for v in x]
    elif p.name.startswith('hypotheses'): h += [(p,v) for v in x]
    elif p.name=='claims.yaml': c += [(p,v) for v in x]
    elif p.name=='philosophical_questions_claims.yaml': q += [(p,v) for v in x['research_questions']]; c += [(p,v) for v in x['claims']]
    elif p.name=='synthesis_claims.json': syn += [(p,v) for v in x]
for seq in (q,h,c,syn):
    ids=[v['id'] for _,v in seq]; assert len(ids)==len(set(ids)),collections.Counter(ids)
qids={v['id'] for _,v in q}
assert all(v.get('research_question') in qids for _,v in h+c),[(v['id'],v.get('research_question')) for _,v in h+c if v.get('research_question') not in qids]
# Preserve original parsed field values including raw status. The file SHA binds exact original YAML bytes.
(OUT/'GOAL_INVENTORY.json').write_text(dump({'classification':'EDITORIAL_INVENTORY_NOT_SCIENTIFIC_DATA','baseline_commit':BASE,'scientific_evidence':False,'automatic_evidence_promotion':False,'counts':{'research_questions':len(q),'canonical_registry_questions':sum(p.name.startswith('questions') for p,_ in q),'dedicated_philosophical_questions':sum(p.name=='philosophical_questions_claims.yaml' for p,_ in q),'hypotheses':len(h),'registered_claims':len(c),'synthesis_claims':len(syn)},'source_documents':docs}),encoding='utf-8')
# Actual registered bindings only; distinguish direct runner from boundary audit and missing.
protocols=collections.defaultdict(list); preregs=collections.defaultdict(list)
for p in sorted((ROOT/'research/protocols').glob('*.json')):
    try: x=json.loads(p.read_text())
    except (ValueError,UnicodeDecodeError): continue
    for v in x.get('protocols',[]) if isinstance(x,dict) else []:
        if isinstance(v,dict) and v.get('research_question') in qids:
            protocols[v['research_question']].append((p,v))
for p in sorted((ROOT/'research/preregistrations').rglob('*.json')):
    try: x=json.loads(p.read_text())
    except (ValueError,UnicodeDecodeError): continue
    if not isinstance(x,dict): continue
    ids=x.get('research_questions',[])
    if not isinstance(ids,list): ids=[]
    ids=set(i for i in [*ids,x.get('research_question')] if isinstance(i,str) and i in qids)
    for id_ in ids: preregs[id_].append((p,x))
# JSON-only public registry had 9 philosophical questions without H; do not invent one.
# Proposed execution order by explicit, auditable prefix mapping, not canonical eleven-direction map.
GROUPS=[
(1,'Methodik, Replikation, Daten- und Provenienzgrundlage','Erst Mess- und Auswertungsautorität, Zustand, Quelle und Reproduktion sichern.',('DET','STORAGE','EVAL','SUITE','REPL','AIR','ETH','EPIST','META','EPI','PROFILE')),
(2,'Neuron, Zeit, Rekurrenz und dynamische Stabilität','Vor funktionalem Lernen stabile, interpretierbare CPU-Dynamik und zeitliche Semantik prüfen.',('SNN','PING','TEMP','TIME','REC','REG','HOM','LIFE','CPU-PAR')),
(3,'Lernen, Struktur und Gateway','Einzelne Lernregeln und kausale Wirkungen vor komplexer Integration; zusätzliche Gatterfrage ist ein gesonderter Vorschlag.',('STDP','LEARN-SEM','STRUCT','SELF','GW','GEN')),
(4,'Topologie, Connectome und Ressourcen','Struktur-/Geometrieeffekte und Skalierung gematcht von bloßer Dichte unterscheiden.',('5D','CONN','SCALE','PERF','PAN-SEM')),
(5,'Backend und Ausführungsäquivalenz','Kompatible Modell- und Lernsemantik als Vorbedingung wissenschaftlich austauschbarer Backends; Grenzverträge bleiben getrennt.',('CUDA','GATE-IR','PAN-GPU','SIM-INTEROP','FE')),
(6,'Modalitäten, Verkörperung, Gedächtnis und Weltmodell','Kausale Schnittstellen, dann kontrollierte funktionale Integration und Gedächtnis.',('MSBA','EMB','MEM','S6','WM','LLM')),
(7,'Kognition, Philosophie, Safety und Welfare','Schutzmaßnahmen gelten ab Beginn; höherstufige Funktionstests benötigen passende Baseline-Funktionen; normative Fragen bleiben eigenständig.',('CNS','PHIL','SAFE','WEL')),
]
# Prefix boundaries: broad RQ-EPI could match RQ-EPIST; same group. Broad RQ-SELF currently same learning/structure group.
def group(id_):
    hits=[(n,t,r) for n,t,r,prefs in GROUPS if any(id_.removeprefix('RQ-')==p or id_.removeprefix('RQ-').startswith(p+'-') for p in prefs)]
    assert len(hits)==1,(id_,hits)
    return hits[0]
# Within groups use original records, then explicit dependency-informed priorities when names alone are insufficient.
priority=['RQ-DET-001','RQ-STORAGE-001','RQ-STORAGE-002','RQ-STORAGE-003','RQ-STORAGE-004','RQ-EVAL-006','RQ-SUITE-001','RQ-REPL-001','RQ-SNN-001','RQ-SNN-002','RQ-PING-001','RQ-TIME-001','RQ-REC-001','RQ-REC-002','RQ-TEMP-001','RQ-TEMP-002','RQ-HOM-001','RQ-HOM-002','RQ-SNN-003','RQ-REG-001','RQ-REG-002','RQ-CPU-PAR-001','RQ-SNN-004','RQ-STDP-001','RQ-STDP-002','RQ-SNN-005','RQ-LEARN-SEM-001','RQ-GW-001','RQ-GW-003','RQ-GW-002','RQ-GW-004','RQ-GW-005','RQ-GW-006','RQ-GW-007','RQ-GW-CODEC-001','RQ-5D-001','RQ-5D-002','RQ-5D-003','RQ-5D-004','RQ-5D-005','RQ-CUDA-DET-001','RQ-CUDA-PAR-001','RQ-CUDA-PAR-002','RQ-FE-001','RQ-GATE-IR-001','RQ-SIM-INTEROP-001','RQ-CUDA-SCALE-001','RQ-CUDA-STRUCT-001','RQ-CUDA-CL-001','RQ-PAN-GPU-001','RQ-EMB-001','RQ-EMB-002','RQ-EMB-003','RQ-MSBA-E01','RQ-MSBA-E02','RQ-MSBA-E03','RQ-MSBA-E04','RQ-MSBA-E05','RQ-MEM-001','RQ-MEM-002','RQ-MEM-COMP-001','RQ-S6-SEM-002','RQ-S6-SEM-003','RQ-WM-001']
rank={k:i for i,k in enumerate(priority)}
ordered=sorted(q,key=lambda p:(group(p[1]['id'])[0],rank.get(p[1]['id'],999),p[1]['id']))
lines=['# Vollständiger sequenzieller Forschungsfahrplan','',f'**Redaktioneller Vorschlag, Bezugsstand `{BASE}`.** Keine neue Registrierung oder autorisierte Ausführung. Alle {len(q)} exakt identifizierten ursprünglichen Fragen (127 kanonisch aus `questions*.yaml`, 9 im eigenen philosophischen Register) bleiben vollständig erhalten; alle {len(h)} Hypothesen und {len(c)} registrierten Claims sowie {len(syn)} Syntheseclaims werden exakt erhalten. Die Arbeitsfolge ist **kein kanonisches Register der elf Forschungsrichtungen**. Das Original `directions.yaml` weist `awaiting_canonical_source` auf; seine Namen und Reihenfolge dürfen nicht rekonstruiert werden. Die hier sieben Gruppen sind vorgeschlagene Abhängigkeitsetappen, nicht neue Forschungsrichtungen.','', '## Gebrauch und Freigabe','', 'Die Nummern unten sind lediglich Arbeitspositionen. Die ursprünglichen IDs, Formulierungen und Statuswerte sind wörtlich aus den angegebenen Quellfeldern übernommen. Eine leere EVID-Liste ist kein negativer Befund. Ein bereits begrenzter positiver Claim kann eine unabhängige Replikation oder weitere Scopeprüfung benötigen. Die protokollgebundene Annahmeregel gilt nur in der Originalquelle; wenn sie nicht konkret registriert ist, muss sie vor dem Freeze präzisiert werden. Fehlende Bindungen werden nicht erfunden. Eine notwendige Schutzmaßnahme gilt von Beginn an, selbst wenn ihre funktionale Forschungsfrage weiter hinten steht. Keine kanonische Ausführung, solange Git-/CI-/Release Readiness, konkrete Präregistrierung, eingefrorene Quellen, vollständige Daten-/Kontrollverträge und menschliche Ausführungsbefugnis fehlen. Immer genau eine kanonische Frage/Kampagne nach der anderen; falls blockiert, Blocker dokumentieren und Autorentscheidung über weiteres Vorgehen einholen. Die hinzugefügte Gatterfrage bleibt ein separater Vorschlag, keine RQ-ID und kein Ersatz.','', '[Originalregister mit sämtlichen Feldern und Quellhashes](GOAL_INVENTORY.json) · [Zusatzprotokoll](GATE_PROTOCOL_PROPOSAL.md) · [Abschnittsnachweis](SECTION_CROSSWALK.md)','']
last=None; positions=[]
for i,(p,v) in enumerate(ordered,1):
    gid,title,why=group(v['id'])
    if gid!=last:
        if last==3: lines+=['### Zusätzlicher Zwischenschritt (nach den Lern-/Gateway-Grundfragen)','', 'Der getrennte [CPU-UND/ODER-Vorschlag](GATE_PROTOCOL_PROPOSAL.md) ergänzt die bestehende Forschung. Erfolg ist nicht Voraussetzung zur Löschung oder Umdeutung einer bisherigen Frage. XOR folgt gegebenenfalls in einer eigenen Studie; eingefrorene Inferenz und später natives GPU-Lernen im Backend-Arbeitspaket. Keine Ausführung ohne neue gültige Autorisierung.','']
        lines += [f'## Etappe {gid}: {title}','',why,''];last=gid
    id_=v['id']; hs=[(hp,hv) for hp,hv in h if hv.get('research_question')==id_ or hv['id'] in v.get('hypotheses',[])]; cs=[(cp,cv) for cp,cv in c if cv.get('research_question')==id_]; ps=protocols[id_]; prs=preregs[id_]
    lines += [f'### {i:03d}. {id_}', '', '**Originalfrage:** '+v['question'],'',f"**Registerstatus:** `{v.get('status','nicht angegeben')}`. **EVID laut RQ:** {', '.join(str(x) for x in v.get('evidence',[])) or 'keine eingetragen'}. **Quelle:** {link(p)}.",'']
    if v.get('relevance'): lines += ['**Originalrelevanz:** '+v['relevance'],'']
    if v.get('answer'):
        a=v['answer']; lines += ['**Originale Antwort-/Grenzenangabe:** '+(' · '.join(f'{k}: {val if val is not None else "—"}' for k,val in a.items()) if isinstance(a,dict) else str(a)),'']
    if hs:
        for hp,hv in hs: lines += [f"- **{hv['id']}** (`{hv.get('status','—')}`, EVID: {', '.join(str(x) for x in hv.get('evidence',[])) or '—'}): {hv.get('hypothesis','—')} ({link(hp)})"]
        lines += ['']
    else: lines += ['Keine zugeordnete Hypothese in den ausgewerteten Hypothesenregistern; die Originalfrage bleibt unverändert.','']
    if cs:
        for cp,cv in cs: lines += [f"- **{cv['id']}** (`{cv.get('status','—')}`): {cv.get('claim','—')}. Original geforderte Evidenz: `{json.dumps(cv.get('required_evidence',[]),ensure_ascii=False)}`; Mindestläufe: `{cv.get('minimum_runs','nicht angegeben')}`. {link(cp)}."]
        lines += ['']
    if ps:
        for pp,pv in ps:
            lines += [f"- Protokollbindung **{pv.get('id','—')}** · Runner `{pv.get('runner','—')}` · Art `{pv.get('execution_kind','nicht angegeben')}` · direkter Test `{pv.get('direct_test_of_hypothesis','nicht angegeben')}` · Adapter `{pv.get('adapter_validated','nicht angegeben')}` · Präregistrat `{pv.get('preregistration','—')}`. {link(pp)}."]
            if pv.get('limitations'):lines += ['  - Originale Grenze: '+str(pv['limitations'])]
        lines += ['']
    else:lines += ['Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.','']
    for pp,pv in prs:
        f=pv.get('freeze',{}); status=f.get('status',pv.get('freeze_status',pv.get('status','nicht ausgewiesen'))) if isinstance(f,dict) else str(f)
        plan=pv.get('analysis_plan',{}); vals={k:plan[k] for k in ('success_rule','minimum_effect','failure_rule','primary_contrast','statistical_comparisons','primary_endpoint') if isinstance(plan,dict) and k in plan}
        direct={k:pv[k] for k in ('acceptance_criteria','success_criteria','success_rule','primary_outcomes','primary_outcome','primary_endpoint','stopping_rule') if k in pv}
        lines += [f'- Konkrete Präregistrierungsquelle {link(pp)} · Status `{status}` (Originalfeld; keine Prüfung der Ausführungsbefugnis).']
        if vals or direct: lines += ['  - Originale Endpunkt-/Annahmeregeln: `'+json.dumps({**direct,**vals},ensure_ascii=False,sort_keys=True)+'`']
    if prs: lines += ['']
    # Explicit next action safely conditioned on existing evidence; don't fabricate an experimental threshold.
    if v.get('evidence') or any(hv.get('evidence') for _,hv in hs) or any(cv.get('status') in ('supports','supported') for _,cv in cs):
        nxt='Vorhandene eng begrenzte Evidenz und Originalanforderungen im Detail prüfen; verbleibende nicht abgedeckte Hypothesen/Scopes oder unabhängige Replikation wählen. Keine Wiederholung eines alten konfirmatorischen Laufs unter dessen ID.'
    elif any(pv.get('direct_test_of_hypothesis') is True for _,pv in ps):
        nxt='Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.'
    elif ps or prs:
        nxt='Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.'
    else:
        nxt='Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.'
    lines += ['**Nächster Arbeitsschritt (redaktioneller Vorschlag):** '+nxt,'','**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.','']
    positions.append({'position':i,'rq_id':id_,'phase':gid,'source':rel(p),'protocol_bindings':[{'file':rel(pp),'record':pv} for pp,pv in ps],'preregistration_sources':[rel(pp) for pp,_ in prs],'next_action':nxt})
assert {v['rq_id'] for v in positions}==qids
# Historical/design questions are not canonical records: preserve exact original text and reason separately.
positioning=ROOT/'docs/06-research/RESEARCH_POSITIONING_AND_EVIDENCE_PROGRAM.md'
pt=positioning.read_text(); historical_ids=['RQ-CAUSAL-001','RQ-AI-DESIGN-001','RQ-AI-EFF-001','RQ-LAT-001','RQ-SELFMDL-001']
legacy=[]
lines += ['## Zusätzliche historische und konzeptionelle Fragen (nicht kanonisch registriert)','', 'Diese fünf explizit formulierten Designfragen sowie die vermerkte Interferenzfrage haben im Original noch keinen kanonischen Frage-/Protokollstatus. Sie werden als zusätzliche, der fachlichen Registrierung und Präregistrierung bedürfende Aufgaben erhalten. Reihenfolge hier: zuerst kausale/Methodenfragen, anschließend Latenz, Selbstmodell und Lerninterferenz; sie können erst nach ihren konkreten Vorbedingungen ausgeführt werden. Keine erfundenen neuen IDs.', '']
for j,id_ in enumerate(historical_ids,1):
    match=re.search(r'^### '+re.escape(id_)+r'[^\n]*\n\n([^\n]+)',pt,re.M);assert match,id_
    question=match[1];legacy.append({'id':id_,'original_question':question,'source':rel(positioning),'status':'historical_only','reason':docs[rel(REG/'catalog_audit_allow_list.yaml')]['data']['historical_only'][id_]})
    lines += [f'### Historische Position H{j:02d}: {id_}', '', '**Originalfrage (Englisch):** '+question,'', 'Quelle: '+link(positioning)+'. Kein kanonisch registrierter Versuchsvertrag. Nächster Schritt: ursprüngliche Zielsetzung wörtlich erhalten; separate menschliche Registrierung/Präregistrierung und zielgerechte Kontrollen vor jeder Ausführung.', '']
inter=ROOT/'research/protocols/EXP_GEN_0021_FOLLOWUP_PROGRAM.yaml'
legacy.append({'id':'RQ-LEARN-INTERF-001','source':rel(inter),'status':'historical_only','linked_reference':'linked_questions: [RQ-GEN-001, RQ-REPL-001, RQ-LEARN-INTERF-001]','reason':docs[rel(REG/'catalog_audit_allow_list.yaml')]['data']['historical_only']['RQ-LEARN-INTERF-001']})
lines += ['### Historische Position H06: RQ-LEARN-INTERF-001','', 'Das '+link(inter)+' führt dieses Label in der Liste `linked_questions: [RQ-GEN-001, RQ-REPL-001, RQ-LEARN-INTERF-001]`. Es ist im Allow-List-Register ausdrücklich eine noch nicht kanonisch registrierte Folgefrage. Kein eigenständiger Originalfragesatz konnte aus diesem Artefakt entnommen werden; keine Formulierung erfinden. Nächster Schritt: tatsächliche ursprüngliche Zielbeschreibung mit dem Autor quellengebunden sichern und registrieren.','']
ns=ROOT/'docs/02-architecture/NEURAL_SYMBIOSIS.md';nt=ns.read_text();gh=[]
for k in range(1,7):
    mid='-'.join(('H','GW',f'{k:02d}'));m=re.search(r'^- \*\*'+mid+r'\*\*: (.*?)(?=\n- \*\*H-GW-|\n\n)',nt,re.M|re.S);assert m,mid;gh.append({'id':mid,'original_hypothesis':m[1],'source':rel(ns),'status':'historical_only'})
lines += ['### Sechs weitere nichtkanonische historische Gateway-Hypothesen','']+[f"- **{v['id']}**: {v['original_hypothesis'].replace(chr(10),' ')}" for v in gh]+['', 'Quelle: '+link(ns)+'. Diese Aussagen bleiben eigenständige historische Designhypothesen, ohne fälschliche EVID-Zuordnung. Die Legacy-/Familienkürzel `RQ-AUTO-CANDIDATE`, `RQ-MSBA-E` und `H-MSBA-E` sind laut Allow-List keine eigenständigen Forschungsfragen/Hypothesen; Testfixtures bleiben ausdrücklich ausgeschlossen.','']
(OUT/'HISTORICAL_GOALS.json').write_text(dump({'classification':'HISTORICAL_DESIGN_ONLY_NOT_CANONICAL','questions':legacy,'hypotheses':gh,'allow_list':docs[rel(REG/'catalog_audit_allow_list.yaml')]}),encoding='utf-8')
lines += ['## Abschlussregel','',f'Alle {len(q)} Fragen haben genau eine Position. {sum(bool(protocols[x]) for x in qids)} besitzen mindestens eine in den JSON-Protokollkatalogen gefundene Bindung; diese sind nicht notwendig direkt, aktuell oder autorisiert. {sum(any(v.get("direct_test_of_hypothesis") is True for _,v in protocols[x]) for x in qids)} besitzen mindestens eine dort als direkt deklarierte Bindung (Deklaration, kein Wirksamkeitsbeleg). {sum(bool(preregs[x]) for x in qids)} besitzen mindestens eine explizite RQ-Zuordnung in maschinell lesbaren JSON-Präregistrierungen. Unbekannte oder nicht erkannte Bindungen bleiben offen. Die vorgeschlagene Reihenfolge ist nicht endgültig genehmigt; keine Originalfrage wurde entfernt oder neu nummeriert.','']
(OUT/'RESEARCH_ROADMAP.md').write_text('\n'.join(lines),encoding='utf-8')
(OUT/'RQ_EXECUTION_ORDER.json').write_text(dump({'classification':'EDITORIAL_PROPOSED_ORDER_NOT_FROZEN','baseline_commit':BASE,'execution_authorized':False,'scientific_evidence':False,'positions':positions}),encoding='utf-8')
# Inventory every original source heading; preserves precise original headings/language/line numbers, not semantic equivalence.
part_titles=['I. Ausgangspunkt, Autor und Entstehungsbedingungen','II. Schaffensgeschichte und Architekturgenese','III. Forschungsobjekt und neuronale Architektur','IV. Empirisches Forschungsprogramm','V. Wissenschaftliche Infrastruktur und Engineering','VI. Epistemologie und Methode der Schaffensgeschichte','VII. Integrität, Autorschaft und kumulative Wissenschaft','VIII. Philosophie, Ethik und Sicherheit','IX. Rekursive Epistemik','X. Synthese und derzeit tragfähige Beiträge','XI. Offene Forschungslandschaft und sequenzielles Arbeitsprogramm']
sections=[]; slines=['# Abschnittsnachweis: vollständige Erhaltung der Ausgangsfassung','',f'Fixierter Ausgangsstand `{BASE}`. Die elf ursprünglichen, unveränderten Detailteile bleiben vollständig im historischen WIP-Ordner erhalten. Die neue Lesefassung fasst und ordnet deren Darstellung; keine der registrierten Fragen wird durch eine Kapitelzuordnung geändert. Die folgenden Originalüberschriften werden vollständig mit Zeilennummern und exakt gehashten Quellen erfasst. Eine Navigation ist keine Aussage, dass jede Einzelargumentation schon vollständig neu extern geprüft wurde. Die ungekürzten Texte und Quellen stehen im Original.','']
for idx,p in enumerate(sorted((OLD/'parts').glob('*.md'))):
    title=part_titles[idx]; slines += [f'## {title}', '', f'Detailband: {link(p)} · SHA-256 `{sha(p)}`.','', '| Originalzeile | Unveränderte Überschrift | Lesefassung |','|---:|---|---|']
    in_fence=False
    for lineno,line in enumerate(p.read_text().splitlines(),1):
        if line.startswith('```'): in_fence=not in_fence
        m=re.match(r'^(#{1,6})\s+(.+)$',line)
        if in_fence or not m: continue
        head=m[2]; sections.append({'source':rel(p),'line':lineno,'level':len(m[1]),'heading':head,'reading_part':idx+1})
        slines.append(f'| {lineno} | {head.replace("|","\\|")} | Teil {idx+1} |')
    slines += ['']
slines += [f'**Summe:** {len(sections)} Überschriften aus elf ursprünglichen Teiltexten.','', 'Alle früheren RQ-/H-/Claim-IDs in den Registern sind unabhängig davon in [GOAL_INVENTORY.json](GOAL_INVENTORY.json) vollständig gespeichert. Einzelbegründungen und Fragen, die im ursprünglichen Text erwähnt, aber nicht registriert sind, bleiben im Original nachweisbar und werden hier nicht still in neue kanonische Registereinträge umgedeutet.','']
(OUT/'SECTION_CROSSWALK.md').write_text('\n'.join(slines),encoding='utf-8')
(OUT/'SECTION_CROSSWALK.json').write_text(dump({'baseline_commit':BASE,'sections':sections}),encoding='utf-8')
print('counts',len(q),len(h),len(c),len(syn),'headings',len(sections),'protocol-bound',sum(bool(protocols[x]) for x in qids),'direct-declared',sum(any(v.get('direct_test_of_hypothesis') is True for _,v in protocols[x]) for x in qids),'prereg-bound',sum(bool(preregs[x]) for x in qids))
