#!/usr/bin/env python3
"""Generate static accessible concept diagrams. No model or scientific execution."""
from pathlib import Path
from html import escape
OUT=Path(__file__).parent/'figures'; OUT.mkdir(exist_ok=True)
BG='#f6f8fa'; NAVY='#1d3557'; TEAL='#0b6b68'; GRAY='#526675'; AMBER='#a65d00'; WHITE='#fff'; PURPLE='#62477c'

def doc(name,title,desc,w,h,body):
    s=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc"><title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc><defs><marker id="arr" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0 0 L10 4 L0 8 Z" fill="{GRAY}"/></marker></defs><rect width="{w}" height="{h}" rx="12" fill="{BG}"/>{text(28,38,title,24,weight='700')}<g font-family="DejaVu Sans, sans-serif">{body}</g>{text(28,h-18,'Schematische Darstellung · keine Messdaten, keine neue Evidenz',12,color=GRAY)}</svg>'''
    prefix='diagram-'+name.split('-')[0]+'-'
    for id_ in ('title','desc','arr'): s=s.replace(f'id="{id_}"', f'id="{prefix}{id_}"').replace(f'url(#{id_})', f'url(#{prefix}{id_})')
    s=s.replace('aria-labelledby="title desc"',f'aria-labelledby="{prefix}title {prefix}desc"')
    (OUT/name).write_text(s,encoding='utf-8')
def text(x,y,s,size=17,color=NAVY,weight='400',anchor='start'):
    return f'<text x="{x}" y="{y}" font-family="DejaVu Sans, sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{escape(s)}</text>'
def box(x,y,w,h,labels,fill=WHITE,stroke=NAVY,dash=False):
    if isinstance(labels,str):labels=[labels]
    r=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="2"'+(' stroke-dasharray="7 5"' if dash else '')+'/>'
    sy=y+h/2-(len(labels)-1)*11+5
    return r+''.join(text(x+w/2,sy+i*22,l,16,stroke,'700' if i==0 else '400','middle') for i,l in enumerate(labels))
def arrow(x1,y1,x2,y2,dash=False):return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{GRAY}" stroke-width="2" fill="none" marker-end="url(#arr)"'+(' stroke-dasharray="6 5"' if dash else '')+'/>'
def path(d,dash=False):return f'<path d="{d}" stroke="{GRAY}" stroke-width="2" fill="none" marker-end="url(#arr)"'+(' stroke-dasharray="7 5"' if dash else '')+'/>'
# 1
b=box(30,90,175,105,['Sensorik','Digitale Eingänge'],stroke=TEAL)+box(245,90,175,105,['Gateway','Kodierung, Policy'],stroke=TEAL)+box(460,72,265,141,['Neuronaler Kern','Zustand · Rekurrenz','Lernen, Regulation'],stroke=NAVY)+box(770,90,180,105,['Ausgang','feste Auslese'],stroke=TEAL)+box(1010,90,168,105,['Umwelt','Aktion → Reiz'],stroke=TEAL)
for a,c in [(205,245),(420,460),(725,770),(950,1010)]: b+=arrow(a,142,c,142)
b+=path('M1094 195 V255 H117 V196')+text(600,248,'Kausaler Regelkreis, falls Gegenstand des Versuchs',14,GRAY,anchor='middle')+box(382,280,432,70,['Periphere Werkzeuge, Sprache, Retrieval','getrennte Quelle und Autorität'],stroke=PURPLE,dash=True)+path('M598 280 V220',True)+text(22,378,'Grenze: externe Antwort ≠ neuronal erworbene Kompetenz',14,NAVY,'700')
doc('01-architecture.svg','Abb. 1 · Systemarchitektur','Kontrollierte Eingänge und Ausgänge, neuronaler Kern, externe Werkzeuge getrennt. Rückkopplung nur im definierten Versuch.',1200,410,b)
# 2
b=box(40,85,320,170,['1. Adresse qᵢ ∈ ℝ⁵','Koordinaten / Metrik','Keine physikalische','5D-Behauptung'],stroke=TEAL)+box(440,85,320,170,['2. Materialisierter Graph','Kanten E, Grad, Delays','Konstruktionsregel','und Ressourcenbudget'],stroke=NAVY)+box(840,85,320,170,['3. Dynamischer Zustand','s(t), w(t), Spikezeiten','Lern- und Zeitvertrag','Ausgabe / Messendpunkte'],stroke=PURPLE)+arrow(360,169,440,169)+arrow(760,169,840,169)+text(600,298,'Der kausale Effekt der Geometrie benötigt gematchte Kontrollen.',18,GRAY,'700','middle')
doc('02-geometry.svg','Abb. 2 · Geometrie, Graph und Dynamik','Drei separate Ebenen: Adresse, Graph, dynamische Wirkung. Kein gemessener Dimensionsvorteil.',1200,340,b)
# 3
b=box(30,82,185,69,['RQ / Hypothese'],stroke=TEAL)+box(260,82,185,69,['Präregistrierung','Freeze + Freigabe'],stroke=TEAL)+box(490,82,185,69,['Kontrollierter','Versuch'],stroke=NAVY)+box(720,82,185,69,['DATA','Klärung der Gültigkeit'],stroke=NAVY)+box(950,82,225,69,['Human Review','Claim-spezifisch'],stroke=TEAL)
for x,y in [(215,260),(445,490),(675,720),(905,950)]:b+=arrow(x,116,y,116)
b+=box(950,223,225,74,['EVID, falls berechtigt','separate Entscheidung'],stroke=TEAL)+arrow(1060,151,1060,223)+box(30,223,415,74,['Technische Gates: CI, Release,','Reproduzierbarkeit und Integrität'],stroke=PURPLE)+path('M445 260 H575 V154',True)+text(460,290,'Kein Shortcut DATA → EVID',14,AMBER,'700')
doc('03-evidence.svg','Abb. 3 · Belege und Freigabe','Technische Freigaben können Ausführung ermöglichen; EVID verlangt eigene menschliche Entscheidung.',1200,342,b)
# 4
labels=['1D','2D','3D','5D','5D permutiert','Zufallsgraph']
b=''
for i,l in enumerate(labels): b+=box(35+i*195,83,160,63,[l],stroke=TEAL)
b+=box(190,205,820,70,['Pro Bedingung 64 Neuronen · 246 Kanten','gleiche globale Kantenanzahl, deklarierte Stimuli und Delays'],stroke=NAVY)
for i in range(6):b+=path(f'M{115+i*195} 146 V180 H{260+i*130} V205')
b+=box(340,315,520,65,['Beobachtung: aktive Reichweite, Latenz, AUC','Null- und Sättigungsbefunde separat'],stroke=PURPLE)+arrow(600,275,600,315)
doc('04-topology.svg','Abb. 4 · Topologiekontrollen im kleinen Netz','Schematische sechs Vergleichsarme, identisches Kantenbudget und beobachtete Messgrößen. Keine Ergebniswerte.',1200,420,b)
# 5
b=box(30,84,280,70,['Eingabefolge + Konfiguration','gleicher eingefrorener Vertrag'],stroke=TEAL)+box(380,65,215,75,['CPU-Referenz'],stroke=NAVY)+box(380,165,215,75,['Physische CUDA'],stroke=NAVY)+path('M310 118 H347 V102 H380')+path('M310 118 H347 V202 H380')+box(660,65,250,175,['Vergleich','D1: Ereignisse','D2: Zustände','D3c: Umwelt (Scope)','Fingerprints getrennt'],stroke=TEAL)+arrow(595,102,660,102)+arrow(595,202,660,202)+box(970,80,200,145,['Dokumentiert','RTX3060','begrenzter Vertrag'],stroke=TEAL)+arrow(910,151,970,151)
b+=box(30,286,320,75,['P1: gelerntes CPU-Gatter','noch offen'],stroke=AMBER,dash=True)+box(440,286,320,75,['P3: gleiche Gewichte auf CUDA','noch offen'],stroke=AMBER,dash=True)+box(850,286,320,75,['P4: natives GPU-Lernen','eigener Lernvertrag'],stroke=AMBER,dash=True)+arrow(350,323,440,323,True)+arrow(760,323,850,323,True)
doc('05-cuda.svg','Abb. 5 · Technische Parität und künftiges Lernen','Dokumentierte eng begrenzte Hardwareabnahme und separate zukünftige Lernmeilensteine.',1200,407,b)
# 6
b=box(30,82,225,78,['Eingabe'],stroke=TEAL)+box(300,82,225,78,['Neuronaler Zustand','und Lernregel'],stroke=TEAL)+box(570,82,225,78,['Ausgabe'],stroke=TEAL)+box(840,82,300,78,['Umwelt / nächster Reiz'],stroke=TEAL)+arrow(255,121,300,121)+arrow(525,121,570,121)+arrow(795,121,840,121)+path('M995 160 V199 H142 V160')+text(600,191,'Objektebene',13,TEAL,'700','middle')
b+=box(30,264,225,78,['Frage / Design'],stroke=PURPLE)+box(300,264,225,78,['DATA / Prüfung'],stroke=PURPLE)+box(570,264,225,78,['Kritik / Revision'],stroke=PURPLE)+box(840,264,300,78,['Neue oder engere Frage'],stroke=PURPLE)+arrow(255,303,300,303)+arrow(525,303,570,303)+arrow(795,303,840,303)+path('M995 342 V378 H142 V342')+text(600,371,'Forschungsebene',13,PURPLE,'700','middle')+arrow(415,160,415,264,True)+text(432,234,'Beobachtung',13,GRAY)+text(30,426,'Analogien begründen keine Gleichheit von Lernmechanismus und Rechtfertigung.',15,NAVY,'700')
doc('06-epistemics.svg','Abb. 6 · Zwei Rückkopplungsebenen','Objekt- und Forschungsprozessschleife bleiben getrennt. Beobachtung verbindet sie, nicht Identität.',1200,466,b)
# 7
b=box(28,88,150,55,['x₁-Kanal'],stroke=TEAL)+box(28,173,150,55,['x₂-Kanal'],stroke=TEAL)+box(242,100,245,115,['Neuronales Netz','trainierbare Gewichte','kein Logik-Lookup'],stroke=NAVY)+arrow(178,115,242,141)+arrow(178,200,242,171)+box(550,96,185,53,['OUT0-Spikes'],stroke=TEAL)+box(550,171,185,53,['OUT1-Spikes'],stroke=TEAL)+arrow(487,141,550,122)+arrow(487,175,550,197)+box(810,112,210,96,['Feste Auslese','höherer Spikecount','Gleichstand = falsch'],stroke=NAVY)+arrow(735,122,810,146)+arrow(735,197,810,176)+box(1065,129,105,63,['ŷ'],stroke=TEAL)+arrow(1020,160,1065,160)
b+=box(242,275,245,69,['Ziel y, Reward r','NUR Training'],stroke=AMBER,dash=True)+arrow(364,275,364,215,True)+text(530,295,'Im Test vollständig abgetrennt.',18,AMBER,'700')+text(530,324,'Der Bewertungsprozess erhält Zielwerte erst getrennt vom Rohtrace.',14,GRAY)
doc('07-gate.svg','Abb. 7 · Neuronales Funktionsgatter als Vorschlag','Zwei Bits speisen neuronale Eingangskanäle, zwei Ausgangspopulationen werden fest ausgelesen. Ziel und Reward nur in Training.',1200,391,b)
# 8
b=''
for i,(l,k) in enumerate([('A · gelernt','kanonische Regel'),('B · eingefroren','keine Updates'),('C · random','Budget gematcht'),('D · shuffle','Zielbezug zerstört')]):
 b+=box(35+i*292,83,255,86,[l,k],stroke=TEAL if i==0 else GRAY)
 b+=path(f'M{162+i*292} 169 V197 H{250+i*225} V224')
b+=box(180,224,840,85,['Unabhängiger Test','gleiche Seeds/Inputs · alle vier Zeilen · neue Reihenfolgen','Freeze · keine Target-/Reward-Verbindung'],stroke=NAVY)+box(35,355,490,65,['E · handkodiertes Orakel: I/O-Prüfung','kein neuronaler Leistungsclaim'],stroke=PURPLE,dash=True)+box(680,355,485,65,['Separate Auswertung','Zeilenmetriken · Seed-Kontraste · Kontrollen'],stroke=TEAL)+arrow(600,309,922,355)+arrow(525,386,680,386,True)
doc('08-controls.svg','Abb. 8 · Kontrollarme des Gattervorschlags','Vier neuronale Kontrollarme und ein separater technischer Prüf-Orakelarm. Prospektiv, ungeprüft.',1200,456,b)
print('created',len(list(OUT.glob('*.svg'))))
