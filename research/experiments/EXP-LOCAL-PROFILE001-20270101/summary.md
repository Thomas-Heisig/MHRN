# EXP-LOCAL-PROFILE001-20270101: Wissenschaftliche Zusammenfassung

Diese Zusammenfassung wird deterministisch aus Manifest, Workflow, DATA und — sofern vorhanden — dem AIRR aufgebaut. Zahlen und Formeln stammen aus den gespeicherten Laufdaten beziehungsweise dem deterministischen Statistics Engine; KI-Text bleibt davon getrennt.

## 1. Identifikation und Status

- Experimentstatus: `completed`
- Forschungsfrage: `RQ-PROFILE-001`
- Hypothese: `H-PROFILE-001-A`
- Protokoll: `behavior_profile_control_v1`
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
- Beobachtete Conditions: `adaptive, fixed_high_exploration, fixed_low_exploration, shuffled_profile`

`DIRECT_MATCH` bezeichnet einen gezielten RQ-spezifischen Lauf. `CONTAINS_MATCH` bedeutet, dass die passende Teilstudie innerhalb einer Gesamtsuite enthalten ist; nur diese Teilstudie ist primaer fuer die registrierte RQ auszuwerten. `MISMATCH` blockiert die Nutzung als Evidenz fuer die registrierte Forschungsfrage, auch wenn die technische Ausfuehrung fehlerfrei war.

## 3. Ausfuehrungsparameter

- Titel: behavior_profile_control_v1 — RQ-PROFILE-001
- Bedingungen: fixed_low_exploration; fixed_high_exploration; adaptive; shuffled_profile
- Notizen: Technische Wiederholung von EXP-EMP-20260910-018; Seeds 101–103, vier registrierte Bedingungen. UI-Tickwert 48 nur Metadatum (historisch null). Keine automatische Evidenzfreigabe.
- Konfiguration: `F:\MHRN\configs\learning_experiment.yaml`
- Config SHA-256: `6f6cd457caf6216c286fee47ef03b529a0b496ed2dd53ee96b85d3b51e7b3a1c`
- Git Commit: `b29020a7bbb47a0debb3812cd59c00a281464194`
- Git dirty: `True`
- Runtime: `0.018224500119686127` s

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
| adaptive | 3 | 101,102,103 | — | — | — | — | — | — |
| fixed_high_exploration | 3 | 101,102,103 | — | — | — | — | — | — |
| fixed_low_exploration | 3 | 101,102,103 | — | — | — | — | — | — |
| shuffled_profile | 3 | 101,102,103 | — | — | — | — | — | — |

**Wichtig:** `—` bedeutet in dieser Tabelle ausschließlich, dass die jeweilige SNN-Metrik für diese Bedingung nicht definiert oder nicht erhoben wird. Es bedeutet **nicht**, dass für die Bedingung keine DATA vorliegen. Protokollspezifische Messwerte werden direkt darunter ausgewiesen.

### 5.1 Protokollspezifische Metrikabdeckung

| Condition | zusätzliche numerische Mittelwerte |
| --- | --- |
| adaptive | `accuracy=0.566667`; `correct=22.6667`; `trials=40`; `update_count=40` |
| fixed_high_exploration | `accuracy=0.441667`; `correct=17.6667`; `trials=40`; `update_count=0` |
| fixed_low_exploration | `accuracy=0.558333`; `correct=22.3333`; `trials=40`; `update_count=0` |
| shuffled_profile | `accuracy=0.608333`; `correct=24.3333`; `trials=40`; `update_count=0` |

#### Primäre und weitere boolesche Endpunkte

| Condition | Outcome | n | true | false | all_true |
| --- | --- | ---: | ---: | ---: | --- |
| adaptive | `psychological_personality_claim` | 3 | 0 | 3 | False |
| adaptive | `scientific_evidence` | 3 | 0 | 3 | False |
| adaptive | `snn_involved` | 3 | 0 | 3 | False |
| fixed_high_exploration | `psychological_personality_claim` | 3 | 0 | 3 | False |
| fixed_high_exploration | `scientific_evidence` | 3 | 0 | 3 | False |
| fixed_high_exploration | `snn_involved` | 3 | 0 | 3 | False |
| fixed_low_exploration | `psychological_personality_claim` | 3 | 0 | 3 | False |
| fixed_low_exploration | `scientific_evidence` | 3 | 0 | 3 | False |
| fixed_low_exploration | `snn_involved` | 3 | 0 | 3 | False |
| shuffled_profile | `psychological_personality_claim` | 3 | 0 | 3 | False |
| shuffled_profile | `scientific_evidence` | 3 | 0 | 3 | False |
| shuffled_profile | `snn_involved` | 3 | 0 | 3 | False |

## 6. Einzelne Läufe

| Seed | Condition | Ticks | Spikes | Syn. events | Aktivierte Neuronen | Recurrent events | Depth | Runtime error |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 101 | fixed_low_exploration | — | — | — | — | — | — | — |
| 101 | fixed_high_exploration | — | — | — | — | — | — | — |
| 101 | adaptive | — | — | — | — | — | — | — |
| 101 | shuffled_profile | — | — | — | — | — | — | — |
| 102 | fixed_low_exploration | — | — | — | — | — | — | — |
| 102 | fixed_high_exploration | — | — | — | — | — | — | — |
| 102 | adaptive | — | — | — | — | — | — | — |
| 102 | shuffled_profile | — | — | — | — | — | — | — |
| 103 | fixed_low_exploration | — | — | — | — | — | — | — |
| 103 | fixed_high_exploration | — | — | — | — | — | — | — |
| 103 | adaptive | — | — | — | — | — | — | — |
| 103 | shuffled_profile | — | — | — | — | — | — | — |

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
- `DATA/raw/run-0000-fixed_low_exploration-seed-101.json.gz`
- `DATA/raw/run-0001-fixed_high_exploration-seed-101.json.gz`
- `DATA/raw/run-0002-adaptive-seed-101.json.gz`
- `DATA/raw/run-0003-shuffled_profile-seed-101.json.gz`
- `DATA/raw/run-0004-fixed_low_exploration-seed-102.json.gz`
- `DATA/raw/run-0005-fixed_high_exploration-seed-102.json.gz`
- `DATA/raw/run-0006-adaptive-seed-102.json.gz`
- `DATA/raw/run-0007-shuffled_profile-seed-102.json.gz`
- `DATA/raw/run-0008-fixed_low_exploration-seed-103.json.gz`
- `DATA/raw/run-0009-fixed_high_exploration-seed-103.json.gz`
- `DATA/raw/run-0010-adaptive-seed-103.json.gz`
- `DATA/raw/run-0011-shuffled_profile-seed-103.json.gz`
- `DATA/runs_compact.json`
- `DATA/runs_index.json`
- `manifest.json`
- `report.md`
- `workflow.json`

## 10. Wissenschaftliche Grenze und Schlussfolgerung

Die technischen Laufdaten duerfen deskriptiv ausgewertet werden. Eine Hypothese gilt dadurch nicht automatisch als bestaetigt oder widerlegt. Kausale Aussagen sind nur fuer explizit kontrollierte Interventionen und nur innerhalb des simulierten Systems zulaessig; biologische Generalisierung erfordert zusaetzliche Evidenz. Die KI-Auswertung ist post-hoc und besitzt keine Evidenzfreigabe.

**Gesamtstatus:** technische Ausfuehrung `completed`, Tick-Vertrag `NOT_APPLICABLE`, semantische Zuordnung `NOT_AUTOMATICALLY_CLASSIFIED`, wissenschaftliche Evidenz `false` bis zur menschlichen Review/Freigabe.
