# EXP-LOCAL-MEM002-20270101: Wissenschaftliche Zusammenfassung

Diese Zusammenfassung wird deterministisch aus Manifest, Workflow, DATA und — sofern vorhanden — dem AIRR aufgebaut. Zahlen und Formeln stammen aus den gespeicherten Laufdaten beziehungsweise dem deterministischen Statistics Engine; KI-Text bleibt davon getrennt.

## 1. Identifikation und Status

- Experimentstatus: `completed`
- Forschungsfrage: `RQ-MEM-002`
- Hypothese: `H-MEM-002-A`
- Protokoll: `memory_delayed_information_v1`
- Durchlaeufe: `12`
- Seeds: `[101, 102, 103]`
- Angeforderte Ticks: `48`
- Tickgebundene SNN-Läufe (PING/TEMP/5D): `nicht direkt messbar .. nicht direkt messbar` ausgeführte Ticks
- Tick-Vertrag: `NOT_APPLICABLE`
- TIME-Ladder: Der angeforderte Endpunkt wird je Seed separat validiert; Zwischenstufen duerfen kleiner sein.
- Trial-/Regulationsprotokolle: Interne Versuchszyklen sind nicht mit `ticks_executed` gleichzusetzen und werden nicht in die SNN-Tickspanne eingerechnet.
- Laufmodus: `EXPLORATORY`
- Netzwerkmodus: `OFFLINE`

## 2. Semantische Konsistenz

- RQ/Condition-Pruefung: `NOT_AUTOMATICALLY_CLASSIFIED`
- Evidence Readiness: `BLOCKED_UNCLASSIFIED_SEMANTICS`
- Begründung: Keine automatische semantische Regel fuer diese RQ-Familie registriert.
- Beobachtete Conditions: `memory_read_off, memory_read_write, memory_time_shuffled, memory_write_off`

`DIRECT_MATCH` bezeichnet einen gezielten RQ-spezifischen Lauf. `CONTAINS_MATCH` bedeutet, dass die passende Teilstudie innerhalb einer Gesamtsuite enthalten ist; nur diese Teilstudie ist primaer fuer die registrierte RQ auszuwerten. `MISMATCH` blockiert die Nutzung als Evidenz fuer die registrierte Forschungsfrage, auch wenn die technische Ausfuehrung fehlerfrei war.

## 3. Ausfuehrungsparameter

- Titel: memory_delayed_information_v1 — RQ-MEM-002
- Bedingungen: memory_read_write; memory_read_off; memory_write_off; memory_time_shuffled
- Notizen: Technische Wiederholung von EXP-EMP-20260910-016, Seeds 101–103, 24 Cue-Trials je Bedingung, Delay8. UI-Tickwert 48 nur Metadatum (historisch null, Runner nicht tickgebunden). Keine SNN-Lernaussage.
- Konfiguration: `F:\MHRN\configs\learning_experiment.yaml`
- Config SHA-256: `6f6cd457caf6216c286fee47ef03b529a0b496ed2dd53ee96b85d3b51e7b3a1c`
- Git Commit: `b29020a7bbb47a0debb3812cd59c00a281464194`
- Git dirty: `True`
- Runtime: `0.14041450014337897` s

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
| memory_read_off | 3 | 101,102,103 | — | — | — | — | — | — |
| memory_read_write | 3 | 101,102,103 | — | — | — | — | — | — |
| memory_time_shuffled | 3 | 101,102,103 | — | — | — | — | — | — |
| memory_write_off | 3 | 101,102,103 | — | — | — | — | — | — |

**Wichtig:** `—` bedeutet in dieser Tabelle ausschließlich, dass die jeweilige SNN-Metrik für diese Bedingung nicht definiert oder nicht erhoben wird. Es bedeutet **nicht**, dass für die Bedingung keine DATA vorliegen. Protokollspezifische Messwerte werden direkt darunter ausgewiesen.

### 5.1 Protokollspezifische Metrikabdeckung

| Condition | zusätzliche numerische Mittelwerte |
| --- | --- |
| memory_read_off | `accuracy=0.416667`; `correct=10`; `delay_ticks=8`; `retrievals=0`; `trials=24` |
| memory_read_write | `accuracy=1`; `correct=24`; `delay_ticks=8`; `retrievals=24`; `trials=24` |
| memory_time_shuffled | `accuracy=0.486111`; `correct=11.6667`; `delay_ticks=8`; `retrievals=23`; `trials=24` |
| memory_write_off | `accuracy=0.416667`; `correct=10`; `delay_ticks=8`; `retrievals=0`; `trials=24` |

#### Primäre und weitere boolesche Endpunkte

| Condition | Outcome | n | true | false | all_true |
| --- | --- | ---: | ---: | ---: | --- |
| memory_read_off | `independent_seed` | 3 | 3 | 0 | True |
| memory_read_off | `read_enabled` | 3 | 0 | 3 | False |
| memory_read_off | `scientific_evidence` | 3 | 0 | 3 | False |
| memory_read_off | `snn_involved` | 3 | 0 | 3 | False |
| memory_read_off | `target_leakage` | 3 | 0 | 3 | False |
| memory_read_off | `write_enabled` | 3 | 3 | 0 | True |
| memory_read_write | `independent_seed` | 3 | 3 | 0 | True |
| memory_read_write | `read_enabled` | 3 | 3 | 0 | True |
| memory_read_write | `scientific_evidence` | 3 | 0 | 3 | False |
| memory_read_write | `snn_involved` | 3 | 0 | 3 | False |
| memory_read_write | `target_leakage` | 3 | 0 | 3 | False |
| memory_read_write | `write_enabled` | 3 | 3 | 0 | True |
| memory_time_shuffled | `independent_seed` | 3 | 3 | 0 | True |
| memory_time_shuffled | `read_enabled` | 3 | 3 | 0 | True |
| memory_time_shuffled | `scientific_evidence` | 3 | 0 | 3 | False |
| memory_time_shuffled | `snn_involved` | 3 | 0 | 3 | False |
| memory_time_shuffled | `target_leakage` | 3 | 0 | 3 | False |
| memory_time_shuffled | `write_enabled` | 3 | 3 | 0 | True |
| memory_write_off | `independent_seed` | 3 | 3 | 0 | True |
| memory_write_off | `read_enabled` | 3 | 3 | 0 | True |
| memory_write_off | `scientific_evidence` | 3 | 0 | 3 | False |
| memory_write_off | `snn_involved` | 3 | 0 | 3 | False |
| memory_write_off | `target_leakage` | 3 | 0 | 3 | False |
| memory_write_off | `write_enabled` | 3 | 0 | 3 | False |

## 6. Einzelne Läufe

| Seed | Condition | Ticks | Spikes | Syn. events | Aktivierte Neuronen | Recurrent events | Depth | Runtime error |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 101 | memory_read_write | — | — | — | — | — | — | — |
| 101 | memory_read_off | — | — | — | — | — | — | — |
| 101 | memory_write_off | — | — | — | — | — | — | — |
| 101 | memory_time_shuffled | — | — | — | — | — | — | — |
| 102 | memory_read_write | — | — | — | — | — | — | — |
| 102 | memory_read_off | — | — | — | — | — | — | — |
| 102 | memory_write_off | — | — | — | — | — | — | — |
| 102 | memory_time_shuffled | — | — | — | — | — | — | — |
| 103 | memory_read_write | — | — | — | — | — | — | — |
| 103 | memory_read_off | — | — | — | — | — | — | — |
| 103 | memory_write_off | — | — | — | — | — | — | — |
| 103 | memory_time_shuffled | — | — | — | — | — | — | — |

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
- `DATA/raw/run-0000-memory_read_write-seed-101.json.gz`
- `DATA/raw/run-0001-memory_read_off-seed-101.json.gz`
- `DATA/raw/run-0002-memory_write_off-seed-101.json.gz`
- `DATA/raw/run-0003-memory_time_shuffled-seed-101.json.gz`
- `DATA/raw/run-0004-memory_read_write-seed-102.json.gz`
- `DATA/raw/run-0005-memory_read_off-seed-102.json.gz`
- `DATA/raw/run-0006-memory_write_off-seed-102.json.gz`
- `DATA/raw/run-0007-memory_time_shuffled-seed-102.json.gz`
- `DATA/raw/run-0008-memory_read_write-seed-103.json.gz`
- `DATA/raw/run-0009-memory_read_off-seed-103.json.gz`
- `DATA/raw/run-0010-memory_write_off-seed-103.json.gz`
- `DATA/raw/run-0011-memory_time_shuffled-seed-103.json.gz`
- `DATA/runs_compact.json`
- `DATA/runs_index.json`
- `manifest.json`
- `report.md`
- `workflow.json`

## 10. Wissenschaftliche Grenze und Schlussfolgerung

Die technischen Laufdaten duerfen deskriptiv ausgewertet werden. Eine Hypothese gilt dadurch nicht automatisch als bestaetigt oder widerlegt. Kausale Aussagen sind nur fuer explizit kontrollierte Interventionen und nur innerhalb des simulierten Systems zulaessig; biologische Generalisierung erfordert zusaetzliche Evidenz. Die KI-Auswertung ist post-hoc und besitzt keine Evidenzfreigabe.

**Gesamtstatus:** technische Ausfuehrung `completed`, Tick-Vertrag `NOT_APPLICABLE`, semantische Zuordnung `NOT_AUTOMATICALLY_CLASSIFIED`, wissenschaftliche Evidenz `false` bis zur menschlichen Review/Freigabe.
