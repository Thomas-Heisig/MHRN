# EXP-LOCAL-LEGACY-SUITE100000-20270101: Wissenschaftliche Zusammenfassung

Diese Zusammenfassung wird deterministisch aus Manifest, Workflow, DATA und — sofern vorhanden — dem AIRR aufgebaut. Zahlen und Formeln stammen aus den gespeicherten Laufdaten beziehungsweise dem deterministischen Statistics Engine; KI-Text bleibt davon getrennt.

## 1. Identifikation und Status

- Experimentstatus: `completed`
- Forschungsfrage: `RQ-SUITE-001`
- Hypothese: `H-SUITE-001-A`
- Protokoll: `science_all_v1`
- Durchlaeufe: `60`
- Seeds: `[42, 43, 44]`
- Angeforderte Ticks: `100000`
- Tickgebundene SNN-Läufe (PING/TEMP/5D): `100000 .. 100000` ausgeführte Ticks
- Tick-Vertrag: `SATISFIED`
- TIME-Ladder: Der angeforderte Endpunkt wird je Seed separat validiert; Zwischenstufen duerfen kleiner sein.
- Trial-/Regulationsprotokolle: Interne Versuchszyklen sind nicht mit `ticks_executed` gleichzusetzen und werden nicht in die SNN-Tickspanne eingerechnet.
- Laufmodus: `EXPLORATORY`
- Netzwerkmodus: `OFFLINE`

## 2. Semantische Konsistenz

- RQ/Condition-Pruefung: `DIRECT_MATCH`
- Evidence Readiness: `BLOCKED_DIRTY_SOURCE_TREE`
- Begründung: SUITE erwartet science_all_v1 und PING, TEMP, STDP, Learning, TIME, 5D sowie Regulation unter gemeinsamer Provenienz.
- Beobachtete Conditions: `5d:1d, 5d:2d, 5d:3d, 5d:5d, 5d:5d_shuffled, 5d:random_graph, learning:learning_off, learning:learning_on, learning:sham_replay, ping:recurrence_off, ping:recurrence_on, regulation:chronic_pressure, regulation:nominal, regulation:telemetry_unknown, stdp:productive_reward_stdp, temporal:fast_medium_slow, time:100, time:1000, time:10000, time:100000`
- Suite-Artefaktintegrität: `COMPLETE_FOR_REGISTERED_GROUPS`
- DATA/Statistik-Laufzahl: `60` / `60`
- DATA/Statistik-Conditions: `20` / `20`
- Registrierte Gruppen vorhanden: `5d, learning, ping, regulation, stdp, temporal, time`
- Fehlende Gruppen: `keine`
- Conditions ohne Statistikblock: `keine`
- Conditions ohne numerische Statistikmetriken: `keine`
- Runtime-Fehlerläufe: `0`

`DIRECT_MATCH` bezeichnet einen gezielten RQ-spezifischen Lauf. `CONTAINS_MATCH` bedeutet, dass die passende Teilstudie innerhalb einer Gesamtsuite enthalten ist; nur diese Teilstudie ist primaer fuer die registrierte RQ auszuwerten. `MISMATCH` blockiert die Nutzung als Evidenz fuer die registrierte Forschungsfrage, auch wenn die technische Ausfuehrung fehlerfrei war.

## 3. Ausfuehrungsparameter

- Titel: Complete science suite diagnostic
- Bedingungen: Seeds 42,43,44; all registered science-suite runners; grouped conditions and common provenance.
- Notizen: Historische Diagnostik EXP-GEN-0028, EXP-GEN-0033, EXP-GEN-0033-R1: 100000 Ticks, Seeds 42,43,44. Aktueller Legacy-Runner; Vergleich nur gemeinsamer Bedingungen. Keine exakte historische Rekonstruktion oder konfirmatorische EVID.
- Konfiguration: `F:\MHRN\configs\learning_experiment.yaml`
- Config SHA-256: `6f6cd457caf6216c286fee47ef03b529a0b496ed2dd53ee96b85d3b51e7b3a1c`
- Git Commit: `b29020a7bbb47a0debb3812cd59c00a281464194`
- Git dirty: `True`
- Runtime: `242.66027119988576` s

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
| 5d:1d | 3 | 42,43,44 | 100000 | 3 | 2 | 3 | 0 | 1 |
| 5d:2d | 3 | 42,43,44 | 100000 | 3 | 2 | 3 | 0 | 1 |
| 5d:3d | 3 | 42,43,44 | 100000 | 3 | 2 | 3 | 0 | 1 |
| 5d:5d | 3 | 42,43,44 | 100000 | 3 | 2 | 3 | 0 | 1 |
| 5d:5d_shuffled | 3 | 42,43,44 | 100000 | 3 | 2 | 3 | 0 | 1 |
| 5d:random_graph | 3 | 42,43,44 | 100000 | 3 | 2 | 3 | 0 | 1 |
| learning:learning_off | 3 | 42,43,44 | — | — | — | — | — | — |
| learning:learning_on | 3 | 42,43,44 | — | — | — | — | — | — |
| learning:sham_replay | 3 | 42,43,44 | — | — | — | — | — | — |
| ping:recurrence_off | 3 | 42,43,44 | 100000 | 3 | 2 | 3 | 0 | 1 |
| ping:recurrence_on | 3 | 42,43,44 | 100000 | 33 | 33 | 3 | 10 | 61 |
| regulation:chronic_pressure | 3 | 42,43,44 | — | — | — | — | — | — |
| regulation:nominal | 3 | 42,43,44 | — | — | — | — | — | — |
| regulation:telemetry_unknown | 3 | 42,43,44 | — | — | — | — | — | — |
| stdp:productive_reward_stdp | 3 | 42,43,44 | — | — | — | — | — | — |
| temporal:fast_medium_slow | 3 | 42,43,44 | 100000 | 0 | — | — | — | — |
| time:100 | 3 | 42,43,44 | — | — | — | — | — | — |
| time:1000 | 3 | 42,43,44 | — | — | — | — | — | — |
| time:10000 | 3 | 42,43,44 | — | — | — | — | — | — |
| time:100000 | 3 | 42,43,44 | — | — | — | — | — | — |

**Wichtig:** `—` bedeutet in dieser Tabelle ausschließlich, dass die jeweilige SNN-Metrik für diese Bedingung nicht definiert oder nicht erhoben wird. Es bedeutet **nicht**, dass für die Bedingung keine DATA vorliegen. Protokollspezifische Messwerte werden direkt darunter ausgewiesen.

### 5.1 Protokollspezifische Metrikabdeckung

| Condition | zusätzliche numerische Mittelwerte |
| --- | --- |
| 5d:1d | `first_response_latency=2`; `last_response_latency=2`; `max_synaptic_current_targets=1`; `peak_spike_rate=1`; `synaptic_activity_ticks=2`; `ticks_requested=100000`; `total_synapses=2` |
| 5d:2d | `first_response_latency=2`; `last_response_latency=2`; `max_synaptic_current_targets=1`; `peak_spike_rate=1`; `synaptic_activity_ticks=2`; `ticks_requested=100000`; `total_synapses=2` |
| 5d:3d | `first_response_latency=2`; `last_response_latency=2`; `max_synaptic_current_targets=1`; `peak_spike_rate=1`; `synaptic_activity_ticks=2`; `ticks_requested=100000`; `total_synapses=2` |
| 5d:5d | `first_response_latency=2`; `last_response_latency=2`; `max_synaptic_current_targets=1`; `peak_spike_rate=1`; `synaptic_activity_ticks=2`; `ticks_requested=100000`; `total_synapses=2` |
| 5d:5d_shuffled | `first_response_latency=2`; `last_response_latency=2`; `max_synaptic_current_targets=1`; `peak_spike_rate=1`; `synaptic_activity_ticks=2`; `ticks_requested=100000`; `total_synapses=2` |
| 5d:random_graph | `first_response_latency=1`; `last_response_latency=1`; `max_synaptic_current_targets=1`; `peak_spike_rate=1`; `synaptic_activity_ticks=2`; `ticks_requested=100000`; `total_synapses=2` |
| learning:learning_off | `final_mean_weight=0.05`; `holdout_trial_count=4`; `initial_mean_weight=0.05`; `mean_weight_delta=0`; `p_success_after=0`; `p_success_before=0`; `protocol_version=1`; `reward_weight_updates=0`; `rewards_received=0`; `train_trial_count=12`; `validation_trial_count=4` |
| learning:learning_on | `final_mean_weight=0.51728`; `holdout_trial_count=4`; `initial_mean_weight=0.05`; `mean_weight_delta=0.46728`; `p_success_after=1`; `p_success_before=0`; `protocol_version=1`; `reward_weight_updates=576`; `rewards_received=12`; `train_trial_count=12`; `validation_trial_count=4` |
| learning:sham_replay | `final_mean_weight=0.05`; `holdout_trial_count=4`; `initial_mean_weight=0.05`; `mean_weight_delta=0`; `p_success_after=0`; `p_success_before=0`; `protocol_version=1`; `reward_weight_updates=0`; `rewards_received=12`; `train_trial_count=12`; `validation_trial_count=4` |
| ping:recurrence_off | `first_response_latency=2`; `last_response_latency=2`; `max_synaptic_current_targets=1`; `peak_spike_rate=1`; `reproducibility_sample_count=3`; `synaptic_activity_ticks=2`; `ticks_requested=100000`; `total_synapses=2` |
| ping:recurrence_on | `first_response_latency=2`; `last_response_latency=62`; `max_synaptic_current_targets=1`; `peak_spike_rate=1`; `reproducibility_sample_count=3`; `return_latency=3`; `synaptic_activity_ticks=33`; `ticks_requested=100000`; `total_synapses=3` |
| regulation:chronic_pressure | `functional_activation=0.666667`; `functional_safety=0`; `functional_uncertainty=0.428571`; `functional_valence=-1`; `regulatory_continuity_risk=1`; `regulatory_energy_reserve=0.333333`; `regulatory_resource_pressure=0.666667`; `regulatory_sensory_integrity=1`; `regulatory_thermal_margin=0.333333` |
| regulation:nominal | `functional_activation=0`; `functional_safety=1`; `functional_uncertainty=0.428571`; `functional_valence=1`; `regulatory_continuity_risk=0`; `regulatory_energy_reserve=1`; `regulatory_resource_pressure=0`; `regulatory_sensory_integrity=1`; `regulatory_thermal_margin=1` |
| regulation:telemetry_unknown | `functional_uncertainty=0.964286`; `regulatory_sensory_integrity=0.25` |
| stdp:productive_reward_stdp | `baseline_probes_executed=9`; `baseline_target_peak_v=-65`; `final_mean_weight=0.51728`; `holdout_episodes_executed=4`; `holdout_success_fraction=1`; `holdout_trial_count=4`; `initial_mean_weight=0.05`; `mean_weight_delta=0.46728`; `post_training_probes_executed=9`; `presynaptic_neurons=48`; `protocol_version=1`; `reward_weight_updates=576`; `rewards_applied=12`; `rewards_received=12`; `train_trial_count=12`; `trained_target_peak_v=26.2398`; `trained_target_spike_tick=4`; `training_trials=20`; `validation_episodes_executed=4`; `validation_success_fraction=1`; `validation_trial_count=4` |
| temporal:fast_medium_slow | `ticks_requested=100000` |
| time:100 | `duration_seconds=0.000833067`; `ticks=100`; `ticks_per_second=126116`; `ticks_requested=100000` |
| time:1000 | `duration_seconds=0.0072909`; `ticks=1000`; `ticks_per_second=137694`; `ticks_requested=100000` |
| time:10000 | `duration_seconds=0.0713175`; `ticks=10000`; `ticks_per_second=140478`; `ticks_requested=100000` |
| time:100000 | `duration_seconds=0.736103`; `ticks=100000`; `ticks_per_second=135986`; `ticks_requested=100000` |

#### Primäre und weitere boolesche Endpunkte

| Condition | Outcome | n | true | false | all_true |
| --- | --- | ---: | ---: | ---: | --- |
| 5d:1d | `stopped_on_quiescence` | 3 | 0 | 3 | False |
| 5d:2d | `stopped_on_quiescence` | 3 | 0 | 3 | False |
| 5d:3d | `stopped_on_quiescence` | 3 | 0 | 3 | False |
| 5d:5d | `stopped_on_quiescence` | 3 | 0 | 3 | False |
| 5d:5d_shuffled | `stopped_on_quiescence` | 3 | 0 | 3 | False |
| 5d:random_graph | `stopped_on_quiescence` | 3 | 0 | 3 | False |
| learning:learning_off | `after_greater_than_before` | 3 | 0 | 3 | False |
| learning:learning_off | `success_after` | 3 | 0 | 3 | False |
| learning:learning_off | `success_before` | 3 | 0 | 3 | False |
| learning:learning_on | `after_greater_than_before` | 3 | 3 | 0 | True |
| learning:learning_on | `success_after` | 3 | 3 | 0 | True |
| learning:learning_on | `success_before` | 3 | 0 | 3 | False |
| learning:sham_replay | `after_greater_than_before` | 3 | 0 | 3 | False |
| learning:sham_replay | `success_after` | 3 | 0 | 3 | False |
| learning:sham_replay | `success_before` | 3 | 0 | 3 | False |
| ping:recurrence_off | `reproducible_across_seeds` | 3 | 3 | 0 | True |
| ping:recurrence_off | `stopped_on_quiescence` | 3 | 0 | 3 | False |
| ping:recurrence_on | `reproducible_across_seeds` | 3 | 3 | 0 | True |
| ping:recurrence_on | `stopped_on_quiescence` | 3 | 0 | 3 | False |
| stdp:productive_reward_stdp | `baseline_target_spiked` | 3 | 0 | 3 | False |
| stdp:productive_reward_stdp | `generalization_success` | 3 | 3 | 0 | True |
| stdp:productive_reward_stdp | `partition_counts_are_declared` | 3 | 0 | 3 | False |
| stdp:productive_reward_stdp | `trained_target_spiked` | 3 | 3 | 0 | True |

### 5.3 Inter-Spike-Intervalle

- `5d:1d`: n=6, mean=1, median=1, min=1, max=1 Ticks.
- `5d:2d`: n=6, mean=1, median=1, min=1, max=1 Ticks.
- `5d:3d`: n=6, mean=1, median=1, min=1, max=1 Ticks.
- `5d:5d`: n=6, mean=1, median=1, min=1, max=1 Ticks.
- `5d:5d_shuffled`: n=6, mean=1, median=1, min=1, max=1 Ticks.
- `5d:random_graph`: n=6, mean=1, median=1, min=1, max=1 Ticks.
- `ping:recurrence_off`: n=6, mean=1, median=1, min=1, max=1 Ticks.
- `ping:recurrence_on`: n=96, mean=1.9375, median=2, min=1, max=4 Ticks.

### 5.4 Temporal-State-Horizonte

Die Diskrepanzwerte stammen aus Zustandsvergleichen gegen Referenzticks. Sie sind **keine Spike-Metrik** und koennen deshalb auch dann definiert sein, wenn `total_spikes = 0` ist. Ein solcher Lauf ist fuer Spike-basierte Aussagen quieszent, kann aber weiterhin den registrierten Zustandsvergleich ausfuehren.

- `fast`: Referenzvergleiche=299994; discrepancy mean=2.62576e-05, max=0.952011; nonzero=3237 (0.0107902); mean(nonzero)=0.00243346.
- `medium`: Referenzvergleiche=299988; discrepancy mean=3.78343e-05, max=1.15894; nonzero=3300 (0.0110004); mean(nonzero)=0.00343934.
- `slow`: Referenzvergleiche=299982; discrepancy mean=4.61094e-05, max=1.17842; nonzero=3336 (0.0111207); mean(nonzero)=0.00414628.

## 6. Einzelne Läufe

| Seed | Condition | Ticks | Spikes | Syn. events | Aktivierte Neuronen | Recurrent events | Depth | Runtime error |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 42 | ping:recurrence_off | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 42 | ping:recurrence_on | 100000 | 33 | 33 | 3 | 10 | 61 | — |
| 43 | ping:recurrence_off | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 43 | ping:recurrence_on | 100000 | 33 | 33 | 3 | 10 | 61 | — |
| 44 | ping:recurrence_off | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 44 | ping:recurrence_on | 100000 | 33 | 33 | 3 | 10 | 61 | — |
| 42 | temporal:fast_medium_slow | 100000 | 0 | — | — | — | — | — |
| 43 | temporal:fast_medium_slow | 100000 | 0 | — | — | — | — | — |
| 44 | temporal:fast_medium_slow | 100000 | 0 | — | — | — | — | — |
| 42 | stdp:productive_reward_stdp | — | — | — | — | — | — | — |
| 43 | stdp:productive_reward_stdp | — | — | — | — | — | — | — |
| 44 | stdp:productive_reward_stdp | — | — | — | — | — | — | — |
| 42 | learning:learning_on | — | — | — | — | — | — | — |
| 42 | learning:learning_off | — | — | — | — | — | — | — |
| 42 | learning:sham_replay | — | — | — | — | — | — | — |
| 43 | learning:learning_on | — | — | — | — | — | — | — |
| 43 | learning:learning_off | — | — | — | — | — | — | — |
| 43 | learning:sham_replay | — | — | — | — | — | — | — |
| 44 | learning:learning_on | — | — | — | — | — | — | — |
| 44 | learning:learning_off | — | — | — | — | — | — | — |
| 44 | learning:sham_replay | — | — | — | — | — | — | — |
| 42 | time:100 | 100 | — | — | — | — | — | — |
| 42 | time:1000 | 1000 | — | — | — | — | — | — |
| 42 | time:10000 | 10000 | — | — | — | — | — | — |
| 42 | time:100000 | 100000 | — | — | — | — | — | — |
| 43 | time:100 | 100 | — | — | — | — | — | — |
| 43 | time:1000 | 1000 | — | — | — | — | — | — |
| 43 | time:10000 | 10000 | — | — | — | — | — | — |
| 43 | time:100000 | 100000 | — | — | — | — | — | — |
| 44 | time:100 | 100 | — | — | — | — | — | — |
| 44 | time:1000 | 1000 | — | — | — | — | — | — |
| 44 | time:10000 | 10000 | — | — | — | — | — | — |
| 44 | time:100000 | 100000 | — | — | — | — | — | — |
| 42 | 5d:1d | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 42 | 5d:2d | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 42 | 5d:3d | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 42 | 5d:5d | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 42 | 5d:5d_shuffled | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 42 | 5d:random_graph | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 43 | 5d:1d | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 43 | 5d:2d | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 43 | 5d:3d | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 43 | 5d:5d | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 43 | 5d:5d_shuffled | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 43 | 5d:random_graph | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 44 | 5d:1d | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 44 | 5d:2d | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 44 | 5d:3d | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 44 | 5d:5d | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 44 | 5d:5d_shuffled | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 44 | 5d:random_graph | 100000 | 3 | 2 | 3 | 0 | 1 | — |
| 42 | regulation:nominal | — | — | — | — | — | — | — |
| 42 | regulation:chronic_pressure | — | — | — | — | — | — | — |
| 42 | regulation:telemetry_unknown | — | — | — | — | — | — | — |
| 43 | regulation:nominal | — | — | — | — | — | — | — |
| 43 | regulation:chronic_pressure | — | — | — | — | — | — | — |
| 43 | regulation:telemetry_unknown | — | — | — | — | — | — | — |
| 44 | regulation:nominal | — | — | — | — | — | — | — |
| 44 | regulation:chronic_pressure | — | — | — | — | — | — | — |
| 44 | regulation:telemetry_unknown | — | — | — | — | — | — | — |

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
- `DATA/raw/run-0000-ping-recurrence_off-seed-42.json.gz`
- `DATA/raw/run-0001-ping-recurrence_on-seed-42.json.gz`
- `DATA/raw/run-0002-ping-recurrence_off-seed-43.json.gz`
- `DATA/raw/run-0003-ping-recurrence_on-seed-43.json.gz`
- `DATA/raw/run-0004-ping-recurrence_off-seed-44.json.gz`
- `DATA/raw/run-0005-ping-recurrence_on-seed-44.json.gz`
- `DATA/raw/run-0006-temporal-fast_medium_slow-seed-42.json.gz`
- `DATA/raw/run-0007-temporal-fast_medium_slow-seed-43.json.gz`
- `DATA/raw/run-0008-temporal-fast_medium_slow-seed-44.json.gz`
- `DATA/raw/run-0009-stdp-productive_reward_stdp-seed-42.json.gz`
- `DATA/raw/run-0010-stdp-productive_reward_stdp-seed-43.json.gz`
- `DATA/raw/run-0011-stdp-productive_reward_stdp-seed-44.json.gz`
- `DATA/raw/run-0012-learning-learning_on-seed-42.json.gz`
- `DATA/raw/run-0013-learning-learning_off-seed-42.json.gz`
- `DATA/raw/run-0014-learning-sham_replay-seed-42.json.gz`
- `DATA/raw/run-0015-learning-learning_on-seed-43.json.gz`
- `DATA/raw/run-0016-learning-learning_off-seed-43.json.gz`
- `DATA/raw/run-0017-learning-sham_replay-seed-43.json.gz`
- `DATA/raw/run-0018-learning-learning_on-seed-44.json.gz`
- `DATA/raw/run-0019-learning-learning_off-seed-44.json.gz`
- `DATA/raw/run-0020-learning-sham_replay-seed-44.json.gz`
- `DATA/raw/run-0021-time-100-seed-42.json.gz`
- `DATA/raw/run-0022-time-1000-seed-42.json.gz`
- `DATA/raw/run-0023-time-10000-seed-42.json.gz`
- `DATA/raw/run-0024-time-100000-seed-42.json.gz`
- `DATA/raw/run-0025-time-100-seed-43.json.gz`
- `DATA/raw/run-0026-time-1000-seed-43.json.gz`
- `DATA/raw/run-0027-time-10000-seed-43.json.gz`
- `DATA/raw/run-0028-time-100000-seed-43.json.gz`
- `DATA/raw/run-0029-time-100-seed-44.json.gz`
- `DATA/raw/run-0030-time-1000-seed-44.json.gz`
- `DATA/raw/run-0031-time-10000-seed-44.json.gz`
- `DATA/raw/run-0032-time-100000-seed-44.json.gz`
- `DATA/raw/run-0033-5d-1d-seed-42.json.gz`
- `DATA/raw/run-0034-5d-2d-seed-42.json.gz`
- `DATA/raw/run-0035-5d-3d-seed-42.json.gz`
- `DATA/raw/run-0036-5d-5d-seed-42.json.gz`
- `DATA/raw/run-0037-5d-5d_shuffled-seed-42.json.gz`
- `DATA/raw/run-0038-5d-random_graph-seed-42.json.gz`
- `DATA/raw/run-0039-5d-1d-seed-43.json.gz`
- `DATA/raw/run-0040-5d-2d-seed-43.json.gz`
- `DATA/raw/run-0041-5d-3d-seed-43.json.gz`
- `DATA/raw/run-0042-5d-5d-seed-43.json.gz`
- `DATA/raw/run-0043-5d-5d_shuffled-seed-43.json.gz`
- `DATA/raw/run-0044-5d-random_graph-seed-43.json.gz`
- `DATA/raw/run-0045-5d-1d-seed-44.json.gz`
- `DATA/raw/run-0046-5d-2d-seed-44.json.gz`
- `DATA/raw/run-0047-5d-3d-seed-44.json.gz`
- `DATA/raw/run-0048-5d-5d-seed-44.json.gz`
- `DATA/raw/run-0049-5d-5d_shuffled-seed-44.json.gz`
- `DATA/raw/run-0050-5d-random_graph-seed-44.json.gz`
- `DATA/raw/run-0051-regulation-nominal-seed-42.json.gz`
- `DATA/raw/run-0052-regulation-chronic_pressure-seed-42.json.gz`
- `DATA/raw/run-0053-regulation-telemetry_unknown-seed-42.json.gz`
- `DATA/raw/run-0054-regulation-nominal-seed-43.json.gz`
- `DATA/raw/run-0055-regulation-chronic_pressure-seed-43.json.gz`
- `DATA/raw/run-0056-regulation-telemetry_unknown-seed-43.json.gz`
- `DATA/raw/run-0057-regulation-nominal-seed-44.json.gz`
- `DATA/raw/run-0058-regulation-chronic_pressure-seed-44.json.gz`
- `DATA/raw/run-0059-regulation-telemetry_unknown-seed-44.json.gz`
- `DATA/runs_compact.json`
- `DATA/runs_index.json`
- `manifest.json`
- `report.md`
- `workflow.json`

## 10. Wissenschaftliche Grenze und Schlussfolgerung

Die technischen Laufdaten duerfen deskriptiv ausgewertet werden. Eine Hypothese gilt dadurch nicht automatisch als bestaetigt oder widerlegt. Kausale Aussagen sind nur fuer explizit kontrollierte Interventionen und nur innerhalb des simulierten Systems zulaessig; biologische Generalisierung erfordert zusaetzliche Evidenz. Die KI-Auswertung ist post-hoc und besitzt keine Evidenzfreigabe.

**Gesamtstatus:** technische Ausfuehrung `completed`, Tick-Vertrag `SATISFIED`, semantische Zuordnung `DIRECT_MATCH`, wissenschaftliche Evidenz `false` bis zur menschlichen Review/Freigabe.
