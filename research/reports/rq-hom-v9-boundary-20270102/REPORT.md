# Bounded V9 / FLUT002 working answers

## RQ-HOM-001
Drei native CPU-Versuche (20 Hz): HOM001 32 Zellen -76,62/60,89 %, HOM002 128 -74,83/59,86 %, HOM003 128 rekurrent -73,00/58,91 % Zielfehler vs fixed/yoked. V8 Metadaten-Gain XOR 1.728/1.728; V9 Spike-Pufferung 1.692/1.728, Output-Grenze bei einem Seed.
HOM001-003 kleine separate Rate-Control-Netze. V9 Gain aus tatsächlich beobachteten Sensor-Spikes, nicht vorgegebener Maske, aber explizite Regel mit frischem Replay; keine endogene oder kontinuierliche Selbstregelung. Ursache Ausgabestille nicht getestet. Kein Nachweis autonomer Aktivität, CUDA, Replikation, Review oder EVID. Quellen: research/reports/rq-hom-v9-boundary-20270102/ANSWER-SOURCES.json.
