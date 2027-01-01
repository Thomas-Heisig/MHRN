# EXP-LOCAL-EVAL004-20270101: Wissenschaftliche Zusammenfassung

Diese Zusammenfassung wird deterministisch aus Manifest, Workflow, DATA und — sofern vorhanden — dem AIRR aufgebaut. Zahlen und Formeln stammen aus den gespeicherten Laufdaten beziehungsweise dem deterministischen Statistics Engine; KI-Text bleibt davon getrennt.

## 1. Identifikation und Status

- Experimentstatus: `completed`
- Forschungsfrage: `RQ-EVAL-004`
- Hypothese: `H-EVAL-004-A`
- Protokoll: `active_scaling_v1`
- Durchlaeufe: `15`
- Seeds: `[20001, 20002, 20003]`
- Angeforderte Ticks: `32`
- Tickgebundene SNN-Läufe (PING/TEMP/5D): `32 .. 32` ausgeführte Ticks
- Tick-Vertrag: `SATISFIED`
- TIME-Ladder: Der angeforderte Endpunkt wird je Seed separat validiert; Zwischenstufen duerfen kleiner sein.
- Trial-/Regulationsprotokolle: Interne Versuchszyklen sind nicht mit `ticks_executed` gleichzusetzen und werden nicht in die SNN-Tickspanne eingerechnet.
- Laufmodus: `EXPLORATORY`
- Netzwerkmodus: `OFFLINE`

## 2. Semantische Konsistenz

- RQ/Condition-Pruefung: `NOT_AUTOMATICALLY_CLASSIFIED`
- Evidence Readiness: `BLOCKED_UNCLASSIFIED_SEMANTICS`
- Begründung: Keine automatische semantische Regel fuer diese RQ-Familie registriert.
- Beobachtete Conditions: `n100000, n1024, n128, n25000, n5000`

`DIRECT_MATCH` bezeichnet einen gezielten RQ-spezifischen Lauf. `CONTAINS_MATCH` bedeutet, dass die passende Teilstudie innerhalb einer Gesamtsuite enthalten ist; nur diese Teilstudie ist primaer fuer die registrierte RQ auszuwerten. `MISMATCH` blockiert die Nutzung als Evidenz fuer die registrierte Forschungsfrage, auch wenn die technische Ausfuehrung fehlerfrei war.

## 3. Ausfuehrungsparameter

- Titel: active_scaling_v1 — RQ-EVAL-004
- Bedingungen: n128; n1024; n5000; n25000; n100000
- Notizen: Wiederholung des registrierten historischen Plans EXP-EMP-20260910-028 (damals Koordinatenfehler, 0 Messarme); aktuelle Adresskodierung base256 korrigiert, keine neue Änderung. Seeds 20001–20003, fünf Größen, 32 interne Ticks (UI-Metadatum 32, historisch null). Serielle CPU-Messung, 1200s Sicherheitsbudget.
- Konfiguration: `F:\MHRN\configs\learning_experiment.yaml`
- Config SHA-256: `6f6cd457caf6216c286fee47ef03b529a0b496ed2dd53ee96b85d3b51e7b3a1c`
- Git Commit: `b29020a7bbb47a0debb3812cd59c00a281464194`
- Git dirty: `True`
- Runtime: `56.62755059986375` s

## 4. Deterministische Formeln

Die im Bericht verwendeten deskriptiven Groessen sind:

- Mittelwert: `mean(x) = (1/n) * sum_i x_i`
- Populationsstandardabweichung: `sigma = sqrt((1/n) * sum_i (x_i - mean(x))^2)`
- Absolute Differenz: `Delta_x = mean(x_B) - mean(x_A)`
- Verhältnis: `R_x = mean(x_B) / mean(x_A)` fuer `mean(x_A) != 0`
- Inter-Spike-Intervall: `ISI_i = t_(i+1) - t_i`

Diese Formeln sind deskriptiv. Ohne registrierten Inferenztest, unabhaengige Stichprobenannahme und passende Versuchsplanung werden daraus keine Signifikanz- oder Kausalbehauptungen abgeleitet.

## 5. Ergebnisse nach Bedingung

| Condition | n | Seeds | Ticks mean | Spikes mean | Syn. events mean | Aktivierte Neuronen mean | Recurrent events mean | Propagation depth mean |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| n100000 | 3 | 20001,20002,20003 | 32 | 1556.67 | — | — | — | — |
| n1024 | 3 | 20001,20002,20003 | 32 | 1035.33 | — | — | — | — |
| n128 | 3 | 20001,20002,20003 | 32 | 329.667 | — | — | — | — |
| n25000 | 3 | 20001,20002,20003 | 32 | 1504.67 | — | — | — | — |
| n5000 | 3 | 20001,20002,20003 | 32 | 1376 | — | — | — | — |

**Wichtig:** `—` bedeutet in dieser Tabelle ausschließlich, dass die jeweilige SNN-Metrik für diese Bedingung nicht definiert oder nicht erhoben wird. Es bedeutet **nicht**, dass für die Bedingung keine DATA vorliegen. Protokollspezifische Messwerte werden direkt darunter ausgewiesen.

### 5.1 Protokollspezifische Metrikabdeckung

| Condition | zusätzliche numerische Mittelwerte |
| --- | --- |
| n100000 | `construction_seconds=3.67829`; `events_processed=5127`; `neuron_updates_per_second=288950`; `neurons=100000`; `rss_after_build_bytes=7.19823e+08`; `rss_after_run_bytes=7.6503e+08`; `step_seconds=11.0907`; `synapses=400000`; `ticks_per_second=2.8895` |
| n1024 | `construction_seconds=0.0199502`; `events_processed=3610.67`; `neuron_updates_per_second=470454`; `neurons=1024`; `rss_after_build_bytes=6.41445e+08`; `rss_after_run_bytes=6.41757e+08`; `step_seconds=0.0700204`; `synapses=4096`; `ticks_per_second=459.428` |
| n128 | `construction_seconds=0.00247047`; `events_processed=1292`; `neuron_updates_per_second=421209`; `neurons=128`; `rss_after_build_bytes=6.46765e+08`; `rss_after_run_bytes=6.41177e+08`; `step_seconds=0.0101466`; `synapses=512`; `ticks_per_second=3290.7` |
| n25000 | `construction_seconds=1.32705`; `events_processed=4973`; `neuron_updates_per_second=387295`; `neurons=25000`; `rss_after_build_bytes=5.63035e+08`; `rss_after_run_bytes=5.56298e+08`; `step_seconds=2.06922`; `synapses=100000`; `ticks_per_second=15.4918` |
| n5000 | `construction_seconds=0.0911985`; `events_processed=4580.33`; `neuron_updates_per_second=378193`; `neurons=5000`; `rss_after_build_bytes=6.53432e+08`; `rss_after_run_bytes=6.35853e+08`; `step_seconds=0.495917`; `synapses=20000`; `ticks_per_second=75.6386` |

#### Primäre und weitere boolesche Endpunkte

| Condition | Outcome | n | true | false | all_true |
| --- | --- | ---: | ---: | ---: | --- |
| n100000 | `coordinate_repair_not_nd_migration` | 3 | 3 | 0 | True |
| n100000 | `finite_state` | 3 | 3 | 0 | True |
| n1024 | `coordinate_repair_not_nd_migration` | 3 | 3 | 0 | True |
| n1024 | `finite_state` | 3 | 3 | 0 | True |
| n128 | `coordinate_repair_not_nd_migration` | 3 | 3 | 0 | True |
| n128 | `finite_state` | 3 | 3 | 0 | True |
| n25000 | `coordinate_repair_not_nd_migration` | 3 | 3 | 0 | True |
| n25000 | `finite_state` | 3 | 3 | 0 | True |
| n5000 | `coordinate_repair_not_nd_migration` | 3 | 3 | 0 | True |
| n5000 | `finite_state` | 3 | 3 | 0 | True |

## 6. Einzelne Läufe

| Seed | Condition | Ticks | Spikes | Syn. events | Aktivierte Neuronen | Recurrent events | Depth | Runtime error |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 20001 | n128 | 32 | 312 | — | — | — | — | — |
| 20001 | n1024 | 32 | 1065 | — | — | — | — | — |
| 20001 | n5000 | 32 | 1364 | — | — | — | — | — |
| 20001 | n25000 | 32 | 1475 | — | — | — | — | — |
| 20001 | n100000 | 32 | 1551 | — | — | — | — | — |
| 20002 | n128 | 32 | 334 | — | — | — | — | — |
| 20002 | n1024 | 32 | 1166 | — | — | — | — | — |
| 20002 | n5000 | 32 | 1505 | — | — | — | — | — |
| 20002 | n25000 | 32 | 1557 | — | — | — | — | — |
| 20002 | n100000 | 32 | 1560 | — | — | — | — | — |
| 20003 | n128 | 32 | 343 | — | — | — | — | — |
| 20003 | n1024 | 32 | 875 | — | — | — | — | — |
| 20003 | n5000 | 32 | 1259 | — | — | — | — | — |
| 20003 | n25000 | 32 | 1482 | — | — | — | — | — |
| 20003 | n100000 | 32 | 1559 | — | — | — | — | — |

## 7. Reproduzierbarkeit und Provenienz

Identische Ausgaben ueber mehrere Seeds dokumentieren reproduzierbare Modelltrajektorien unter diesen Bedingungen. Sie sind nicht automatisch statistisch unabhaengige Replikate. State-Digests sind Integritaets-/Identitaetsmarker und keine metrischen Zustandsabstaende.

Deterministische Statistikdatei: `analysis/statistics.json`

## 8. AI Research Report

- AIRR Status: `unavailable`
- Wissenschaftliche Evidenz durch KI: `false`
- Human Review: `PENDING`

## 9. Artefakte

- `analysis/ai_packet.json`
- `analysis/ai_packet_digest.json`
- `analysis/statistics.json`
- `DATA/current_run.json`
- `DATA/raw/run-0000-n128-seed-20001.json.gz`
- `DATA/raw/run-0001-n1024-seed-20001.json.gz`
- `DATA/raw/run-0002-n5000-seed-20001.json.gz`
- `DATA/raw/run-0003-n25000-seed-20001.json.gz`
- `DATA/raw/run-0004-n100000-seed-20001.json.gz`
- `DATA/raw/run-0005-n128-seed-20002.json.gz`
- `DATA/raw/run-0006-n1024-seed-20002.json.gz`
- `DATA/raw/run-0007-n5000-seed-20002.json.gz`
- `DATA/raw/run-0008-n25000-seed-20002.json.gz`
- `DATA/raw/run-0009-n100000-seed-20002.json.gz`
- `DATA/raw/run-0010-n128-seed-20003.json.gz`
- `DATA/raw/run-0011-n1024-seed-20003.json.gz`
- `DATA/raw/run-0012-n5000-seed-20003.json.gz`
- `DATA/raw/run-0013-n25000-seed-20003.json.gz`
- `DATA/raw/run-0014-n100000-seed-20003.json.gz`
- `DATA/runs_compact.json`
- `DATA/runs_index.json`
- `manifest.json`
- `report.md`
- `workflow.json`

## 10. Wissenschaftliche Grenze und Schlussfolgerung

Die technischen Laufdaten duerfen deskriptiv ausgewertet werden. Eine Hypothese gilt dadurch nicht automatisch als bestaetigt oder widerlegt. Kausale Aussagen sind nur fuer explizit kontrollierte Interventionen und nur innerhalb des simulierten Systems zulaessig; biologische Generalisierung erfordert zusaetzliche Evidenz. Die KI-Auswertung ist post-hoc und besitzt keine Evidenzfreigabe.

**Gesamtstatus:** technische Ausfuehrung `completed`, Tick-Vertrag `SATISFIED`, semantische Zuordnung `NOT_AUTOMATICALLY_CLASSIFIED`, wissenschaftliche Evidenz `false` bis zur menschlichen Review/Freigabe.
