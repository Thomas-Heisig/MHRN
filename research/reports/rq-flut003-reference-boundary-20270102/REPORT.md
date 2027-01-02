# Bounded V10 / FLUT003 working answers

## RQ-FLUT-005
FLUT003: lokale vorzeichenbehaftete Kreditänderung exakt nachgerechnet, doch alte Bindungen bleiben nach Belohnungsumkehr 4/4 aktiv. 72/72 in-window Umkehrkriterien nicht erfüllt; Negativkredit bewirkt nicht automatisch Rücknahme der Promotion.
504 CPU-Referenzarme, 12 Seeds, 76.608 Episoden; signed vs positive-only, Häufigkeit, Shuffle, keine Rückmeldung und externer Fehler-Proxy. Keine Prüfung von Hemmung, anti-Hebbian, Omission oder nativer SNN-Lernregel; kein Human Review oder EVID. Quellen: research/reports/rq-flut003-reference-boundary-20270102/ANSWER-SOURCES.json.

## RQ-FLUT-008
FLUT003: zielgerichteter signierter Reward und extern vorgegebener Fehler-Proxy fördern zunächst 4/4 richtige, 0/4 falsche Bindungen. Positive-only identisch; nach Umkehr bei beiden 4/4 alte und 4/4 neue aktiv. Kein kausaler Funktionsvorteil negativen Kredits für Umkehr belegt.
Proxy ist externer normalisierter Fehlerwert, nicht endogene Vorhersage. Shuffled/frequency/no-feedback separat; kein realer Umweltfeedback-/Omission- oder SNN-Nachweis, kein Human Review oder EVID. Quellen: research/reports/rq-flut003-reference-boundary-20270102/ANSWER-SOURCES.json.

## RQ-FLUT-009
FLUT003: Reward erreicht exakt lokale untere Prototypen und gleichzeitig aktive Bindung, logische Delays 1/5/20/50/100/200; bei 201 kein Delta und keine Promotion (12/12). Nach Umkehr behalten alle in-window Seeds alte Bindungen.
Logisches Delay-Argument, keine asynchrone Transportmessung; alle Kreditwerte unabhängig rekonstruiert. Keine TD/Lambda, beliebig tiefe Hierarchie, selektive Retention unbeteiligter Bindungen, CUDA, Review oder EVID. Quellen: research/reports/rq-flut003-reference-boundary-20270102/ANSWER-SOURCES.json.

## RQ-FLUT-010
FLUT003: bei frequenzgleichen Paaren signierte Rückmeldung in Phase 1 4/4 relevante und 0/4 falsche Promotion; frequency-only 4/4 + 4/4. Nach Umkehr beide 4/4 + 4/4, also fehlende reversible Bindungsselektion.
Nur simultane, synthetische paarweise Koaktivierung in CPU-Referenz; kein autonomes Verständnis, Zeit-Shuffle der Inputs, Sparse-Attention, native SNN, externe Replikation, Human Review oder EVID. Quellen: research/reports/rq-flut003-reference-boundary-20270102/ANSWER-SOURCES.json.
