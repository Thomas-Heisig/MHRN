# Bounded V11 negative composite working answers

## RQ-LOGIC-001
V4a AND/OR/XOR 576/576 A/B; V10 XOR 1.728/1.728 mit explizitem Gain. V11 externe gelernte Gain-Auswahl: 1.689/1.728 (97,74 %), Oracle 1.692/1.728; Kontraste gegen blind/off/shuffle erfüllt, Gesamtverbund negativ wegen Seed 43501 A/B je 36/48.
V11 12 Seeds, 322.560 native Ticks, externer gelernter Gain und vorstrukturierter kalibrierter Readout. Seed43501 auch mit Oracle stumme Ausgaben trotz vier korrekter Hidden-Spikes; Seed43502 drei zusätzliche Fehler mit niedrigerem Gain bei Kontext 2. Keine autonome Funktion, endogene Gain-Regel, CUDA, Human Review, neue EVID oder Replikation. Quellen: research/reports/rq-logic-v11-bounded-20270102/ANSWER-SOURCES.json.

## RQ-LOGIC-002
V2 Outputkanten-Plastizität positiv, Tie-Penalty allein ohne Vorteil; V5 Aktivitäts-Credit ohne Vorteil. V10 1.728/1.728 XOR, drei Negativkontrollen je 0/1.728. V11 externe gelernte Gain-Tabelle 1.689/1.728, Kontraste positiv, Komposit negativ.
V11 kein isolierter Credit- oder Tie-Penalty-Vergleich; 139.997 native Gewichtsänderungen in Kalibrierung, eingefrorene Gewichte in Probes/Holdout. Externe skalare Rückmeldung und entworfene Topologie, kein autonomes System, CUDA, Human Review oder EVID. Quellen: research/reports/rq-logic-v11-bounded-20270102/ANSWER-SOURCES.json.
