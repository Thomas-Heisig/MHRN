# EXP-LOCAL-SNN005-20270101: Wissenschaftliche Zusammenfassung

Diese Zusammenfassung wird deterministisch aus Manifest, Workflow, DATA und — sofern vorhanden — dem AIRR aufgebaut. Zahlen und Formeln stammen aus den gespeicherten Laufdaten beziehungsweise dem deterministischen Statistics Engine; KI-Text bleibt davon getrennt.

## 1. Identifikation und Status

- Experimentstatus: `completed`
- Forschungsfrage: `RQ-SNN-005`
- Hypothese: `H-SNN-005-A`
- Protokoll: `stdp_learning_performance_v1`
- Durchlaeufe: `9`
- Seeds: `[101, 102, 103]`
- Angeforderte Ticks: `1000`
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
- Beobachtete Conditions: `learning_off, learning_on, sham_replay`

`DIRECT_MATCH` bezeichnet einen gezielten RQ-spezifischen Lauf. `CONTAINS_MATCH` bedeutet, dass die passende Teilstudie innerhalb einer Gesamtsuite enthalten ist; nur diese Teilstudie ist primaer fuer die registrierte RQ auszuwerten. `MISMATCH` blockiert die Nutzung als Evidenz fuer die registrierte Forschungsfrage, auch wenn die technische Ausfuehrung fehlerfrei war.

## 3. Ausfuehrungsparameter

- Titel: stdp_learning_performance_v1 — RQ-SNN-005
- Bedingungen: registered_protocol_conditions
- Notizen: Lokale technische Reproduktion von EXP-BATCH-20260914074039-06, identische Seeds 101–103 und historische Anforderung 1000 Ticks. Nicht tick-aware: feste interne Trainings-/Probeversuche. Alle Lerngruppen und Kontrollen, keine automatische EVID-Freigabe.
- Konfiguration: `F:\MHRN\configs\learning_experiment.yaml`
- Config SHA-256: `6f6cd457caf6216c286fee47ef03b529a0b496ed2dd53ee96b85d3b51e7b3a1c`
- Git Commit: `b29020a7bbb47a0debb3812cd59c00a281464194`
- Git dirty: `True`
- Runtime: `0.46223169984295964` s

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
| learning_off | 3 | 101,102,103 | — | — | — | — | — | — |
| learning_on | 3 | 101,102,103 | — | — | — | — | — | — |
| sham_replay | 3 | 101,102,103 | — | — | — | — | — | — |

**Wichtig:** `—` bedeutet in dieser Tabelle ausschließlich, dass die jeweilige SNN-Metrik für diese Bedingung nicht definiert oder nicht erhoben wird. Es bedeutet **nicht**, dass für die Bedingung keine DATA vorliegen. Protokollspezifische Messwerte werden direkt darunter ausgewiesen.

### 5.1 Protokollspezifische Metrikabdeckung

| Condition | zusätzliche numerische Mittelwerte |
| --- | --- |
| learning_off | `final_mean_weight=0.05`; `holdout_trial_count=4`; `initial_mean_weight=0.05`; `mean_weight_delta=0`; `p_success_after=0`; `p_success_before=0`; `protocol_version=1`; `reward_weight_updates=0`; `rewards_received=0`; `train_trial_count=12`; `validation_trial_count=4` |
| learning_on | `final_mean_weight=0.51728`; `holdout_trial_count=4`; `initial_mean_weight=0.05`; `mean_weight_delta=0.46728`; `p_success_after=1`; `p_success_before=0`; `protocol_version=1`; `reward_weight_updates=576`; `rewards_received=12`; `train_trial_count=12`; `validation_trial_count=4` |
| sham_replay | `final_mean_weight=0.05`; `holdout_trial_count=4`; `initial_mean_weight=0.05`; `mean_weight_delta=0`; `p_success_after=0`; `p_success_before=0`; `protocol_version=1`; `reward_weight_updates=0`; `rewards_received=12`; `train_trial_count=12`; `validation_trial_count=4` |

#### Primäre und weitere boolesche Endpunkte

| Condition | Outcome | n | true | false | all_true |
| --- | --- | ---: | ---: | ---: | --- |
| learning_off | `after_greater_than_before` | 3 | 0 | 3 | False |
| learning_off | `success_after` | 3 | 0 | 3 | False |
| learning_off | `success_before` | 3 | 0 | 3 | False |
| learning_on | `after_greater_than_before` | 3 | 3 | 0 | True |
| learning_on | `success_after` | 3 | 3 | 0 | True |
| learning_on | `success_before` | 3 | 0 | 3 | False |
| sham_replay | `after_greater_than_before` | 3 | 0 | 3 | False |
| sham_replay | `success_after` | 3 | 0 | 3 | False |
| sham_replay | `success_before` | 3 | 0 | 3 | False |

## 6. Einzelne Läufe

| Seed | Condition | Ticks | Spikes | Syn. events | Aktivierte Neuronen | Recurrent events | Depth | Runtime error |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 101 | learning_on | — | — | — | — | — | — | — |
| 101 | learning_off | — | — | — | — | — | — | — |
| 101 | sham_replay | — | — | — | — | — | — | — |
| 102 | learning_on | — | — | — | — | — | — | — |
| 102 | learning_off | — | — | — | — | — | — | — |
| 102 | sham_replay | — | — | — | — | — | — | — |
| 103 | learning_on | — | — | — | — | — | — | — |
| 103 | learning_off | — | — | — | — | — | — | — |
| 103 | sham_replay | — | — | — | — | — | — | — |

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
- `DATA/raw/run-0000-learning_on-seed-101.json.gz`
- `DATA/raw/run-0001-learning_off-seed-101.json.gz`
- `DATA/raw/run-0002-sham_replay-seed-101.json.gz`
- `DATA/raw/run-0003-learning_on-seed-102.json.gz`
- `DATA/raw/run-0004-learning_off-seed-102.json.gz`
- `DATA/raw/run-0005-sham_replay-seed-102.json.gz`
- `DATA/raw/run-0006-learning_on-seed-103.json.gz`
- `DATA/raw/run-0007-learning_off-seed-103.json.gz`
- `DATA/raw/run-0008-sham_replay-seed-103.json.gz`
- `DATA/runs_compact.json`
- `DATA/runs_index.json`
- `manifest.json`
- `report.md`
- `workflow.json`

## 10. Wissenschaftliche Grenze und Schlussfolgerung

Die technischen Laufdaten duerfen deskriptiv ausgewertet werden. Eine Hypothese gilt dadurch nicht automatisch als bestaetigt oder widerlegt. Kausale Aussagen sind nur fuer explizit kontrollierte Interventionen und nur innerhalb des simulierten Systems zulaessig; biologische Generalisierung erfordert zusaetzliche Evidenz. Die KI-Auswertung ist post-hoc und besitzt keine Evidenzfreigabe.

**Gesamtstatus:** technische Ausfuehrung `completed`, Tick-Vertrag `NOT_APPLICABLE`, semantische Zuordnung `NOT_AUTOMATICALLY_CLASSIFIED`, wissenschaftliche Evidenz `false` bis zur menschlichen Review/Freigabe.
