# Bounded V8 / FLUT001 updates to working research answers

## RQ-FLUT-006
Technisch kann Novelty neue Kategorien erzeugen, ohne unbekannt mit Null gleichzusetzen. FLUT001: bei 216 Referenzarmen nah außerhalb der gelernten Anker 100 % fälschlich akzeptiert, außerhalb Radius 0 %. Externe Ankerhüllengrenze verhinderte nahe und ferne Falschakzeptanz, ohne Interpolation zu ändern.
Synthetische 1D-Referenz, fester Radius, 12 Seeds, keine native SNN-Extrapolationskalibrierung oder autonomer Lernnachweis. Separater externer Guard ist kein gelerntes Novelty-Modul. Keine EVID, Human Review oder Überlegenheit zu linearem Guard. Quellen: research/reports/rq-flut001-reference-boundary-20270102/ANSWER-SOURCES.json.

## RQ-FLUT-001
FLUT001: 216 Referenzarme, 41.472 Abfragen. Analog MAE 75,61/65535, gegenüber binär 21.330,47, nearest 1.533,09; nahezu identisch linear. Alle drei Vergleichsschätzungen inkl. exact Holm-p=0,000732; aber 100 % Falschakzeptanz nahe außerhalb. Gesamtkriterien gescheitert.
Exact lookup enthielt sich auf ungesehenen Innenpunkten vollständig; MAE dort ist festgelegte Enthaltungskosten, keine bedingte Genauigkeit. Fuzzy-Guard extern und ebenfalls linear vergleichbar. 3 synthetische Funktionen, 12 Seeds, kein natives SNN oder kalibrierte Abstention, keine EVID / Review. Quellen: research/reports/rq-flut001-reference-boundary-20270102/ANSWER-SOURCES.json.
