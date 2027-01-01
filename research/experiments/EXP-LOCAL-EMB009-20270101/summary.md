# EXP-LOCAL-EMB009-20270101: Wissenschaftliche Zusammenfassung

Diese Zusammenfassung wird deterministisch aus Manifest, Workflow, DATA und — sofern vorhanden — dem AIRR aufgebaut. Zahlen und Formeln stammen aus den gespeicherten Laufdaten beziehungsweise dem deterministischen Statistics Engine; KI-Text bleibt davon getrennt.

## 1. Identifikation und Status

- Experimentstatus: `completed`
- Forschungsfrage: `RQ-EMB-009`
- Hypothese: `H-EMB-009-A`
- Protokoll: `embodied_controller_attribution_v1`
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
- Beobachtete Conditions: `closed_loop, controller_only, disconnected_motor, shuffled_motor`

`DIRECT_MATCH` bezeichnet einen gezielten RQ-spezifischen Lauf. `CONTAINS_MATCH` bedeutet, dass die passende Teilstudie innerhalb einer Gesamtsuite enthalten ist; nur diese Teilstudie ist primaer fuer die registrierte RQ auszuwerten. `MISMATCH` blockiert die Nutzung als Evidenz fuer die registrierte Forschungsfrage, auch wenn die technische Ausfuehrung fehlerfrei war.

## 3. Ausfuehrungsparameter

- Titel: embodied_controller_attribution_v1 — RQ-EMB-009
- Bedingungen: closed_loop; disconnected_motor; controller_only; shuffled_motor
- Notizen: Historisches EXP-EMP-20260910-023, 3 Seeds 101–103, 600 native Ticks, alle vier registrierten Bedingungen. Explorative Controller-Zuordnung, keine Produktionsaktivierung.
- Konfiguration: `F:\MHRN\configs\learning_experiment.yaml`
- Config SHA-256: `6f6cd457caf6216c286fee47ef03b529a0b496ed2dd53ee96b85d3b51e7b3a1c`
- Git Commit: `b29020a7bbb47a0debb3812cd59c00a281464194`
- Git dirty: `True`
- Runtime: `0.4199765999801457` s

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
| closed_loop | 3 | 101,102,103 | 600 | 39 | — | — | — | — |
| controller_only | 3 | 101,102,103 | 600 | 50 | — | — | — | — |
| disconnected_motor | 3 | 101,102,103 | 600 | 93.6667 | — | — | — | — |
| shuffled_motor | 3 | 101,102,103 | 600 | 79 | — | — | — | — |

**Wichtig:** `—` bedeutet in dieser Tabelle ausschließlich, dass die jeweilige SNN-Metrik für diese Bedingung nicht definiert oder nicht erhoben wird. Es bedeutet **nicht**, dass für die Bedingung keine DATA vorliegen. Protokollspezifische Messwerte werden direkt darunter ausgewiesen.

### 5.1 Protokollspezifische Metrikabdeckung

| Condition | zusätzliche numerische Mittelwerte |
| --- | --- |
| closed_loop | `activated_neuron_count=6`; `donor_ticks_overhead=600`; `execution_batch_ticks=1`; `integrity_contact_count=0`; `modelled_absolute_work_j=0.00427031`; `neural_dt_ms=1`; `nonzero_action_ticks=596`; `physics_period_ticks=1`; `proprioceptive_delay_ticks=0`; `sensor_period_ticks=1`; `synaptic_events_delivered=38.6667`; `ticks_requested=600`; `torque_saturation_count=16`; `tracking_rmse_rad=0.194923` |
| controller_only | `activated_neuron_count=6`; `donor_ticks_overhead=600`; `execution_batch_ticks=1`; `integrity_contact_count=0`; `modelled_absolute_work_j=0.00166173`; `neural_dt_ms=1`; `nonzero_action_ticks=600`; `physics_period_ticks=1`; `proprioceptive_delay_ticks=0`; `sensor_period_ticks=1`; `synaptic_events_delivered=50`; `ticks_requested=600`; `torque_saturation_count=0`; `tracking_rmse_rad=0.230322` |
| disconnected_motor | `activated_neuron_count=6`; `donor_ticks_overhead=600`; `execution_batch_ticks=1`; `integrity_contact_count=0`; `modelled_absolute_work_j=0`; `neural_dt_ms=1`; `nonzero_action_ticks=0`; `physics_period_ticks=1`; `proprioceptive_delay_ticks=0`; `sensor_period_ticks=1`; `synaptic_events_delivered=93.3333`; `ticks_requested=600`; `torque_saturation_count=0`; `tracking_rmse_rad=0.371206` |
| shuffled_motor | `activated_neuron_count=6`; `donor_ticks_overhead=600`; `execution_batch_ticks=1`; `integrity_contact_count=0`; `modelled_absolute_work_j=0.00098565`; `neural_dt_ms=1`; `nonzero_action_ticks=596`; `physics_period_ticks=1`; `proprioceptive_delay_ticks=0`; `sensor_period_ticks=1`; `synaptic_events_delivered=79`; `ticks_requested=600`; `torque_saturation_count=14.3333`; `tracking_rmse_rad=0.28634` |

#### Primäre und weitere boolesche Endpunkte

| Condition | Outcome | n | true | false | all_true |
| --- | --- | ---: | ---: | ---: | --- |
| closed_loop | `biological_replication` | 3 | 0 | 3 | False |
| closed_loop | `learning_enabled` | 3 | 0 | 3 | False |
| controller_only | `biological_replication` | 3 | 0 | 3 | False |
| controller_only | `learning_enabled` | 3 | 0 | 3 | False |
| disconnected_motor | `biological_replication` | 3 | 0 | 3 | False |
| disconnected_motor | `learning_enabled` | 3 | 0 | 3 | False |
| shuffled_motor | `biological_replication` | 3 | 0 | 3 | False |
| shuffled_motor | `learning_enabled` | 3 | 0 | 3 | False |

## 6. Einzelne Läufe

| Seed | Condition | Ticks | Spikes | Syn. events | Aktivierte Neuronen | Recurrent events | Depth | Runtime error |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 101 | closed_loop | 600 | 39 | — | — | — | — | — |
| 101 | disconnected_motor | 600 | 93 | — | — | — | — | — |
| 101 | controller_only | 600 | 51 | — | — | — | — | — |
| 101 | shuffled_motor | 600 | 81 | — | — | — | — | — |
| 102 | closed_loop | 600 | 39 | — | — | — | — | — |
| 102 | disconnected_motor | 600 | 97 | — | — | — | — | — |
| 102 | controller_only | 600 | 51 | — | — | — | — | — |
| 102 | shuffled_motor | 600 | 81 | — | — | — | — | — |
| 103 | closed_loop | 600 | 39 | — | — | — | — | — |
| 103 | disconnected_motor | 600 | 91 | — | — | — | — | — |
| 103 | controller_only | 600 | 48 | — | — | — | — | — |
| 103 | shuffled_motor | 600 | 75 | — | — | — | — | — |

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
- `DATA/raw/run-0001-disconnected_motor-seed-101.json.gz`
- `DATA/raw/run-0002-controller_only-seed-101.json.gz`
- `DATA/raw/run-0003-shuffled_motor-seed-101.json.gz`
- `DATA/raw/run-0004-closed_loop-seed-102.json.gz`
- `DATA/raw/run-0005-disconnected_motor-seed-102.json.gz`
- `DATA/raw/run-0006-controller_only-seed-102.json.gz`
- `DATA/raw/run-0007-shuffled_motor-seed-102.json.gz`
- `DATA/raw/run-0008-closed_loop-seed-103.json.gz`
- `DATA/raw/run-0009-disconnected_motor-seed-103.json.gz`
- `DATA/raw/run-0010-controller_only-seed-103.json.gz`
- `DATA/raw/run-0011-shuffled_motor-seed-103.json.gz`
- `DATA/runs_compact.json`
- `DATA/runs_index.json`
- `manifest.json`
- `report.md`
- `workflow.json`

## 10. Wissenschaftliche Grenze und Schlussfolgerung

Die technischen Laufdaten duerfen deskriptiv ausgewertet werden. Eine Hypothese gilt dadurch nicht automatisch als bestaetigt oder widerlegt. Kausale Aussagen sind nur fuer explizit kontrollierte Interventionen und nur innerhalb des simulierten Systems zulaessig; biologische Generalisierung erfordert zusaetzliche Evidenz. Die KI-Auswertung ist post-hoc und besitzt keine Evidenzfreigabe.

**Gesamtstatus:** technische Ausfuehrung `completed`, Tick-Vertrag `SATISFIED`, semantische Zuordnung `NOT_AUTOMATICALLY_CLASSIFIED`, wissenschaftliche Evidenz `false` bis zur menschlichen Review/Freigabe.
