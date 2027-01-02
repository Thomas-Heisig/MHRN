from pathlib import Path
import html,json,time,os
Q=Path(r'C:\Users\T_hei\MHRN-Alpha7-Git-QA-20270101\overnight-qa-20270101')
R=Q/'EXP-LOCAL-D01V3-TOPOLOGY-20270102'; PAGE=Q/'D01V3-live.html'
assert not PAGE.exists()
start=time.monotonic()
while time.monotonic()-start < 7500:
    markers=sorted((R/'progress').glob('*.json'))
    v=json.loads(markers[-1].read_bytes()) if markers else {}
    status=v.get('status','WAITING_FOR_VERIFIED_RUN')
    if (R/'invalid.json').exists(): status='INVALID: '+json.loads((R/'invalid.json').read_bytes())['reason']
    n=v.get('complete_episodes',0); total=v.get('total_episodes',299520); pct=100*n/total
    resource=v.get('resource',{}); fmt=lambda x:'-' if x is None else f'{x/1024**3:.2f} GiB'
    source=json.loads((R/'started.json').read_bytes())['source']['commit'] if (R/'started.json').exists() else 'noch nicht eingefroren'
    result='Auswertung erst nach allen 720 Armen. Keine automatische EVID-Promotion.'
    if status=='COMPLETE' and (R/'analysis.json').exists():
        a=json.loads((R/'analysis.json').read_bytes())
        assert a['evidence_promoted'] is False
        groups=a['groups']['original/output_only']['A']
        result='Primäre Kriterien: '+str(a['all_primary_requirements_met'])+' • '+', '.join(k+' '+str(groups[k]['learn']['correct'])+'/576' for k in ('AND','OR','XOR'))+' • menschliche Review offen.'
    refresh='' if status=='COMPLETE' or status.startswith('INVALID') else '<meta http-equiv="refresh" content="2">'
    e=lambda x:html.escape(str(x))
    page=f'''<!doctype html><html lang="de"><head><meta charset="utf-8">{refresh}<meta name="viewport" content="width=device-width,initial-scale=1"><title>MHRN — D01-V3 live</title><style>body{{margin:0;background:#081618;color:#d9eeeb;font:16px system-ui,sans-serif}}main{{max-width:980px;margin:6vh auto;padding:24px}}small,footer{{color:#9ebbb5}}h1{{font-size:clamp(2rem,4vw,3rem)}}.status{{background:#163631;padding:14px;border-radius:12px;overflow-wrap:anywhere}}.bar{{height:18px;background:#233d3a;border-radius:10px;overflow:hidden}}.bar i{{display:block;width:{pct:.3f}%;height:100%;background:#79dfb4}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:24px 0}}.tile{{padding:16px;background:#102527;border:1px solid #26413c;border-radius:12px}}.tile b{{display:block;font-size:20px;margin-top:8px;overflow-wrap:anywhere}}footer{{overflow-wrap:anywhere;line-height:1.55}}p{{line-height:1.6}}a{{color:#a5edd0}}</style></head><body><main><small>MHRN · THOMAS-PC · DIREKTE MESSDATEN</small><h1>D01-V3 · Topologie- und Transferprüfung</h1><p>AND, OR und XOR, 12 neue Seeds × 4 Topologie-/Plastizitätsvarianten × 5 Lern-/Kontrollbedingungen, zwei Holdouts. Lesende lokale Ansicht, keine Simulation oder Steuerung im Browser.</p><div class="status">{e(status)}</div><h2>{n:,} / {total:,} Episoden · {pct:.1f} %</h2><div class="bar"><i></i></div><div class="grid"><div class="tile">Abgeschlossene Arme<b>{e(v.get('completed_arms',0))} / 720</b></div><div class="tile">Variante<b>{e(v.get('variant') or '–')}</b></div><div class="tile">Aufgabe / Seed<b>{e(v.get('task') or '–')} / {e(v.get('seed') or '–')}</b></div><div class="tile">Bedingung<b>{e(v.get('condition') or '–')}</b></div><div class="tile">RAM frei<b>{fmt(resource.get('available_ram'))}</b></div><div class="tile">Prozess-RSS<b>{fmt(resource.get('rss'))}</b></div><div class="tile">SSD frei<b>{fmt(resource.get('free_disk'))}</b></div></div><h2>Ergebnis</h2><p>{e(result)}</p><footer>Quellstand: {e(source)}<br>Letzter Original-Marker: {e(v.get('time_utc','noch keine Messung'))}<br>Keine EVID-Promotion. <a href="D01V2-live.html">D01-V2-Ergebnis</a></footer></main></body></html>'''
    tmp=PAGE.with_suffix('.tmp');tmp.write_text(page,encoding='utf-8')
    try: os.replace(tmp,PAGE)
    except PermissionError: pass
    if status=='COMPLETE' or status.startswith('INVALID'): break
    time.sleep(2)
