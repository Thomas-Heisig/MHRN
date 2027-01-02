import pathlib,sys,subprocess,datetime,json,time,os,hashlib,html
q=pathlib.Path(sys.argv[1]);r=pathlib.Path(sys.argv[2]);log=q/'flut003-local-queue-20270102.jsonl';v=q/'d01-v10-local-queue-242fd5ed.jsonl';packet=q/'FLUT003-frozen-c938e926-20270102.json';out=q/'EXP-LOCAL-FLUT003-CPU-REFERENCE-20270102';result=q/'FLUT003-RAW-RECOUNT-20270102.json';page=q/'FLUT003-reference-live.html';expected='0a93fab0e193de6461dcfc641ae49091c2089735fa5f76fd393b253ffd5b7ce8'
def mark(stage,status,detail=''):
 with log.open('a',encoding='utf-8')as f:f.write(json.dumps({'stage':stage,'status':status,'detail':detail,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
def visible(message,done=False):
 page.write_text('<!doctype html><meta charset="utf-8">'+('' if done else '<meta http-equiv="refresh" content="2">')+'<title>MHRN FLUT003 Referenz</title><style>body{background:#0d1923;color:#e3edf2;font:20px system-ui;margin:60px}h1{color:#7ed4dc}</style><h1>FLUT003 – Bindung und Kreditsignal / Stabilität und Anpassung</h1><p>THOMAS-PC · echte CPU-Referenzmessung, keine native SNN-Simulation.</p><p>'+html.escape(message)+'</p><p>12 Seeds, 42 Varianten, 504 Vergleichsarme, 76.608 Episoden. Kein automatischer EVID-Eintrag.</p>',encoding='utf-8')
def execute(args,name,timeout):
 with (q/(name+'.out.log')).open('xb')as o,(q/(name+'.err.log')).open('xb')as e:
  x=subprocess.run([sys.executable,*args],cwd=r,env={**os.environ,'PYTHONPATH':str(r),'PYTHONUTF8':'1'},stdout=o,stderr=e,timeout=timeout)
 if x.returncode:raise RuntimeError(f'{name} exit={x.returncode}')
try:
 mark('wait-v10','started')
 stop=time.monotonic()+2400
 while True:
  x=json.loads(v.read_text(encoding='utf-8').splitlines()[-1])
  if x['stage']=='queue':
   if x['status']!='complete':raise RuntimeError('V10 queue not cleanly finished')
   break
  if time.monotonic()>stop:raise TimeoutError('V10 pending')
  time.sleep(5)
 assert hashlib.sha256(packet.read_bytes()).hexdigest()==expected and (q/'D01V10-RAW-RECOUNT-20270102.json').is_file()
 mark('wait-v10','passed');visible('V10 vollständig nachgerechnet. FLUT003 startet.')
 edge=pathlib.Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
 if edge.is_file():subprocess.Popen([str(edge),page.as_uri()])
 mark('run','started')
 execute([str(q/'flut003-reference-runner-20270102.py'),'run',str(r),str(packet),expected,str(out)],'flut003-run-20270102',300)
 mark('run','passed');visible('76.608 Referenzepisoden vollständig. Unabhängige Nachrechnung läuft.')
 execute([str(q/'flut003-reference-independent-20270102.py'),str(out),str(result)],'flut003-independent-20270102',300)
 d=json.loads(result.read_bytes());mark('queue','complete',str(d['all_primary_requirements_met']));visible('504/504 Vergleichsarme. 76.608 Episoden unabhängig nachgerechnet. Gesamtkriterien: '+('erfüllt' if d['all_primary_requirements_met'] else 'nicht erfüllt')+'.',True)
except BaseException as e:mark('queue','failed',repr(e));visible('Prüfung gestoppt: '+repr(e),True);raise
