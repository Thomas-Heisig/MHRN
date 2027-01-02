# Bounded V8 / FLUT001 updates to working research answers

## RQ-LOGIC-001
V4a AND/OR/XOR je 576/576 A/B, V6/7 Robustheitsgrenze. V8: native XOR bei bekanntem Sensorausfall (Gain 4/n), A/B/C jeweils 576/576, 1.728/1.728 (12 neue Seeds), alle drei Lern-Negativkontrollen 0/1.728, alle Kriterien erfüllt. Ohne Gain C 0/576.
V8 gain aus vorab bekannter symmetrischer Sensorverfügbarkeit, nicht aus eigenen Spikes oder adaptivem Netzwerk. Worst-split-Verbesserung 48/47,67/48 vs native/fixed-high/shuffled, Holm-p=0,000732 je Vergleich. Vorstrukturierte Merkmale und externes Reward, kein autonomes System, CUDA, menschliche Review, EVID oder unabhängige externe Replikation. Frühere negative Befunde bleiben erhalten. Quellen: research/reports/rq-logic-v8-bounded-20270102/ANSWER-SOURCES.json.

## RQ-LOGIC-002
V2 Ausgabekanten-Plastizität positiv, Tie-Penalty allein ohne Vorteil; V5 Aktivitäts-Credit ohne Vorteil. V8: mit Encoder-Gain und nativem Output-Reward alle 1.728 Tests korrekt, learning-off, random-label und reward-yoked jeweils 0/1.728. Ursache der robusten Credit-Allokation bleibt einzugrenzen.
V8 testet Input-Verfügbarkeit, keine neue isolierte Credit-/Anti-Credit-Regel. Negative Kontrollen zeigen dass Gain allein nicht reicht. Vorstrukturierte XOR-Features, kein autonomes Lernen, keine CUDA, Review oder EVID. Quellen: research/reports/rq-logic-v8-bounded-20270102/ANSWER-SOURCES.json.
