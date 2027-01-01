# EXP-LOCAL-EMB004-20270101: Wissenschaftliche Zusammenfassung

Diese Zusammenfassung wird deterministisch aus Manifest, Workflow, DATA und — sofern vorhanden — dem AIRR aufgebaut. Zahlen und Formeln stammen aus den gespeicherten Laufdaten beziehungsweise dem deterministischen Statistics Engine; KI-Text bleibt davon getrennt.

## 1. Identifikation und Status

- Experimentstatus: `completed`
- Forschungsfrage: `RQ-EMB-004`
- Hypothese: `H-EMB-004-A`
- Protokoll: `embodied_perturbation_screen_v1`
- Durchlaeufe: `12`
- Seeds: `[101, 102, 103]`
- Angeforderte Ticks: `600`
- Tickgebundene SNN-Läufe (PING/TEMP/5D): `600 .. 600` ausgeführte Ticks
- Tick-Vertrag: `SATISFIED`
- TIME-Ladder: Der angeforderte Endpunkt wird je Seed separat validiert; Zwischenstufen duerfen kleiner sein.
- Trial-/Regulationsprotokolle: Interne Versuchszyklen sind nicht mit `ticks_executed` gleichzusetzen und werden nicht in die SNN-Tickspanne eingerechnet.
- Laufmodus: `EXPLORATORY`
- Netzwerkmodus: `OFFLINE`

## 2. Semantische Konsistenz

- RQ/Condition-Pruefung: `NOT_AUTOMATICALLY_CLASSIFIED`
- Evidence Readiness: `BLOCKED_UNCLASSIFIED_SEMANTICS`
- Begründung: Keine automatische semantische Regel fuer diese RQ-Familie registriert.
- Beobachtete Conditions: `blocked_joint, closed_loop, restored_actuator, weak_actuator`

`DIRECT_MATCH` bezeichnet einen gezielten RQ-spezifischen Lauf. `CONTAINS_MATCH` bedeutet, dass die passende Teilstudie innerhalb einer Gesamtsuite enthalten ist; nur diese Teilstudie ist primaer fuer die registrierte RQ auszuwerten. `MISMATCH` blockiert die Nutzung als Evidenz fuer die registrierte Forschungsfrage, auch wenn die technische Ausfuehrung fehlerfrei war.

## 3. Ausfuehrungsparameter

- Titel: embodied_perturbation_screen_v1 — RQ-EMB-004
- Bedingungen: closed_loop; weak_actuator; blocked_joint; restored_actuator
- Notizen: Historisches EXP-EMP-20260910-021; Seeds 101–103, 600 native Ticks, alle vier registrierten Bedingungen. Explorative technische Wiederholung, keine Produktionsaktivierung.
- Konfiguration: `F:\MHRN\configs\learning_experiment.yaml`
- Config SHA-256: `6f6cd457caf6216c286fee47ef03b529a0b496ed2dd53ee96b85d3b51e7b3a1c`
- Git Commit: `b29020a7bbb47a0debb3812cd59c00a281464194`
- Git dirty: `True`
- Runtime: `0.16083399998024106` s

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
| blocked_joint | 3 | 101,102,103 | 600 | 85.6667 | — | — | — | — |
| closed_loop | 3 | 101,102,103 | 600 | 39 | — | — | — | — |
| restored_actuator | 3 | 101,102,103 | 600 | 61 | — | — | — | — |
| weak_actuator | 3 | 101,102,103 | 600 | 80 | — | — | — | — |

**Wichtig:** `—` bedeutet in dieser Tabelle ausschließlich, dass die jeweilige SNN-Metrik für diese Bedingung nicht definiert oder nicht erhoben wird. Es bedeutet **nicht**, dass für die Bedingung keine DATA vorliegen. Protokollspezifische Messwerte werden direkt darunter ausgewiesen.

### 5.1 Protokollspezifische Metrikabdeckung

| Condition | zusätzliche numerische Mittelwerte |
| --- | --- |
| blocked_joint | `activated_neuron_count=6`; `donor_ticks_overhead=0`; `execution_batch_ticks=1`; `integrity_contact_count=0`; `modelled_absolute_work_j=0.000881171`; `neural_dt_ms=1`; `nonzero_action_ticks=596`; `physics_period_ticks=1`; `proprioceptive_delay_ticks=0`; `sensor_period_ticks=1`; `synaptic_events_delivered=85.3333`; `ticks_requested=600`; `torque_saturation_count=59.6667`; `tracking_rmse_rad=0.372236` |
| closed_loop | `activated_neuron_count=6`; `donor_ticks_overhead=0`; `execution_batch_ticks=1`; `integrity_contact_count=0`; `modelled_absolute_work_j=0.00427031`; `neural_dt_ms=1`; `nonzero_action_ticks=596`; `physics_period_ticks=1`; `proprioceptive_delay_ticks=0`; `sensor_period_ticks=1`; `synaptic_events_delivered=38.6667`; `ticks_requested=600`; `torque_saturation_count=16`; `tracking_rmse_rad=0.194923` |
| restored_actuator | `activated_neuron_count=6`; `donor_ticks_overhead=0`; `execution_batch_ticks=1`; `integrity_contact_count=0`; `modelled_absolute_work_j=0.00357741`; `neural_dt_ms=1`; `nonzero_action_ticks=596`; `physics_period_ticks=1`; `proprioceptive_delay_ticks=0`; `sensor_period_ticks=1`; `synaptic_events_delivered=61`; `ticks_requested=600`; `torque_saturation_count=38.6667`; `tracking_rmse_rad=0.31773` |
| weak_actuator | `activated_neuron_count=6`; `donor_ticks_overhead=0`; `execution_batch_ticks=1`; `integrity_contact_count=0`; `modelled_absolute_work_j=0.00152067`; `neural_dt_ms=1`; `nonzero_action_ticks=596`; `physics_period_ticks=1`; `proprioceptive_delay_ticks=0`; `sensor_period_ticks=1`; `synaptic_events_delivered=80`; `ticks_requested=600`; `torque_saturation_count=38.6667`; `tracking_rmse_rad=0.369167` |

#### Primäre und weitere boolesche Endpunkte

| Condition | Outcome | n | true | false | all_true |
| --- | --- | ---: | ---: | ---: | --- |
| blocked_joint | `biological_replication` | 3 | 0 | 3 | False |
| blocked_joint | `learning_enabled` | 3 | 0 | 3 | False |
| closed_loop | `biological_replication` | 3 | 0 | 3 | False |
| closed_loop | `learning_enabled` | 3 | 0 | 3 | False |
| restored_actuator | `biological_replication` | 3 | 0 | 3 | False |
| restored_actuator | `learning_enabled` | 3 | 0 | 3 | False |
| weak_actuator | `biological_replication` | 3 | 0 | 3 | False |
| weak_actuator | `learning_enabled` | 3 | 0 | 3 | False |

## 6. Einzelne Läufe

| Seed | Condition | Ticks | Spikes | Syn. events | Aktivierte Neuronen | Recurrent events | Depth | Runtime error |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 101 | closed_loop | 600 | 39 | — | — | — | — | — |
| 101 | weak_actuator | 600 | 81 | — | — | — | — | — |
| 101 | blocked_joint | 600 | 90 | — | — | — | — | — |
| 101 | restored_actuator | 600 | 60 | — | — | — | — | — |
| 102 | closed_loop | 600 | 39 | — | — | — | — | — |
| 102 | weak_actuator | 600 | 78 | — | — | — | — | — |
| 102 | blocked_joint | 600 | 80 | — | — | — | — | — |
| 102 | restored_actuator | 600 | 60 | — | — | — | — | — |
| 103 | closed_loop | 600 | 39 | — | — | — | — | — |
| 103 | weak_actuator | 600 | 81 | — | — | — | — | — |
| 103 | blocked_joint | 600 | 87 | — | — | — | — | — |
| 103 | restored_actuator | 600 | 63 | — | — | — | — | — |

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
- `DATA/gateway_state.json`
- `DATA/raw/run-0000-closed_loop-seed-101.json.gz`
- `DATA/raw/run-0001-weak_actuator-seed-101.json.gz`
- `DATA/raw/run-0002-blocked_joint-seed-101.json.gz`
- `DATA/raw/run-0003-restored_actuator-seed-101.json.gz`
- `DATA/raw/run-0004-closed_loop-seed-102.json.gz`
- `DATA/raw/run-0005-weak_actuator-seed-102.json.gz`
- `DATA/raw/run-0006-blocked_joint-seed-102.json.gz`
- `DATA/raw/run-0007-restored_actuator-seed-102.json.gz`
- `DATA/raw/run-0008-closed_loop-seed-103.json.gz`
- `DATA/raw/run-0009-weak_actuator-seed-103.json.gz`
- `DATA/raw/run-0010-blocked_joint-seed-103.json.gz`
- `DATA/raw/run-0011-restored_actuator-seed-103.json.gz`
- `DATA/runs_compact.json`
- `DATA/runs_index.json`
- `manifest.json`
- `report.md`
- `workflow.json`

## 10. Wissenschaftliche Grenze und Schlussfolgerung

Die technischen Laufdaten duerfen deskriptiv ausgewertet werden. Eine Hypothese gilt dadurch nicht automatisch als bestaetigt oder widerlegt. Kausale Aussagen sind nur fuer explizit kontrollierte Interventionen und nur innerhalb des simulierten Systems zulaessig; biologische Generalisierung erfordert zusaetzliche Evidenz. Die KI-Auswertung ist post-hoc und besitzt keine Evidenzfreigabe.

**Gesamtstatus:** technische Ausfuehrung `completed`, Tick-Vertrag `SATISFIED`, semantische Zuordnung `NOT_AUTOMATICALLY_CLASSIFIED`, wissenschaftliche Evidenz `false` bis zur menschlichen Review/Freigabe.
