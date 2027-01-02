# Bounded V5 and CPU-cache synthesis

Three existing source bundles are consolidated without deleting or changing originals. Four answers updated; three carried forward unchanged. No promotion. V5 negative; CPU cache performance benefit but strict deadline criterion failed.

## RQ-LOGIC-001
V4a: AND/OR/XOR je 576/576 A/B (12 Seeds). V4c2: Original-XOR 576/576, minimal verändert 564/576 A/B. V5 (12 neue Seeds): Original-XOR erneut je 576/576 A/B; minimal veränderter Graph nativ 574/576 A, 566/576 B, Aktivitäts-Credit je 552/576. Robustheitskriterium erneut verfehlt.
Vorstrukturierte Merkmale und externes Reward-Signal; keine autonome Lernarchitektur. V2/V3/V4a und V4c2 bleiben vollständig quellengebunden. V5 keine Verbesserung; zwei Aktivitäts-Seeds 36/48. Kein CUDA, externe Replikation, EVID oder Human Review. Quellen: research/reports/rq-v5-cache-bounded-synthesis-20270102/ANSWER-SOURCES.json.

## RQ-LOGIC-002
V2 Ausgabekanten-Plastizität positiv (Holm-p 0,00048828), Tie-Penalty allein ohne Vorteil. V5: partieller Graph mit Aktivitäts-Credit 552/576 A/B gegenüber nativ 574/576 A, 566/576 B und Shuffle 564/576 A/B. Vier Holm-p=1; kein Vorteil der neuen Allokation.
V5 kein neuer isolierter Masken-/Tie-Vergleich; innerhalb jedes Zustands gematchte L1-Dosis, divergierende Trainingshistorien nicht identisch. V4c2 und V3 weiter gebunden; keine Topologieüberlegenheit. V5 vollständiger Originalgraph bestätigt; kein autonomes System oder EVID. Quellen: research/reports/rq-v5-cache-bounded-synthesis-20270102/ANSWER-SOURCES.json.

## RQ-PERF-001
Historisches kleines Profil: 99,46 % Konstruktions-/Step-/Digest-Zeit im Core-Step. Neuer sequenzieller CPU-Cache-V2-Vergleich: Median Laufzeit −17,96 % (5k) bzw. −18,31 % (10k), 6 exakte Vergleichspaare, 1.728 Tick- und 36 Vollzustands-Digests gleich. 5k Deadline-Verletzungen 10→12: Primärkriterium verfehlt.
Historisches Profil dirty, nur Aggregate. Neuer Cache-Adapter separat, keine kanonische Übernahme; 10k Deadline 1536→200, nicht null. 24 Arme, 6.144 Messticks; keine nachhaltige Echtzeit, CUDA, Energie-, allgemeine Speicherbandbreiten- oder Lernparität. Engineering, nicht EVID. Quellen: research/reports/rq-v5-cache-bounded-synthesis-20270102/ANSWER-SOURCES.json.

## RQ-LIFE-001
Der historische Vorläufer-Screen meldet 60/60 erfolgreiche Aufgabeninstanzen in 20 lokalen Armen, ebenso im gematchten Archiv; gleiche Endgewichtstatistik (Gewichtsspanne 0). Dies beantwortet echte sequenzielle Retention ausdrücklich noch nicht.
Dirty Quellen und nur gespeicherte Aggregate; unabhängige Task-Instanzen statt eines gemeinsam forttrainierten Netzes, keine Aussage zum Vergessen oder lebenslangem Lernen. Quellen: research/reports/rq-bounded-four-components-20270102/ANSWER-SOURCES.json.

## RQ-PROFILE-001
Im expliziten Profil-Komponenten-Screen unterscheiden sich die Auswahl-Digests: adaptiv 68/120 korrekt, low-exploration 67/120, high 53/120, shuffled 73/120. Adaptiv 120 berichtete Updates; je 3 Seeds. Kein Vorteil gegenüber Shuffle.
Dirty Quellstand, nur gespeicherte Armaggregate und Auswahl-Digests, keine einzelnen Entscheidungen/Originalspikes. Deterministische Komponente ohne SNN, keine Persönlichkeit oder Aussage über Bewusstsein; keine externe Replikation. Quellen: research/reports/rq-bounded-four-components-20270102/ANSWER-SOURCES.json.

## RQ-REG-001
Nominal: Aktivierung 0, Safety 1, Valenz 1. Chronischer Druck: Aktivierung 0,667, Safety 0, Valenz -1. Unbekannte Telemetrie: alle drei null/nicht verfügbar, Unsicherheit 0,964 statt 0,429. Alle 9 Snapshots lokal/historisch exakt gleich; mittlere Unsicherheit nachgerechnet.
Funktionale definierte Telemetriegrößen, keine emotionalen oder neuronalen Erlebenszustände. Dirty Quellen, drei Seeds, statische Komponenten-Snapshots ohne realen geschlossenen SNN-Regulationsnachweis. Quellen: research/reports/rq-bounded-four-components-20270102/ANSWER-SOURCES.json.

## RQ-TIER-002
CPU-Referenz je 3 Seeds: 128/1.024 Neuronen ohne 20-ms-Verletzung; 5k 8/768, 10k/25k/100k je 768/768. Cache V2: 5k 10→12, 10k 1536→200 verpasste Deadlines bei 17,96/18,31 % medianer Laufzeitreduktion. Größte endliche bestandene Referenzgröße 1.024; kein nachhaltiger 50-Hz-Nachweis.
Native CPU-Referenzgraphen (4 Kanten/Neuron), je 256 Messticks; Cache-V2 mit 24 Armen und exakter Vergleichsparität, aber vorab definierte Schwelle verfehlt. Durchsatz, Quantile, Ereignisse und RSS im Rohbericht; keine Energie-/Bandwidth-/CUDA-/Hochrechnung, keine Echtzeitgarantie. Engineering, nicht EVID. Quellen: research/reports/rq-v5-cache-bounded-synthesis-20270102/ANSWER-SOURCES.json.
