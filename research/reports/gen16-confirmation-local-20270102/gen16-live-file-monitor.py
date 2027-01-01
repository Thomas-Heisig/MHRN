"""Local read-only browser status for the real D03 run. No server, no launch."""
from pathlib import Path
import html,json,time,os
Q=Path(r'C:\Users\T_hei\MHRN-Alpha7-Git-QA-20270101\overnight-qa-20270101'); R=Q/'EXP-LOCAL-GEN16-CONFIRM-20270102'; PAGE=Q/'GEN16-live.html'
assert not PAGE.exists()
start=time.monotonic()
while time.monotonic()-start < 10800:
    markers=sorted((R/'progress').glob('*.json'))
    p=json.loads(markers[-1].read_bytes()) if markers else {}
    status=p.get('status','WAITING_FOR_VERIFIED_RUN'); invalid=R/'invalid.json'
    if invalid.exists(): status='INVALID: '+json.loads(invalid.read_bytes())['reason']
    n=p.get('complete_episodes',0); total=p.get('total_episodes',5280); pct=100*n/total; resource=p.get('resource',{}); time_s=p.get('time_utc','noch keine Messung'); source='noch nicht eingefroren';
    if (R/'started.json').exists(): source=json.loads((R/'started.json').read_bytes())['source']['commit']
    result='Auswertung erscheint nach Abschluss, kein automatisches EVID.'
    if status=='COMPLETE' and (R/'analysis.json').exists():
        a=json.loads((R/'analysis.json').read_bytes()); result=f"Vorab definierte Gesamtanforderung: {a['all_predeclared_requirements_met']} · Learner korrekt {a['correct_total_by_condition']['learning_on']}/576 · menschliche Review offen"; assert a['evidence_promoted'] is False
    ram=resource.get('available_ram'); rss=resource.get('rss'); disk=resource.get('free_disk'); fmt=lambda x:'—' if x is None else f'{x/1024**3:.2f} GiB'
    refresh='' if status=='COMPLETE' or status.startswith('INVALID') else '<meta http-equiv="refresh" content="2">'
    page=f'''<!doctype html><html lang="de"><head><meta charset="utf-8">{refresh}<meta name="viewport" content="width=device-width,initial-scale=1"><title>MHRN · GEN16 unabhängige Bestätigung</title><style>body{{margin:0;background:#081618;color:#d9eeeb;font:16px system-ui,sans-serif}}main{{max-width:980px;margin:6vh auto;padding:24px}}small{{color:#8eaaa5;letter-spacing:.13em}}h1{{font-size:clamp(28px,5vw,52px);margin:8px 0}}.status{{color:#83e0bb;font-weight:650;font-size:20px}}.bar{{height:14px;background:#1a3033;border-radius:20px;margin:15px 0 30px;overflow:hidden}}.bar i{{display:block;background:linear-gradient(90deg,#2c8e7e,#91e8bd);width:{pct:.2f}%;height:100%}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:18px}}.tile{{padding:15px;background:#102527;border:1px solid #26413c;border-radius:12px}}.tile b{{display:block;font-size:23px;margin-top:8px}}footer{{color:#9ebbb5;overflow-wrap:anywhere;line-height:1.55}}p{{line-height:1.6}}a{{color:#a5edd0}}</style></head><body><main><small>MHRN · THOMAS-PC · DIREKTE MESSDATEN</small><h1>GEN16 · Fester Gain 16</h1><p>Unabhängige Bestätigung des zuvor explorativen D03-Gain-16-Befunds. 24 neue Seeds, fünf Arme, drei Reizstärken. Nur lesende Anzeige; keine Simulation im Browser, kein Startknopf.</p><div class="status">{html.escape(status)}</div><h2>{n:,} / {total:,} Episoden · {pct:.1f} %</h2><div class="bar"><i></i></div><div class="grid"><div class="tile">Kalibrierseed<b>{html.escape(str(p.get('seed') or '—'))}</b></div><div class="tile">RAM frei<b>{fmt(ram)}</b></div><div class="tile">Prozess-RSS<b>{fmt(rss)}</b></div><div class="tile">SSD frei<b>{fmt(disk)}</b></div></div><h2>Ergebnis</h2><p>{html.escape(result)}</p><footer>Quellstand: {html.escape(source)}<br>Letzter Original-Marker: {html.escape(str(time_s))}<br>Keine EVID-Promotion. D01-Live-Ansicht bleibt unverändert. <a href="http://127.0.0.1:52445/network-configurator-preview.html">Zentrale Vorschau / D01</a>.</footer></main></body></html>'''
    tmp=PAGE.with_suffix('.tmp');tmp.write_text(page,encoding='utf-8')
    try: os.replace(tmp,PAGE)
    except PermissionError: pass
    if status=='COMPLETE' or status.startswith('INVALID'): break
    time.sleep(2)