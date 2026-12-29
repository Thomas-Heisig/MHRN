#!/usr/bin/env python3
"""Build an additive annotated complete reading layer over the unmodified edition 1.8."""
from pathlib import Path
import re, json, os, hashlib
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
OLD=ROOT/'research/publications/2026-09-17_recursive-epistemics_v1.8'
parts=sorted((OLD/'parts').glob('*.md'))
romans=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI']
introductions=[
'Historische Quellennähe, Autorposition und Fragen bleiben getrennt. Für aktualisierte Review- und Hardwarestatus siehe die neue Lesefassung Teil I und IV/V.',
'Die sechs Wendepunkte werden als Entwicklungsgeschichte, nicht als kumulativer Erfolgsbeweis gelesen. Doppelte numerische Untergliederungen erhalten einen eindeutigen Teilpräfix.',
'Systemebenen unterscheiden: Adresse, Graph, Zustandsdynamik, Lernregel und externe Information. Die Originaldefinitionen bleiben erhalten.',
'Primärartefakte und registrierte enge Aussagen bestimmen den Status. Die spätere CL-003-Reviewinterpretation und Hardwareabnahme dürfen nicht rückwirkend in die alten Versuchsdaten eingreifen.',
'Technische Reproduzierbarkeit und die dokumentierte Dezember-Hardwareabnahme sind von kanonischer Lernsemantik und wissenschaftlichen Entscheidungen getrennt.',
'Die Rekonstruktion der Schaffensgeschichte besitzt andere Quellenklassen als eine konfirmatorische Messung.',
'Alle historischen Quellen- und Autorschaftsaussagen sind überliefert. Die redaktionelle Revision ist eine zusätzliche menschlich zu prüfende Textschicht.',
'Sämtliche philosophische, ethische, Safety- und Welfare-Ziele bleiben unverändert. Normative Teilfragen benötigen keine Gleichsetzung mit neuronalen Befunden.',
'Zwei Rückkopplungsebenen werden strukturell verglichen, nicht als identische Lern- und Rechtfertigungsprozesse verstanden.',
'Die Original-Syntheseclaims werden vollständig erhalten; aktuelle Präzisierungen sind getrennt markiert. Neue technische Ergebnisse ersetzen keine frühere, logisch getrennte Aussage.',
'Offene Forschungsfragen werden nicht durch ein einzelnes Funktionsgatter ersetzt. Die zusätzliche sequenzielle Arbeitsreihenfolge steht im Forschungsfahrplan.'
]
header=['# Rekursive Epistemik — annotierte vollständige Leseschicht','', '**Redaktioneller Revisionsentwurf, nicht freigegeben.** Unveränderte Originalteile 1.8 bleiben die historischen Referenzen. Diese Vollfassung übernimmt jeden Abschnitt und dessen Text, ordnet Überschriften hierarchisch mit Teilpräfix und korrigiert nur die Navigation sowie einzelne eigens gekennzeichnete Überholungs-/Präzisierungshinweise. Die neue [kompakte Monographie](MANUSCRIPT.md) übernimmt die Neugliederung und sprachliche Zusammenfassung. Die registrierten Ziele werden in [GOAL_INVENTORY.json](GOAL_INVENTORY.json) verlustfrei erhalten. Kein Software-Release, kein Freeze, kein DATA/EVID, keine neue wissenschaftliche Aussage.','', '## Inhalt','']
for i,r in enumerate(romans,1):header.append(f'- [Teil {r}](#detail-{r.lower()})')
header+=['','[Unverändertes Ursprungsmanuskript](../2026-09-17_recursive-epistemics_v1.8/MANUSCRIPT.md) · [vollständige Quellen](../2026-09-17_recursive-epistemics_v1.8/REFERENCES.md) · [Forschungsfahrplan](RESEARCH_ROADMAP.md) · [Abschnittsnachweis](SECTION_CROSSWALK.md)']
count=0; remapped=[]; old_links=[]; missing=[]
# Convert actual relative links to equivalent paths from new markdown location. Existing source broken links (if any) remain explicit and logged, never invented.
def rewrite(m, p):
    url=m.group(2); target=url.split('#',1)[0]; frag='#'+url.split('#',1)[1] if '#' in url else ''
    if not target or re.match(r'^[A-Za-z][A-Za-z0-9+.-]*:',target) or target.startswith('/'):return m.group(0)
    source=(p.parent/target).resolve(); old_links.append(url)
    if not source.exists():
        missing.append({'file':p.name,'link':url}); return m.group(0)
    dest=Path(os.path.relpath(source,OUT)).as_posix()+frag
    return f'{m.group(1)}({dest})'
body=[]
for i,p in enumerate(parts):
    r=romans[i]; lines=p.read_text(encoding='utf-8').splitlines(); first=lines[0].removeprefix('# ')
    body += ['',f'<a id="detail-{r.lower()}"></a>', '',f'## {first}', '',f'> Redaktionelle Orientierung: {introductions[i]}', '',f'Originalquelle: [{p.name}](../2026-09-17_recursive-epistemics_v1.8/parts/{p.name}) · SHA-256 `{hashlib.sha256(p.read_bytes()).hexdigest()}`.', '']
    infence=False
    for n,line in enumerate(lines,1):
        if line.startswith('```'):infence=not infence
        if n==1:count+=1; continue
        m=re.match(r'^(#{1,6})\s+(.+)$',line)
        if m and not infence:
            count+=1
            head=m[2]; level=min(6,len(m[1])+1)
            # Keep original heading wording and number; add unique stable part+line anchor and prefix to only numbered primary headings.
            if re.match(r'^\d+\.',head): head=f'{r} · {head}'
            body.extend([f'<a id="source-{r.lower()}-{n}"></a>', '',f'{"#"*level} {head}'])
        elif not infence:
            # Only original links remapped, not paragraph content.
            body.append(re.sub(r'(\[[^\]\n]+\])\(([^\s()]+)\)',lambda mm:rewrite(mm,p),line))
        else:body.append(line)
        if 'CL-003: **DATA, nicht EVID**, Human Review offen.' in line:
            body.extend(['','> **Redaktionelle Präzisierung (29.12.2026):** Dieser historische Pending-Status ist durch die Review-Datei vom 18.09.2026 überholt: `accepted_as_interpretation`; CL-003 bleibt DATA-only. [Primärartefakt](../../experiments/EXP-S6-SEM-CL-003/results/results.json.review.json).',''])
    if r=='V': body += ['','> **Redaktionelle Ergänzung (29.12.2026):** Der projektinterne [Hardwarebericht](../../../docs/canonical/HARDWARE_ACCEPTANCE_2026-12-29.json) dokumentiert RTX3060 Wave-4-D1/D2, Builder-D3c-Brücke und eingeschränkte FE-3-CPU–CUDA-D3c-Parität. Der [CUDA-Lernvertrag](../../../docs/canonical/CUDA_BACKEND.md) bleibt `NON_CANONICAL_DRAFT` / `ALIGNMENT_PENDING`; vollständige Matrix nicht durchgeführt. Keine wissenschaftliche Promotion.','']
body += ['', '## Literatur und ergänzende Register', '', '[Originalbibliografie](../2026-09-17_recursive-epistemics_v1.8/REFERENCES.md), [Quellenindex](../2026-09-17_recursive-epistemics_v1.8/SOURCE_INDEX.md), [ursprüngliches Forschungsregister](../2026-09-17_recursive-epistemics_v1.8/RESEARCH_REGISTER.md), [neues ergänzendes Gatterprotokoll](GATE_PROTOCOL_PROPOSAL.md).']
# Preserve Markdown hard breaks with an explicit backslash; remove whitespace-only lines.
clean=[line.rstrip()+'\\' if line.strip() and line.endswith('  ') else line.rstrip() for line in header+body]
(OUT/'DETAIL_MANUSCRIPT.md').write_text('\n'.join(clean)+'\n',encoding='utf-8')
(OUT/'DETAIL_LINK_AUDIT.json').write_text(json.dumps({'original_heading_count':count,'relative_links_examined':len(old_links),'inherited_missing_original_paths':missing},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
assert count==len(json.loads((OUT/'SECTION_CROSSWALK.json').read_text())['sections'])
print('all original headings preserved:',count,'original relative links',len(old_links),'inherited unresolved',len(missing))
