# GEN001-V2 – Lokaler technisch ungültiger Ausführungsversuch

**EXP-LOCAL-GEN001-V2-20270101**, 1. Januar 2027, 16:32 MEZ. Das genaue, von Thomas Heisig freigegebene Protokoll wurde nach erfolgreicher quellgebundener CI/Gate-Prüfung auf Thomas-PC gestartet. Der erste Worker brach vor der numerischen Ausführung ab.

- 0/3.900 wissenschaftliche Episoden, 0/62.400 native Ticks; Seed 95101 technisch ungültig, Seeds 95102–95120 nicht gestartet.
- Tatsächlicher Fehler: `ValueError: worker lacks fixed local campaign supervisor parent`. Ein unabhängiger kleiner Windows-Prozessdiagnoselauf ohne MHRN-/Neuronensimulation zeigte den CPython-venv-Redirector zwischen tatsächlichem Worker und Supervisor; dessen unmittelbarer Elternprozess hat die Worker-Argumente, nicht die Supervisor-Argumente.
- Der einmalige Freigabebeleg wurde regelkonform verbraucht. Keine automatische Wiederholung und keine Änderung der festgelegten Stimuli, Schwellen, Modellkonfiguration oder wissenschaftlichen Endpunkte.
- Gate A 22/22, B 24/24, C 17/17; 2.791 Tests bestanden. Technische Gates bestanden, aber der Windows-Prozessschutz brach im realen Start ab.
- Die Ursache ist eine technische Ausführungsbarriere, **kein negatives Lernergebnis**, keine Aussage zur Hypothese und kein EVID. Eine erneute genau gleiche wissenschaftliche Ausführung benötigt einen separaten, neuen Freigabeschritt nach der eng begrenzten Windows-Korrektur und frischer Verifikation.

Originaldaten des Abbruchs, Worker-Log, Plan und verbrauchter Beleg wurden bytegenau erhalten. Autorisierungs- und Hostdetails bleiben ausschließlich im lokalen Forschungsarchiv.
