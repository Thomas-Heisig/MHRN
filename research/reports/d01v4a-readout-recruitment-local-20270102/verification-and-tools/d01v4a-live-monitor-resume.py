from pathlib import Path
import html,json,time,os,sys,psutil
Q=Path(sys.argv[1]);R=Q/'EXP-LOCAL-D01V4A-RECRUITMENT-20270102';PAGE=Q/'D01V4A-resume-live.html';QUEUE=Q/'d01v4a-local-queue-resume.jsonl';assert not PAGE.exists()
start=time.monotonic()
while time.monotonic()-start<8500:
    markers=sorted((R/'progress').glob('*.json'))
    v={}
    for p in reversed(markers[-3:]):
        try:v=json.loads(p.read_bytes());break
        except (ValueError,OSError):pass
    queue={}
    if QUEUE.exists():
        try:queue=json.loads(QUEUE.read_text(encoding='utf-8').splitlines()[-1])
        except (ValueError,OSError,IndexError):pass
    status=v.get('status',queue.get('stage','Warte auf Verifikation')+': '+queue.get('status','pending'))
    if queue.get('status')=='failed':status='GESTOPPT: '+queue.get('detail','')
    if (R/'invalid.json').exists():
        try: status='UNGÜLTIG: '+json.loads((R/'invalid.json').read_bytes())['reason']
        except (ValueError,OSError):pass
    n=v.get('complete_episodes',0);total=207360;pct=100*n/total;resource=v.get('resource',{});fmt=lambda x:'–' if x is None else f'{x/1024**3:.2f} GiB'
    result='Keine Messung, bis die vollständige lokale Verifikation bestanden ist. Vollständige Auswertung erst nach 360 Armen; keine automatische EVID.'
    if status=='COMPLETE' and (R/'analysis.json').exists():
        try:
            a=json.loads((R/'analysis.json').read_bytes());assert a['evidence_promoted'] is False;groups=a['groups']['160']['A'];result='Primärkriterien: '+str(a['all_primary_requirements_met'])+'; '+', '.join(k+' '+str(groups[k]['learn']['correct'])+'/576' for k in ('AND','OR','XOR'))+'; unabhängige Nachzählung und Review offen.'
        except (ValueError,OSError):pass
    done=status=='COMPLETE' or status.startswith(('GESTOPPT','UNGÜLTIG'));refresh='' if done else '<meta http-equiv="refresh" content="2">';e=lambda x:html.escape(str(x))
    page=f'''<!doctype html><html lang="de"><head><meta charset="utf-8">{refresh}<meta name="viewport" content="width=device-width,initial-scale=1"><title>MHRN — D01-V4a live</title><style>body{{margin:0;background:#081618;color:#d9eeeb;font:16px system-ui,sans-serif}}main{{max-width:980px;margin:6vh auto;padding:24px}}small,footer{{color:#9ebbb5}}h1{{font-size:clamp(2rem,4vw,3rem)}}.status{{background:#163631;padding:14px;border-radius:12px;overflow-wrap:anywhere}}.bar{{height:18px;background:#233d3a;border-radius:10px;overflow:hidden}}.bar i{{display:block;width:{pct:.3f}%;height:100%;background:#79dfb4}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:24px 0}}.tile{{padding:16px;background:#102527;border:1px solid #26413c;border-radius:12px}}.tile b{{display:block;font-size:20px;margin-top:8px;overflow-wrap:anywhere}}footer{{overflow-wrap:anywhere;line-height:1.55}}p{{line-height:1.6}}a{{color:#a5edd0}}</style></head><body><main><small>MHRN · THOMAS-PC · DIREKTE MESSDATEN</small><h1>D01-V4a · Lernbudget und native Rekrutierung</h1><p>AND, OR und XOR, 12 neue Seeds × 80/160 Epochen × 5 Lern-/Kontrollbedingungen, zwei Holdouts. Reale native Messungen erst nach erfolgreichen lokalen Prüfungen. Lesende lokale Ansicht, keine Simulation im Browser.</p><div class="status">{e(status)}</div><h2>{n:,} / {total:,} Episoden · {pct:.1f} %</h2><div class="bar"><i></i></div><div class="grid"><div class="tile">Abgeschlossene Arme<b>{e(v.get('completed_arms',0))} / 360</b></div><div class="tile">Lernbudget<b>{e(v.get('variant') or '–')}</b></div><div class="tile">Aufgabe / Seed<b>{e(v.get('task') or '–')} / {e(v.get('seed') or '–')}</b></div><div class="tile">Bedingung<b>{e(v.get('condition') or '–')}</b></div><div class="tile">RAM frei<b>{fmt(resource.get('available_ram',psutil.virtual_memory().available))}</b></div><div class="tile">Prozess-RSS<b>{fmt(resource.get('rss'))}</b></div><div class="tile">SSD frei<b>{fmt(resource.get('free_disk'))}</b></div></div><h2>Ergebnis</h2><p>{e(result)}</p><footer>Quellstand: 4c239101 (lokal)<br>Letzter Original-Marker: {e(v.get('time_utc',queue.get('utc','noch keine Messung')))}<br>Keine EVID-Promotion. <a href="D01V3-live.html">D01-V3-Ergebnis</a> · <a href="http://127.0.0.1:8767/">MHRN Research</a></footer></main></body></html>'''
    tmp=PAGE.with_suffix('.tmp');tmp.write_text(page,encoding='utf-8')
    try:os.replace(tmp,PAGE)
    except PermissionError:pass
    if done:break
    time.sleep(2)