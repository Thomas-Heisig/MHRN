import sys,pathlib,time,json,html,os,psutil
q=pathlib.Path(sys.argv[1]);r=q/'EXP-LOCAL-D01V12-READOUT-GAIN-20270102';target=q/'D01V12-READOUT-GAIN-live.html';start=time.monotonic()
while time.monotonic()-start<18000:
 queue={};rows=[]
 try:queue=json.loads((q/'d01-v12-local-queue-b6edc395.jsonl').read_text(encoding='utf-8').splitlines()[-1])
 except (OSError,ValueError,IndexError):pass
 for f in sorted((r/'progress').glob('*.json')):
  try:rows.append(json.loads(f.read_bytes()))
  except (OSError,ValueError):pass
 phase=queue.get('stage','Wartet')+' / '+queue.get('status','pending');e=lambda x:html.escape(str(x));done=queue.get('stage')=='queue' and queue.get('status') in ('complete','failed');refresh='' if done else '<meta http-equiv="refresh" content="3">'
 tab=''
 for x in rows:
  scores={(s['calibration'],s['arm'],s['split']):s['correct'] for s in x['scores']}
  for cal in ('balanced','adaptive'):
   for a in ('learned-low','learned-high','oracle','blind','shuffled','off','fixed-high'):
    tab+=f'<tr><td>{e(x["receipt"]["seed"])}</td><td>{e(cal)}</td><td>{e(a)}</td>'+''.join(f'<td>{scores[cal,a,h]}/48</td>' for h in ('A','B','C'))+'</tr>'
 if not tab:tab='<tr><td colspan="6">Noch keine Messungen. Zuerst lokale, source-bound QA.</td></tr>'
 page=f'''<!doctype html><html lang="de"><meta charset="utf-8">{refresh}<title>MHRN V12 readout and gain live</title><style>body{{background:#0d1923;color:#e3edf2;font:16px system-ui;margin:30px}}main{{max-width:1100px;margin:auto}}table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #345;padding:9px;text-align:right}}progress{{width:100%;height:28px}}small{{color:#9ab}}h1{{color:#7ed4dc}}</style><main><small>THOMAS-PC | lokale Originalmarker</small><h1>V12: Ausgaberekrutierung und Gain-Gleichstand</h1><p>{e(phase)} | freier RAM {psutil.virtual_memory().available/1024**3:.1f} GiB</p><p>CPU {psutil.cpu_percent():.1f}% | Disk frei {psutil.disk_usage(str(q)).free/1024**3:.1f} GiB</p><p>{len(rows)}/12 Seeds | {len(rows)*4128:,}/49.536 abgeschlossene Episoden | {len(rows)*4128*15:,}/743.040 native Ticks</p><progress value="{len(rows)}" max="12"></progress><p>Zwei budgetgleiche Trainingsarme (balanced/adaptive), getrennte Gain-Regeln bei Belohnungsgleichstand. Native Spikes und eingefrorene Ausgangsgewichte in den Holdouts. Alle sieben Kontrollstrategien je Trainingsarm. Teilserien sind keine abschliessende Evidenz.</p><table><thead><tr><th>Seed</th><th>Training</th><th>Gain-Politik</th><th>A korrekt</th><th>B korrekt</th><th>C korrekt</th></tr></thead><tbody>{tab}</tbody></table><p><a style="color:#7ed4dc" href="D01V11-LEARNED-GAIN-live.html">Vorherige V11-Messung</a> | <a style="color:#7ed4dc" href="http://127.0.0.1:8767/">MHRN Research</a></p></main></html>'''
 tmp=target.with_suffix('.tmp');tmp.write_text(page,encoding='utf-8');os.replace(tmp,target)
 if done:break
 time.sleep(3)

