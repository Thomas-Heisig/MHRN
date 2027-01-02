# Bounded V9 / FLUT002 working answers

## RQ-LOGIC-001
V4a AND/OR/XOR 576/576 A/B, V8 bekanntes Ausfallprofil 1.728/1.728. V9 tatsächliche Sensor-Spikes und Replay: 1.692/1.728 (97,92 %), 11/12 Seeds perfekt, Seed43108 36/48 je A/B/C. Signifikante Worst-split-Vorteile, aber primäre Robustheitsschwelle A/B nicht erfüllt.
V9 kausal beobachtete 75.264 Input-/Replay-Paare exakt, expliziter Gain, vorstrukturierte Merkmale und Reward. 36 falsche 01-Fälle ausschließlich Output-Stille trotz Hidden-Aktivität; Ursache nicht kausal getestet. V8 positive und vorige negative Ergebnisse getrennt erhalten. Kein kontinuierliches oder autonomes Lernen, CUDA, Human Review, neuer EVID oder externe Replikation. Quellen: research/reports/rq-logic-v9-bounded-20270102/ANSWER-SOURCES.json.

## RQ-LOGIC-002
V2 Ausgabekanten-Plastizität positiv, Tie-Penalty allein ohne Vorteil, V5 Aktivitäts-Credit ohne Vorteil. V8 Gain+Reward 1.728/1.728. V9 beobachtete Spikes 1.692/1.728, 36 Ausgabefehler trotz Hidden-Feature, Negativkontrollen 0/1.728. Robuste Credit-Allokation offen.
V9 kein isolierter Creditvergleich; prospektive Readout-Rekrutierung separat prüfen. Kein Vorwurf einer bestimmten Lernregel ohne Kausalintervention; kein autonomes System, CUDA, Human Review oder EVID. Quellen: research/reports/rq-logic-v9-bounded-20270102/ANSWER-SOURCES.json.
