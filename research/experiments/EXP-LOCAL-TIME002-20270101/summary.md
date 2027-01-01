# EXP-LOCAL-TIME002-20270101: Wissenschaftliche Zusammenfassung

Diese Zusammenfassung wird deterministisch aus Manifest, Workflow, DATA und — sofern vorhanden — dem AIRR aufgebaut. Zahlen und Formeln stammen aus den gespeicherten Laufdaten beziehungsweise dem deterministischen Statistics Engine; KI-Text bleibt davon getrennt.

## 1. Identifikation und Status

- Experimentstatus: `completed`
- Forschungsfrage: `RQ-TIME-002`
- Hypothese: `H-TIME-002-A`
- Protokoll: `embodied_timing_v1`
- Durchlaeufe: `21`
- Seeds: `[101, 102, 103]`
- Angeforderte Ticks: `600`
- Tickgebundene SNN-Läufe (PING/TEMP/5D): `600 .. 600` ausgeführte Ticks
- Tick-Vertrag: `SATISFIED`
- TIME-Ladder: Der angeforderte Endpunkt wird je Seed separat validiert; Zwischenstufen duerfen kleiner sein.
- Trial-/Regulationsprotokolle: Interne Versuchszyklen sind nicht mit `ticks_executed` gleichzusetzen und werden nicht in die SNN-Tickspanne eingerechnet.
- Laufmodus: `EXPLORATORY`
- Netzwerkmodus: `OFFLINE`

## 2. Semantische Konsistenz

- RQ/Condition-Pruefung: `MISMATCH`
- Evidence Readiness: `BLOCKED_SEMANTIC_MISMATCH`
- Begründung: TIME erwartet numerische Tick-Leiter-Bedingungen.
- Beobachtete Conditions: `batch_1, batch_128, batch_16, physics_15ms, physics_5ms, sensor_15ms, sensor_5ms`

`DIRECT_MATCH` bezeichnet einen gezielten RQ-spezifischen Lauf. `CONTAINS_MATCH` bedeutet, dass die passende Teilstudie innerhalb einer Gesamtsuite enthalten ist; nur diese Teilstudie ist primaer fuer die registrierte RQ auszuwerten. `MISMATCH` blockiert die Nutzung als Evidenz fuer die registrierte Forschungsfrage, auch wenn die technische Ausfuehrung fehlerfrei war.

## 3. Ausfuehrungsparameter

- Titel: embodied_timing_v1 — RQ-TIME-002
- Bedingungen: batch_1; batch_16; batch_128; physics_5ms; physics_15ms; sensor_5ms; sensor_15ms
- Notizen: Historisches EXP-EMP-20260910-024; 3 Seeds 101–103, 600 native Ticks, alle sieben registrierten Bedingungen. Explorative Batch- und Zeitkopplung, keine Produktionsaktivierung.
- Konfiguration: `F:\MHRN\configs\learning_experiment.yaml`
- Config SHA-256: `6f6cd457caf6216c286fee47ef03b529a0b496ed2dd53ee96b85d3b51e7b3a1c`
- Git Commit: `b29020a7bbb47a0debb3812cd59c00a281464194`
- Git dirty: `True`
- Runtime: `0.6581103999633342` s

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
| batch_1 | 3 | 101,102,103 | 600 | 39 | — | — | — | — |
| batch_128 | 3 | 101,102,103 | 600 | 39 | — | — | — | — |
| batch_16 | 3 | 101,102,103 | 600 | 39 | — | — | — | — |
| physics_15ms | 3 | 101,102,103 | 600 | 38 | — | — | — | — |
| physics_5ms | 3 | 101,102,103 | 600 | 38 | — | — | — | — |
| sensor_15ms | 3 | 101,102,103 | 600 | 40 | — | — | — | — |
| sensor_5ms | 3 | 101,102,103 | 600 | 38 | — | — | — | — |

**Wichtig:** `—` bedeutet in dieser Tabelle ausschließlich, dass die jeweilige SNN-Metrik für diese Bedingung nicht definiert oder nicht erhoben wird. Es bedeutet **nicht**, dass für die Bedingung keine DATA vorliegen. Protokollspezifische Messwerte werden direkt darunter ausgewiesen.

### 5.1 Protokollspezifische Metrikabdeckung

| Condition | zusätzliche numerische Mittelwerte |
| --- | --- |
| batch_1 | `activated_neuron_count=6`; `donor_ticks_overhead=0`; `execution_batch_ticks=1`; `integrity_contact_count=0`; `modelled_absolute_work_j=0.00427031`; `neural_dt_ms=1`; `nonzero_action_ticks=596`; `physics_period_ticks=1`; `proprioceptive_delay_ticks=0`; `sensor_period_ticks=1`; `synaptic_events_delivered=38.6667`; `ticks_requested=600`; `torque_saturation_count=16`; `tracking_rmse_rad=0.194923` |
| batch_128 | `activated_neuron_count=6`; `donor_ticks_overhead=0`; `execution_batch_ticks=128`; `integrity_contact_count=0`; `modelled_absolute_work_j=0.00427031`; `neural_dt_ms=1`; `nonzero_action_ticks=596`; `physics_period_ticks=1`; `proprioceptive_delay_ticks=0`; `sensor_period_ticks=1`; `synaptic_events_delivered=38.6667`; `ticks_requested=600`; `torque_saturation_count=16`; `tracking_rmse_rad=0.194923` |
| batch_16 | `activated_neuron_count=6`; `donor_ticks_overhead=0`; `execution_batch_ticks=16`; `integrity_contact_count=0`; `modelled_absolute_work_j=0.00427031`; `neural_dt_ms=1`; `nonzero_action_ticks=596`; `physics_period_ticks=1`; `proprioceptive_delay_ticks=0`; `sensor_period_ticks=1`; `synaptic_events_delivered=38.6667`; `ticks_requested=600`; `torque_saturation_count=16`; `tracking_rmse_rad=0.194923` |
| physics_15ms | `activated_neuron_count=6`; `donor_ticks_overhead=0`; `execution_batch_ticks=1`; `integrity_contact_count=0`; `modelled_absolute_work_j=0.00500149`; `neural_dt_ms=1`; `nonzero_action_ticks=596`; `physics_period_ticks=15`; `proprioceptive_delay_ticks=0`; `sensor_period_ticks=1`; `synaptic_events_delivered=38`; `ticks_requested=600`; `torque_saturation_count=1`; `tracking_rmse_rad=0.186353` |
| physics_5ms | `activated_neuron_count=6`; `donor_ticks_overhead=0`; `execution_batch_ticks=1`; `integrity_contact_count=0`; `modelled_absolute_work_j=0.00443839`; `neural_dt_ms=1`; `nonzero_action_ticks=596`; `physics_period_ticks=5`; `proprioceptive_delay_ticks=0`; `sensor_period_ticks=1`; `synaptic_events_delivered=38`; `ticks_requested=600`; `torque_saturation_count=2.66667`; `tracking_rmse_rad=0.19213` |
| sensor_15ms | `activated_neuron_count=6`; `donor_ticks_overhead=0`; `execution_batch_ticks=1`; `integrity_contact_count=0`; `modelled_absolute_work_j=0.00464502`; `neural_dt_ms=1`; `nonzero_action_ticks=596`; `physics_period_ticks=1`; `proprioceptive_delay_ticks=0`; `sensor_period_ticks=15`; `synaptic_events_delivered=40`; `ticks_requested=600`; `torque_saturation_count=23.3333`; `tracking_rmse_rad=0.199697` |
| sensor_5ms | `activated_neuron_count=6`; `donor_ticks_overhead=0`; `execution_batch_ticks=1`; `integrity_contact_count=0`; `modelled_absolute_work_j=0.00433456`; `neural_dt_ms=1`; `nonzero_action_ticks=596`; `physics_period_ticks=1`; `proprioceptive_delay_ticks=0`; `sensor_period_ticks=5`; `synaptic_events_delivered=38`; `ticks_requested=600`; `torque_saturation_count=18.3333`; `tracking_rmse_rad=0.197294` |

#### Primäre und weitere boolesche Endpunkte

| Condition | Outcome | n | true | false | all_true |
| --- | --- | ---: | ---: | ---: | --- |
| batch_1 | `batch_digest_identity` | 3 | 3 | 0 | True |
| batch_1 | `biological_replication` | 3 | 0 | 3 | False |
| batch_1 | `learning_enabled` | 3 | 0 | 3 | False |
| batch_128 | `batch_digest_identity` | 3 | 3 | 0 | True |
| batch_128 | `biological_replication` | 3 | 0 | 3 | False |
| batch_128 | `learning_enabled` | 3 | 0 | 3 | False |
| batch_16 | `batch_digest_identity` | 3 | 3 | 0 | True |
| batch_16 | `biological_replication` | 3 | 0 | 3 | False |
| batch_16 | `learning_enabled` | 3 | 0 | 3 | False |
| physics_15ms | `batch_digest_identity` | 3 | 3 | 0 | True |
| physics_15ms | `biological_replication` | 3 | 0 | 3 | False |
| physics_15ms | `learning_enabled` | 3 | 0 | 3 | False |
| physics_5ms | `batch_digest_identity` | 3 | 3 | 0 | True |
| physics_5ms | `biological_replication` | 3 | 0 | 3 | False |
| physics_5ms | `learning_enabled` | 3 | 0 | 3 | False |
| sensor_15ms | `batch_digest_identity` | 3 | 3 | 0 | True |
| sensor_15ms | `biological_replication` | 3 | 0 | 3 | False |
| sensor_15ms | `learning_enabled` | 3 | 0 | 3 | False |
| sensor_5ms | `batch_digest_identity` | 3 | 3 | 0 | True |
| sensor_5ms | `biological_replication` | 3 | 0 | 3 | False |
| sensor_5ms | `learning_enabled` | 3 | 0 | 3 | False |

## 6. Einzelne Läufe

| Seed | Condition | Ticks | Spikes | Syn. events | Aktivierte Neuronen | Recurrent events | Depth | Runtime error |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 101 | batch_1 | 600 | 39 | — | — | — | — | — |
| 101 | batch_16 | 600 | 39 | — | — | — | — | — |
| 101 | batch_128 | 600 | 39 | — | — | — | — | — |
| 101 | physics_5ms | 600 | 36 | — | — | — | — | — |
| 101 | physics_15ms | 600 | 36 | — | — | — | — | — |
| 101 | sensor_5ms | 600 | 39 | — | — | — | — | — |
| 101 | sensor_15ms | 600 | 39 | — | — | — | — | — |
| 102 | batch_1 | 600 | 39 | — | — | — | — | — |
| 102 | batch_16 | 600 | 39 | — | — | — | — | — |
| 102 | batch_128 | 600 | 39 | — | — | — | — | — |
| 102 | physics_5ms | 600 | 39 | — | — | — | — | — |
| 102 | physics_15ms | 600 | 39 | — | — | — | — | — |
| 102 | sensor_5ms | 600 | 36 | — | — | — | — | — |
| 102 | sensor_15ms | 600 | 42 | — | — | — | — | — |
| 103 | batch_1 | 600 | 39 | — | — | — | — | — |
| 103 | batch_16 | 600 | 39 | — | — | — | — | — |
| 103 | batch_128 | 600 | 39 | — | — | — | — | — |
| 103 | physics_5ms | 600 | 39 | — | — | — | — | — |
| 103 | physics_15ms | 600 | 39 | — | — | — | — | — |
| 103 | sensor_5ms | 600 | 39 | — | — | — | — | — |
| 103 | sensor_15ms | 600 | 39 | — | — | — | — | — |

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
- `DATA/raw/run-0000-batch_1-seed-101.json.gz`
- `DATA/raw/run-0001-batch_16-seed-101.json.gz`
- `DATA/raw/run-0002-batch_128-seed-101.json.gz`
- `DATA/raw/run-0003-physics_5ms-seed-101.json.gz`
- `DATA/raw/run-0004-physics_15ms-seed-101.json.gz`
- `DATA/raw/run-0005-sensor_5ms-seed-101.json.gz`
- `DATA/raw/run-0006-sensor_15ms-seed-101.json.gz`
- `DATA/raw/run-0007-batch_1-seed-102.json.gz`
- `DATA/raw/run-0008-batch_16-seed-102.json.gz`
- `DATA/raw/run-0009-batch_128-seed-102.json.gz`
- `DATA/raw/run-0010-physics_5ms-seed-102.json.gz`
- `DATA/raw/run-0011-physics_15ms-seed-102.json.gz`
- `DATA/raw/run-0012-sensor_5ms-seed-102.json.gz`
- `DATA/raw/run-0013-sensor_15ms-seed-102.json.gz`
- `DATA/raw/run-0014-batch_1-seed-103.json.gz`
- `DATA/raw/run-0015-batch_16-seed-103.json.gz`
- `DATA/raw/run-0016-batch_128-seed-103.json.gz`
- `DATA/raw/run-0017-physics_5ms-seed-103.json.gz`
- `DATA/raw/run-0018-physics_15ms-seed-103.json.gz`
- `DATA/raw/run-0019-sensor_5ms-seed-103.json.gz`
- `DATA/raw/run-0020-sensor_15ms-seed-103.json.gz`
- `DATA/runs_compact.json`
- `DATA/runs_index.json`
- `manifest.json`
- `report.md`
- `workflow.json`

## 10. Wissenschaftliche Grenze und Schlussfolgerung

Die technischen Laufdaten duerfen deskriptiv ausgewertet werden. Eine Hypothese gilt dadurch nicht automatisch als bestaetigt oder widerlegt. Kausale Aussagen sind nur fuer explizit kontrollierte Interventionen und nur innerhalb des simulierten Systems zulaessig; biologische Generalisierung erfordert zusaetzliche Evidenz. Die KI-Auswertung ist post-hoc und besitzt keine Evidenzfreigabe.

**Gesamtstatus:** technische Ausfuehrung `completed`, Tick-Vertrag `SATISFIED`, semantische Zuordnung `MISMATCH`, wissenschaftliche Evidenz `false` bis zur menschlichen Review/Freigabe.
