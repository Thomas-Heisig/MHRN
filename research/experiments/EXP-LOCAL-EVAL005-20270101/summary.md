# EXP-LOCAL-EVAL005-20270101: Wissenschaftliche Zusammenfassung

Diese Zusammenfassung wird deterministisch aus Manifest, Workflow, DATA und — sofern vorhanden — dem AIRR aufgebaut. Zahlen und Formeln stammen aus den gespeicherten Laufdaten beziehungsweise dem deterministischen Statistics Engine; KI-Text bleibt davon getrennt.

## 1. Identifikation und Status

- Experimentstatus: `completed`
- Forschungsfrage: `RQ-EVAL-005`
- Hypothese: `H-EVAL-005-A`
- Protokoll: `active_scaling_v2`
- Durchlaeufe: `15`
- Seeds: `[21001, 21002, 21003]`
- Angeforderte Ticks: `1000`
- Tickgebundene SNN-Läufe (PING/TEMP/5D): `32 .. 32` ausgeführte Ticks
- Tick-Vertrag: `VIOLATED`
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

- Titel: active_scaling_v2 — RQ-EVAL-005
- Bedingungen: n128; n1024; n5000; n25000; n100000
- Notizen: Wiederholung des historischen EXP-BATCH-20260914074039-82, Seeds 21001–21003, fünf Größen, je 32 interne Ticks (UI-Metadatum 1000 wie historisch). Serielle CPU-Messung, keine Lern- oder CUDA-Aussage.
- Konfiguration: `F:\MHRN\configs\learning_experiment.yaml`
- Config SHA-256: `6f6cd457caf6216c286fee47ef03b529a0b496ed2dd53ee96b85d3b51e7b3a1c`
- Git Commit: `b29020a7bbb47a0debb3812cd59c00a281464194`
- Git dirty: `True`
- Runtime: `56.62160399998538` s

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
| n100000 | 3 | 21001,21002,21003 | 32 | 1560 | — | — | — | — |
| n1024 | 3 | 21001,21002,21003 | 32 | 1128.33 | — | — | — | — |
| n128 | 3 | 21001,21002,21003 | 32 | 319 | — | — | — | — |
| n25000 | 3 | 21001,21002,21003 | 32 | 1560 | — | — | — | — |
| n5000 | 3 | 21001,21002,21003 | 32 | 1452 | — | — | — | — |

**Wichtig:** `—` bedeutet in dieser Tabelle ausschließlich, dass die jeweilige SNN-Metrik für diese Bedingung nicht definiert oder nicht erhoben wird. Es bedeutet **nicht**, dass für die Bedingung keine DATA vorliegen. Protokollspezifische Messwerte werden direkt darunter ausgewiesen.

### 5.1 Protokollspezifische Metrikabdeckung

| Condition | zusätzliche numerische Mittelwerte |
| --- | --- |
| n100000 | `construction_seconds=3.71796`; `events_processed=5128`; `neuron_updates_per_second=302767`; `neurons=100000`; `rss_after_build_bytes=7.22564e+08`; `rss_after_run_bytes=7.65549e+08`; `step_seconds=10.5757`; `synapses=400000`; `ticks_per_second=3.02767` |
| n1024 | `construction_seconds=0.0185622`; `events_processed=3959.67`; `neuron_updates_per_second=465973`; `neurons=1024`; `rss_after_build_bytes=6.33864e+08`; `rss_after_run_bytes=6.34133e+08`; `step_seconds=0.0705576`; `synapses=4096`; `ticks_per_second=455.052` |
| n128 | `construction_seconds=0.330502`; `events_processed=1238.33`; `neuron_updates_per_second=499932`; `neurons=128`; `rss_after_build_bytes=6.33564e+08`; `rss_after_run_bytes=6.33646e+08`; `step_seconds=0.00820293`; `synapses=512`; `ticks_per_second=3905.72` |
| n25000 | `construction_seconds=1.247`; `events_processed=5128`; `neuron_updates_per_second=357401`; `neurons=25000`; `rss_after_build_bytes=5.78815e+08`; `rss_after_run_bytes=5.75035e+08`; `step_seconds=2.28234`; `synapses=100000`; `ticks_per_second=14.296` |
| n5000 | `construction_seconds=0.205155`; `events_processed=4832.67`; `neuron_updates_per_second=407244`; `neurons=5000`; `rss_after_build_bytes=6.29297e+08`; `rss_after_run_bytes=6.24873e+08`; `step_seconds=0.395721`; `synapses=20000`; `ticks_per_second=81.4488` |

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
| 21001 | n128 | 32 | 318 | — | — | — | — | — |
| 21001 | n1024 | 32 | 1187 | — | — | — | — | — |
| 21001 | n5000 | 32 | 1492 | — | — | — | — | — |
| 21001 | n25000 | 32 | 1560 | — | — | — | — | — |
| 21001 | n100000 | 32 | 1560 | — | — | — | — | — |
| 21002 | n128 | 32 | 318 | — | — | — | — | — |
| 21002 | n1024 | 32 | 1139 | — | — | — | — | — |
| 21002 | n5000 | 32 | 1522 | — | — | — | — | — |
| 21002 | n25000 | 32 | 1560 | — | — | — | — | — |
| 21002 | n100000 | 32 | 1560 | — | — | — | — | — |
| 21003 | n128 | 32 | 321 | — | — | — | — | — |
| 21003 | n1024 | 32 | 1059 | — | — | — | — | — |
| 21003 | n5000 | 32 | 1342 | — | — | — | — | — |
| 21003 | n25000 | 32 | 1560 | — | — | — | — | — |
| 21003 | n100000 | 32 | 1560 | — | — | — | — | — |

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
- `DATA/raw/run-0000-n128-seed-21001.json.gz`
- `DATA/raw/run-0001-n1024-seed-21001.json.gz`
- `DATA/raw/run-0002-n5000-seed-21001.json.gz`
- `DATA/raw/run-0003-n25000-seed-21001.json.gz`
- `DATA/raw/run-0004-n100000-seed-21001.json.gz`
- `DATA/raw/run-0005-n128-seed-21002.json.gz`
- `DATA/raw/run-0006-n1024-seed-21002.json.gz`
- `DATA/raw/run-0007-n5000-seed-21002.json.gz`
- `DATA/raw/run-0008-n25000-seed-21002.json.gz`
- `DATA/raw/run-0009-n100000-seed-21002.json.gz`
- `DATA/raw/run-0010-n128-seed-21003.json.gz`
- `DATA/raw/run-0011-n1024-seed-21003.json.gz`
- `DATA/raw/run-0012-n5000-seed-21003.json.gz`
- `DATA/raw/run-0013-n25000-seed-21003.json.gz`
- `DATA/raw/run-0014-n100000-seed-21003.json.gz`
- `DATA/runs_compact.json`
- `DATA/runs_index.json`
- `manifest.json`
- `report.md`
- `workflow.json`

## 10. Wissenschaftliche Grenze und Schlussfolgerung

Die technischen Laufdaten duerfen deskriptiv ausgewertet werden. Eine Hypothese gilt dadurch nicht automatisch als bestaetigt oder widerlegt. Kausale Aussagen sind nur fuer explizit kontrollierte Interventionen und nur innerhalb des simulierten Systems zulaessig; biologische Generalisierung erfordert zusaetzliche Evidenz. Die KI-Auswertung ist post-hoc und besitzt keine Evidenzfreigabe.

**Gesamtstatus:** technische Ausfuehrung `completed`, Tick-Vertrag `VIOLATED`, semantische Zuordnung `NOT_AUTOMATICALLY_CLASSIFIED`, wissenschaftliche Evidenz `false` bis zur menschlichen Review/Freigabe.
