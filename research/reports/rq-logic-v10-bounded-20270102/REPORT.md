# Bounded V10 / FLUT003 working answers

## RQ-LOGIC-001
V4a AND/OR/XOR 576/576 A/B; V8 mit Ausfallprofil 1.728/1.728, V9 mit Spike-Replay 1.692/1.728 (negativer Verbund). V10 mit vorher beobachteten nativen Spikes und zeitlich ausstehenden Ereignissen: 1.728/1.728 XOR, 12/12 Seeds, alle vorab festgelegten Kriterien erfüllt.
V10 ein durchgehender nativer 15-Tick-Lauf je Episode, 75.264 Signaltransaktionen; kein Replay innerhalb der Episode, explizite Gain-Regel und entworfene Merkmale, externer Reward. Kein autonomes Gatter, gelernte Gain-Regel, durchgehender Zustand über Episoden, beliebige Topologie, CUDA, Human Review, neuer EVID oder externe Replikation. Quellen: research/reports/rq-logic-v10-bounded-20270102/ANSWER-SOURCES.json.

## RQ-LOGIC-002
V2 Ausgabekanten-Plastizität positiv, Tie-Penalty allein ohne Vorteil, V5 Aktivitäts-Credit ohne Vorteil. V10 kontinuierliche Signal-Gain-Regel plus native Output-Rewards: 1.728/1.728, drei Negativkontrollen je 0/1.728. V9 36 Stille-Fehler, nicht revidiert.
V10 kein isolierter Creditvergleich und keine gelernte Gain-Regel; engineered XOR-Netz, 895.162 native Updates exakt nachgerechnet. Kein autonomes System, CUDA, Human Review oder EVID. Quellen: research/reports/rq-logic-v10-bounded-20270102/ANSWER-SOURCES.json.
