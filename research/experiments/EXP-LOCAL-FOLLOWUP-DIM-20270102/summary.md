# EXP-LOCAL-FOLLOWUP-DIM-20270102: Wissenschaftliche Zusammenfassung

Diese Zusammenfassung wird deterministisch aus Manifest, Workflow, DATA und — sofern vorhanden — dem AIRR aufgebaut. Zahlen und Formeln stammen aus den gespeicherten Laufdaten beziehungsweise dem deterministischen Statistics Engine; KI-Text bleibt davon getrennt.

## 1. Identifikation und Status

- Experimentstatus: `completed`
- Forschungsfrage: `RQ-EVAL-001`
- Hypothese: `H-EVAL-001-A`
- Protokoll: `dimensional_connectivity_v1`
- Durchlaeufe: `130`
- Seeds: `[20001, 20002, 20003, 20004, 20005, 20006, 20007, 20008, 20009, 20010]`
- Angeforderte Ticks: `256`
- Tickgebundene SNN-Läufe (PING/TEMP/5D): `256 .. 256` ausgeführte Ticks
- Tick-Vertrag: `SATISFIED`
- TIME-Ladder: Der angeforderte Endpunkt wird je Seed separat validiert; Zwischenstufen duerfen kleiner sein.
- Trial-/Regulationsprotokolle: Interne Versuchszyklen sind nicht mit `ticks_executed` gleichzusetzen und werden nicht in die SNN-Tickspanne eingerechnet.
- Laufmodus: `EXPLORATORY`
- Netzwerkmodus: `OFFLINE`

## 2. Semantische Konsistenz

- RQ/Condition-Pruefung: `NOT_AUTOMATICALLY_CLASSIFIED`
- Evidence Readiness: `BLOCKED_UNCLASSIFIED_SEMANTICS`
- Begründung: Keine automatische semantische Regel fuer diese RQ-Familie registriert.
- Beobachtete Conditions: `fixed_graph_label_2d, fixed_graph_label_3d, fixed_graph_label_4d, fixed_graph_label_5d, fixed_graph_label_6d, fixed_graph_label_8d, geometry_2d, geometry_3d, geometry_4d, geometry_5d, geometry_6d, geometry_8d, random_graph`

`DIRECT_MATCH` bezeichnet einen gezielten RQ-spezifischen Lauf. `CONTAINS_MATCH` bedeutet, dass die passende Teilstudie innerhalb einer Gesamtsuite enthalten ist; nur diese Teilstudie ist primaer fuer die registrierte RQ auszuwerten. `MISMATCH` blockiert die Nutzung als Evidenz fuer die registrierte Forschungsfrage, auch wenn die technische Ausfuehrung fehlerfrei war.

## 3. Ausfuehrungsparameter

- Titel: RQ-EVAL-001 registered dimensional connectivity repeat
- Bedingungen: geometry_2d; geometry_3d; geometry_4d; geometry_5d; geometry_6d; geometry_8d; fixed_graph_label_2d; fixed_graph_label_3d; fixed_graph_label_4d; fixed_graph_label_5d; fixed_graph_label_6d; fixed_graph_label_8d; random_graph
- Notizen: Owner requested dimensional ablation; repeat of frozen exploratory fixed seed design. Current source b4335cd5a5a60fc99348f2a82e60fde3452bf734, 10 registered seeds 20001–20010, 256 ticks, registered conditions. Not fresh-seed replication, no confirmatory EVID promotion.
- Konfiguration: `F:\MHRN\configs\learning_experiment.yaml`
- Config SHA-256: `6f6cd457caf6216c286fee47ef03b529a0b496ed2dd53ee96b85d3b51e7b3a1c`
- Git Commit: `b4335cd5a5a60fc99348f2a82e60fde3452bf734`
- Git dirty: `False`
- Runtime: `14.842894999994314` s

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
| fixed_graph_label_2d | 10 | 20001,20002,20003,20004,20005,20006,20007,20008,20009,20010 | 256 | 1157.3 | — | — | — | — |
| fixed_graph_label_3d | 10 | 20001,20002,20003,20004,20005,20006,20007,20008,20009,20010 | 256 | 1157.3 | — | — | — | — |
| fixed_graph_label_4d | 10 | 20001,20002,20003,20004,20005,20006,20007,20008,20009,20010 | 256 | 1157.3 | — | — | — | — |
| fixed_graph_label_5d | 10 | 20001,20002,20003,20004,20005,20006,20007,20008,20009,20010 | 256 | 1157.3 | — | — | — | — |
| fixed_graph_label_6d | 10 | 20001,20002,20003,20004,20005,20006,20007,20008,20009,20010 | 256 | 1157.3 | — | — | — | — |
| fixed_graph_label_8d | 10 | 20001,20002,20003,20004,20005,20006,20007,20008,20009,20010 | 256 | 1157.3 | — | — | — | — |
| geometry_2d | 10 | 20001,20002,20003,20004,20005,20006,20007,20008,20009,20010 | 256 | 1226.7 | — | — | — | — |
| geometry_3d | 10 | 20001,20002,20003,20004,20005,20006,20007,20008,20009,20010 | 256 | 1222.1 | — | — | — | — |
| geometry_4d | 10 | 20001,20002,20003,20004,20005,20006,20007,20008,20009,20010 | 256 | 1159.1 | — | — | — | — |
| geometry_5d | 10 | 20001,20002,20003,20004,20005,20006,20007,20008,20009,20010 | 256 | 1157.3 | — | — | — | — |
| geometry_6d | 10 | 20001,20002,20003,20004,20005,20006,20007,20008,20009,20010 | 256 | 1155.6 | — | — | — | — |
| geometry_8d | 10 | 20001,20002,20003,20004,20005,20006,20007,20008,20009,20010 | 256 | 1095.4 | — | — | — | — |
| random_graph | 10 | 20001,20002,20003,20004,20005,20006,20007,20008,20009,20010 | 256 | 1152.1 | — | — | — | — |

**Wichtig:** `—` bedeutet in dieser Tabelle ausschließlich, dass die jeweilige SNN-Metrik für diese Bedingung nicht definiert oder nicht erhoben wird. Es bedeutet **nicht**, dass für die Bedingung keine DATA vorliegen. Protokollspezifische Messwerte werden direkt darunter ausgewiesen.

### 5.1 Protokollspezifische Metrikabdeckung

| Condition | zusätzliche numerische Mittelwerte |
| --- | --- |
| fixed_graph_label_2d | `active_neuron_fraction=0.998437`; `core_id_dimensions=5`; `dimensions_external_geometry=2`; `first_output_tick=4.5`; `neurons=128`; `out_degree=8`; `output_spikes=77`; `simulation_seconds=0.0918252`; `synapses=1024`; `weight=20` |
| fixed_graph_label_3d | `active_neuron_fraction=0.998437`; `core_id_dimensions=5`; `dimensions_external_geometry=3`; `first_output_tick=4.5`; `neurons=128`; `out_degree=8`; `output_spikes=77`; `simulation_seconds=0.0891323`; `synapses=1024`; `weight=20` |
| fixed_graph_label_4d | `active_neuron_fraction=0.998437`; `core_id_dimensions=5`; `dimensions_external_geometry=4`; `first_output_tick=4.5`; `neurons=128`; `out_degree=8`; `output_spikes=77`; `simulation_seconds=0.0939442`; `synapses=1024`; `weight=20` |
| fixed_graph_label_5d | `active_neuron_fraction=0.998437`; `core_id_dimensions=5`; `dimensions_external_geometry=5`; `first_output_tick=4.5`; `neurons=128`; `out_degree=8`; `output_spikes=77`; `simulation_seconds=0.0956594`; `synapses=1024`; `weight=20` |
| fixed_graph_label_6d | `active_neuron_fraction=0.998437`; `core_id_dimensions=5`; `dimensions_external_geometry=6`; `first_output_tick=4.5`; `neurons=128`; `out_degree=8`; `output_spikes=77`; `simulation_seconds=0.0994436`; `synapses=1024`; `weight=20` |
| fixed_graph_label_8d | `active_neuron_fraction=0.998437`; `core_id_dimensions=5`; `dimensions_external_geometry=8`; `first_output_tick=4.5`; `neurons=128`; `out_degree=8`; `output_spikes=77`; `simulation_seconds=0.0945581`; `synapses=1024`; `weight=20` |
| geometry_2d | `active_neuron_fraction=0.994531`; `core_id_dimensions=5`; `dimensions_external_geometry=2`; `first_output_tick=4.9`; `neurons=128`; `out_degree=8`; `output_spikes=71.7`; `simulation_seconds=0.105105`; `synapses=1024`; `weight=20` |
| geometry_3d | `active_neuron_fraction=0.998437`; `core_id_dimensions=5`; `dimensions_external_geometry=3`; `first_output_tick=4.5`; `neurons=128`; `out_degree=8`; `output_spikes=80`; `simulation_seconds=0.102185`; `synapses=1024`; `weight=20` |
| geometry_4d | `active_neuron_fraction=0.997656`; `core_id_dimensions=5`; `dimensions_external_geometry=4`; `first_output_tick=4.7`; `neurons=128`; `out_degree=8`; `output_spikes=74.8`; `simulation_seconds=0.102229`; `synapses=1024`; `weight=20` |
| geometry_5d | `active_neuron_fraction=0.998437`; `core_id_dimensions=5`; `dimensions_external_geometry=5`; `first_output_tick=4.5`; `neurons=128`; `out_degree=8`; `output_spikes=77`; `simulation_seconds=0.0961675`; `synapses=1024`; `weight=20` |
| geometry_6d | `active_neuron_fraction=0.995313`; `core_id_dimensions=5`; `dimensions_external_geometry=6`; `first_output_tick=4.2`; `neurons=128`; `out_degree=8`; `output_spikes=76.2`; `simulation_seconds=0.0928987`; `synapses=1024`; `weight=20` |
| geometry_8d | `active_neuron_fraction=0.991406`; `core_id_dimensions=5`; `dimensions_external_geometry=8`; `first_output_tick=4`; `neurons=128`; `out_degree=8`; `output_spikes=74.2`; `simulation_seconds=0.0904751`; `synapses=1024`; `weight=20` |
| random_graph | `active_neuron_fraction=1`; `core_id_dimensions=5`; `dimensions_external_geometry=5`; `first_output_tick=5.1`; `neurons=128`; `out_degree=8`; `output_spikes=69.6`; `simulation_seconds=0.113403`; `synapses=1024`; `weight=20` |

#### Primäre und weitere boolesche Endpunkte

| Condition | Outcome | n | true | false | all_true |
| --- | --- | ---: | ---: | ---: | --- |
| fixed_graph_label_2d | `finite_state` | 10 | 10 | 0 | True |
| fixed_graph_label_2d | `learning_enabled` | 10 | 0 | 10 | False |
| fixed_graph_label_3d | `finite_state` | 10 | 10 | 0 | True |
| fixed_graph_label_3d | `learning_enabled` | 10 | 0 | 10 | False |
| fixed_graph_label_4d | `finite_state` | 10 | 10 | 0 | True |
| fixed_graph_label_4d | `learning_enabled` | 10 | 0 | 10 | False |
| fixed_graph_label_5d | `finite_state` | 10 | 10 | 0 | True |
| fixed_graph_label_5d | `learning_enabled` | 10 | 0 | 10 | False |
| fixed_graph_label_6d | `finite_state` | 10 | 10 | 0 | True |
| fixed_graph_label_6d | `learning_enabled` | 10 | 0 | 10 | False |
| fixed_graph_label_8d | `finite_state` | 10 | 10 | 0 | True |
| fixed_graph_label_8d | `learning_enabled` | 10 | 0 | 10 | False |
| geometry_2d | `finite_state` | 10 | 10 | 0 | True |
| geometry_2d | `learning_enabled` | 10 | 0 | 10 | False |
| geometry_3d | `finite_state` | 10 | 10 | 0 | True |
| geometry_3d | `learning_enabled` | 10 | 0 | 10 | False |
| geometry_4d | `finite_state` | 10 | 10 | 0 | True |
| geometry_4d | `learning_enabled` | 10 | 0 | 10 | False |
| geometry_5d | `finite_state` | 10 | 10 | 0 | True |
| geometry_5d | `learning_enabled` | 10 | 0 | 10 | False |
| geometry_6d | `finite_state` | 10 | 10 | 0 | True |
| geometry_6d | `learning_enabled` | 10 | 0 | 10 | False |
| geometry_8d | `finite_state` | 10 | 10 | 0 | True |
| geometry_8d | `learning_enabled` | 10 | 0 | 10 | False |
| random_graph | `finite_state` | 10 | 10 | 0 | True |
| random_graph | `learning_enabled` | 10 | 0 | 10 | False |

## 6. Einzelne Läufe

| Seed | Condition | Ticks | Spikes | Syn. events | Aktivierte Neuronen | Recurrent events | Depth | Runtime error |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 20001 | geometry_2d | 256 | 1220 | — | — | — | — | — |
| 20001 | geometry_3d | 256 | 1251 | — | — | — | — | — |
| 20001 | geometry_4d | 256 | 1133 | — | — | — | — | — |
| 20001 | geometry_5d | 256 | 1137 | — | — | — | — | — |
| 20001 | geometry_6d | 256 | 1238 | — | — | — | — | — |
| 20001 | geometry_8d | 256 | 1116 | — | — | — | — | — |
| 20001 | fixed_graph_label_2d | 256 | 1137 | — | — | — | — | — |
| 20001 | fixed_graph_label_3d | 256 | 1137 | — | — | — | — | — |
| 20001 | fixed_graph_label_4d | 256 | 1137 | — | — | — | — | — |
| 20001 | fixed_graph_label_5d | 256 | 1137 | — | — | — | — | — |
| 20001 | fixed_graph_label_6d | 256 | 1137 | — | — | — | — | — |
| 20001 | fixed_graph_label_8d | 256 | 1137 | — | — | — | — | — |
| 20001 | random_graph | 256 | 1320 | — | — | — | — | — |
| 20002 | geometry_2d | 256 | 1233 | — | — | — | — | — |
| 20002 | geometry_3d | 256 | 1243 | — | — | — | — | — |
| 20002 | geometry_4d | 256 | 1123 | — | — | — | — | — |
| 20002 | geometry_5d | 256 | 1190 | — | — | — | — | — |
| 20002 | geometry_6d | 256 | 1190 | — | — | — | — | — |
| 20002 | geometry_8d | 256 | 1123 | — | — | — | — | — |
| 20002 | fixed_graph_label_2d | 256 | 1190 | — | — | — | — | — |
| 20002 | fixed_graph_label_3d | 256 | 1190 | — | — | — | — | — |
| 20002 | fixed_graph_label_4d | 256 | 1190 | — | — | — | — | — |
| 20002 | fixed_graph_label_5d | 256 | 1190 | — | — | — | — | — |
| 20002 | fixed_graph_label_6d | 256 | 1190 | — | — | — | — | — |
| 20002 | fixed_graph_label_8d | 256 | 1190 | — | — | — | — | — |
| 20002 | random_graph | 256 | 784 | — | — | — | — | — |
| 20003 | geometry_2d | 256 | 1251 | — | — | — | — | — |
| 20003 | geometry_3d | 256 | 1260 | — | — | — | — | — |
| 20003 | geometry_4d | 256 | 1175 | — | — | — | — | — |
| 20003 | geometry_5d | 256 | 1172 | — | — | — | — | — |
| 20003 | geometry_6d | 256 | 1144 | — | — | — | — | — |
| 20003 | geometry_8d | 256 | 1136 | — | — | — | — | — |
| 20003 | fixed_graph_label_2d | 256 | 1172 | — | — | — | — | — |
| 20003 | fixed_graph_label_3d | 256 | 1172 | — | — | — | — | — |
| 20003 | fixed_graph_label_4d | 256 | 1172 | — | — | — | — | — |
| 20003 | fixed_graph_label_5d | 256 | 1172 | — | — | — | — | — |
| 20003 | fixed_graph_label_6d | 256 | 1172 | — | — | — | — | — |
| 20003 | fixed_graph_label_8d | 256 | 1172 | — | — | — | — | — |
| 20003 | random_graph | 256 | 753 | — | — | — | — | — |
| 20004 | geometry_2d | 256 | 1299 | — | — | — | — | — |
| 20004 | geometry_3d | 256 | 1242 | — | — | — | — | — |
| 20004 | geometry_4d | 256 | 1097 | — | — | — | — | — |
| 20004 | geometry_5d | 256 | 1163 | — | — | — | — | — |
| 20004 | geometry_6d | 256 | 1157 | — | — | — | — | — |
| 20004 | geometry_8d | 256 | 1062 | — | — | — | — | — |
| 20004 | fixed_graph_label_2d | 256 | 1163 | — | — | — | — | — |
| 20004 | fixed_graph_label_3d | 256 | 1163 | — | — | — | — | — |
| 20004 | fixed_graph_label_4d | 256 | 1163 | — | — | — | — | — |
| 20004 | fixed_graph_label_5d | 256 | 1163 | — | — | — | — | — |
| 20004 | fixed_graph_label_6d | 256 | 1163 | — | — | — | — | — |
| 20004 | fixed_graph_label_8d | 256 | 1163 | — | — | — | — | — |
| 20004 | random_graph | 256 | 787 | — | — | — | — | — |
| 20005 | geometry_2d | 256 | 1267 | — | — | — | — | — |
| 20005 | geometry_3d | 256 | 1190 | — | — | — | — | — |
| 20005 | geometry_4d | 256 | 1196 | — | — | — | — | — |
| 20005 | geometry_5d | 256 | 1151 | — | — | — | — | — |
| 20005 | geometry_6d | 256 | 1138 | — | — | — | — | — |
| 20005 | geometry_8d | 256 | 1084 | — | — | — | — | — |
| 20005 | fixed_graph_label_2d | 256 | 1151 | — | — | — | — | — |
| 20005 | fixed_graph_label_3d | 256 | 1151 | — | — | — | — | — |
| 20005 | fixed_graph_label_4d | 256 | 1151 | — | — | — | — | — |
| 20005 | fixed_graph_label_5d | 256 | 1151 | — | — | — | — | — |
| 20005 | fixed_graph_label_6d | 256 | 1151 | — | — | — | — | — |
| 20005 | fixed_graph_label_8d | 256 | 1151 | — | — | — | — | — |
| 20005 | random_graph | 256 | 1304 | — | — | — | — | — |
| 20006 | geometry_2d | 256 | 1212 | — | — | — | — | — |
| 20006 | geometry_3d | 256 | 1273 | — | — | — | — | — |
| 20006 | geometry_4d | 256 | 1170 | — | — | — | — | — |
| 20006 | geometry_5d | 256 | 1143 | — | — | — | — | — |
| 20006 | geometry_6d | 256 | 1198 | — | — | — | — | — |
| 20006 | geometry_8d | 256 | 1061 | — | — | — | — | — |
| 20006 | fixed_graph_label_2d | 256 | 1143 | — | — | — | — | — |
| 20006 | fixed_graph_label_3d | 256 | 1143 | — | — | — | — | — |
| 20006 | fixed_graph_label_4d | 256 | 1143 | — | — | — | — | — |
| 20006 | fixed_graph_label_5d | 256 | 1143 | — | — | — | — | — |
| 20006 | fixed_graph_label_6d | 256 | 1143 | — | — | — | — | — |
| 20006 | fixed_graph_label_8d | 256 | 1143 | — | — | — | — | — |
| 20006 | random_graph | 256 | 1292 | — | — | — | — | — |
| 20007 | geometry_2d | 256 | 1262 | — | — | — | — | — |
| 20007 | geometry_3d | 256 | 1173 | — | — | — | — | — |
| 20007 | geometry_4d | 256 | 1187 | — | — | — | — | — |
| 20007 | geometry_5d | 256 | 1130 | — | — | — | — | — |
| 20007 | geometry_6d | 256 | 1063 | — | — | — | — | — |
| 20007 | geometry_8d | 256 | 1125 | — | — | — | — | — |
| 20007 | fixed_graph_label_2d | 256 | 1130 | — | — | — | — | — |
| 20007 | fixed_graph_label_3d | 256 | 1130 | — | — | — | — | — |
| 20007 | fixed_graph_label_4d | 256 | 1130 | — | — | — | — | — |
| 20007 | fixed_graph_label_5d | 256 | 1130 | — | — | — | — | — |
| 20007 | fixed_graph_label_6d | 256 | 1130 | — | — | — | — | — |
| 20007 | fixed_graph_label_8d | 256 | 1130 | — | — | — | — | — |
| 20007 | random_graph | 256 | 1309 | — | — | — | — | — |
| 20008 | geometry_2d | 256 | 1205 | — | — | — | — | — |
| 20008 | geometry_3d | 256 | 1182 | — | — | — | — | — |
| 20008 | geometry_4d | 256 | 1156 | — | — | — | — | — |
| 20008 | geometry_5d | 256 | 1096 | — | — | — | — | — |
| 20008 | geometry_6d | 256 | 1107 | — | — | — | — | — |
| 20008 | geometry_8d | 256 | 985 | — | — | — | — | — |
| 20008 | fixed_graph_label_2d | 256 | 1096 | — | — | — | — | — |
| 20008 | fixed_graph_label_3d | 256 | 1096 | — | — | — | — | — |
| 20008 | fixed_graph_label_4d | 256 | 1096 | — | — | — | — | — |
| 20008 | fixed_graph_label_5d | 256 | 1096 | — | — | — | — | — |
| 20008 | fixed_graph_label_6d | 256 | 1096 | — | — | — | — | — |
| 20008 | fixed_graph_label_8d | 256 | 1096 | — | — | — | — | — |
| 20008 | random_graph | 256 | 1337 | — | — | — | — | — |
| 20009 | geometry_2d | 256 | 1274 | — | — | — | — | — |
| 20009 | geometry_3d | 256 | 1187 | — | — | — | — | — |
| 20009 | geometry_4d | 256 | 1191 | — | — | — | — | — |
| 20009 | geometry_5d | 256 | 1222 | — | — | — | — | — |
| 20009 | geometry_6d | 256 | 1231 | — | — | — | — | — |
| 20009 | geometry_8d | 256 | 1214 | — | — | — | — | — |
| 20009 | fixed_graph_label_2d | 256 | 1222 | — | — | — | — | — |
| 20009 | fixed_graph_label_3d | 256 | 1222 | — | — | — | — | — |
| 20009 | fixed_graph_label_4d | 256 | 1222 | — | — | — | — | — |
| 20009 | fixed_graph_label_5d | 256 | 1222 | — | — | — | — | — |
| 20009 | fixed_graph_label_6d | 256 | 1222 | — | — | — | — | — |
| 20009 | fixed_graph_label_8d | 256 | 1222 | — | — | — | — | — |
| 20009 | random_graph | 256 | 1357 | — | — | — | — | — |
| 20010 | geometry_2d | 256 | 1044 | — | — | — | — | — |
| 20010 | geometry_3d | 256 | 1220 | — | — | — | — | — |
| 20010 | geometry_4d | 256 | 1163 | — | — | — | — | — |
| 20010 | geometry_5d | 256 | 1169 | — | — | — | — | — |
| 20010 | geometry_6d | 256 | 1090 | — | — | — | — | — |
| 20010 | geometry_8d | 256 | 1048 | — | — | — | — | — |
| 20010 | fixed_graph_label_2d | 256 | 1169 | — | — | — | — | — |
| 20010 | fixed_graph_label_3d | 256 | 1169 | — | — | — | — | — |
| 20010 | fixed_graph_label_4d | 256 | 1169 | — | — | — | — | — |
| 20010 | fixed_graph_label_5d | 256 | 1169 | — | — | — | — | — |
| 20010 | fixed_graph_label_6d | 256 | 1169 | — | — | — | — | — |
| 20010 | fixed_graph_label_8d | 256 | 1169 | — | — | — | — | — |
| 20010 | random_graph | 256 | 1278 | — | — | — | — | — |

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
- `DATA/raw/run-0000-geometry_2d-seed-20001.json.gz`
- `DATA/raw/run-0001-geometry_3d-seed-20001.json.gz`
- `DATA/raw/run-0002-geometry_4d-seed-20001.json.gz`
- `DATA/raw/run-0003-geometry_5d-seed-20001.json.gz`
- `DATA/raw/run-0004-geometry_6d-seed-20001.json.gz`
- `DATA/raw/run-0005-geometry_8d-seed-20001.json.gz`
- `DATA/raw/run-0006-fixed_graph_label_2d-seed-20001.json.gz`
- `DATA/raw/run-0007-fixed_graph_label_3d-seed-20001.json.gz`
- `DATA/raw/run-0008-fixed_graph_label_4d-seed-20001.json.gz`
- `DATA/raw/run-0009-fixed_graph_label_5d-seed-20001.json.gz`
- `DATA/raw/run-0010-fixed_graph_label_6d-seed-20001.json.gz`
- `DATA/raw/run-0011-fixed_graph_label_8d-seed-20001.json.gz`
- `DATA/raw/run-0012-random_graph-seed-20001.json.gz`
- `DATA/raw/run-0013-geometry_2d-seed-20002.json.gz`
- `DATA/raw/run-0014-geometry_3d-seed-20002.json.gz`
- `DATA/raw/run-0015-geometry_4d-seed-20002.json.gz`
- `DATA/raw/run-0016-geometry_5d-seed-20002.json.gz`
- `DATA/raw/run-0017-geometry_6d-seed-20002.json.gz`
- `DATA/raw/run-0018-geometry_8d-seed-20002.json.gz`
- `DATA/raw/run-0019-fixed_graph_label_2d-seed-20002.json.gz`
- `DATA/raw/run-0020-fixed_graph_label_3d-seed-20002.json.gz`
- `DATA/raw/run-0021-fixed_graph_label_4d-seed-20002.json.gz`
- `DATA/raw/run-0022-fixed_graph_label_5d-seed-20002.json.gz`
- `DATA/raw/run-0023-fixed_graph_label_6d-seed-20002.json.gz`
- `DATA/raw/run-0024-fixed_graph_label_8d-seed-20002.json.gz`
- `DATA/raw/run-0025-random_graph-seed-20002.json.gz`
- `DATA/raw/run-0026-geometry_2d-seed-20003.json.gz`
- `DATA/raw/run-0027-geometry_3d-seed-20003.json.gz`
- `DATA/raw/run-0028-geometry_4d-seed-20003.json.gz`
- `DATA/raw/run-0029-geometry_5d-seed-20003.json.gz`
- `DATA/raw/run-0030-geometry_6d-seed-20003.json.gz`
- `DATA/raw/run-0031-geometry_8d-seed-20003.json.gz`
- `DATA/raw/run-0032-fixed_graph_label_2d-seed-20003.json.gz`
- `DATA/raw/run-0033-fixed_graph_label_3d-seed-20003.json.gz`
- `DATA/raw/run-0034-fixed_graph_label_4d-seed-20003.json.gz`
- `DATA/raw/run-0035-fixed_graph_label_5d-seed-20003.json.gz`
- `DATA/raw/run-0036-fixed_graph_label_6d-seed-20003.json.gz`
- `DATA/raw/run-0037-fixed_graph_label_8d-seed-20003.json.gz`
- `DATA/raw/run-0038-random_graph-seed-20003.json.gz`
- `DATA/raw/run-0039-geometry_2d-seed-20004.json.gz`
- `DATA/raw/run-0040-geometry_3d-seed-20004.json.gz`
- `DATA/raw/run-0041-geometry_4d-seed-20004.json.gz`
- `DATA/raw/run-0042-geometry_5d-seed-20004.json.gz`
- `DATA/raw/run-0043-geometry_6d-seed-20004.json.gz`
- `DATA/raw/run-0044-geometry_8d-seed-20004.json.gz`
- `DATA/raw/run-0045-fixed_graph_label_2d-seed-20004.json.gz`
- `DATA/raw/run-0046-fixed_graph_label_3d-seed-20004.json.gz`
- `DATA/raw/run-0047-fixed_graph_label_4d-seed-20004.json.gz`
- `DATA/raw/run-0048-fixed_graph_label_5d-seed-20004.json.gz`
- `DATA/raw/run-0049-fixed_graph_label_6d-seed-20004.json.gz`
- `DATA/raw/run-0050-fixed_graph_label_8d-seed-20004.json.gz`
- `DATA/raw/run-0051-random_graph-seed-20004.json.gz`
- `DATA/raw/run-0052-geometry_2d-seed-20005.json.gz`
- `DATA/raw/run-0053-geometry_3d-seed-20005.json.gz`
- `DATA/raw/run-0054-geometry_4d-seed-20005.json.gz`
- `DATA/raw/run-0055-geometry_5d-seed-20005.json.gz`
- `DATA/raw/run-0056-geometry_6d-seed-20005.json.gz`
- `DATA/raw/run-0057-geometry_8d-seed-20005.json.gz`
- `DATA/raw/run-0058-fixed_graph_label_2d-seed-20005.json.gz`
- `DATA/raw/run-0059-fixed_graph_label_3d-seed-20005.json.gz`
- `DATA/raw/run-0060-fixed_graph_label_4d-seed-20005.json.gz`
- `DATA/raw/run-0061-fixed_graph_label_5d-seed-20005.json.gz`
- `DATA/raw/run-0062-fixed_graph_label_6d-seed-20005.json.gz`
- `DATA/raw/run-0063-fixed_graph_label_8d-seed-20005.json.gz`
- `DATA/raw/run-0064-random_graph-seed-20005.json.gz`
- `DATA/raw/run-0065-geometry_2d-seed-20006.json.gz`
- `DATA/raw/run-0066-geometry_3d-seed-20006.json.gz`
- `DATA/raw/run-0067-geometry_4d-seed-20006.json.gz`
- `DATA/raw/run-0068-geometry_5d-seed-20006.json.gz`
- `DATA/raw/run-0069-geometry_6d-seed-20006.json.gz`
- `DATA/raw/run-0070-geometry_8d-seed-20006.json.gz`
- `DATA/raw/run-0071-fixed_graph_label_2d-seed-20006.json.gz`
- `DATA/raw/run-0072-fixed_graph_label_3d-seed-20006.json.gz`
- `DATA/raw/run-0073-fixed_graph_label_4d-seed-20006.json.gz`
- `DATA/raw/run-0074-fixed_graph_label_5d-seed-20006.json.gz`
- `DATA/raw/run-0075-fixed_graph_label_6d-seed-20006.json.gz`
- `DATA/raw/run-0076-fixed_graph_label_8d-seed-20006.json.gz`
- `DATA/raw/run-0077-random_graph-seed-20006.json.gz`
- `DATA/raw/run-0078-geometry_2d-seed-20007.json.gz`
- `DATA/raw/run-0079-geometry_3d-seed-20007.json.gz`
- `DATA/raw/run-0080-geometry_4d-seed-20007.json.gz`
- `DATA/raw/run-0081-geometry_5d-seed-20007.json.gz`
- `DATA/raw/run-0082-geometry_6d-seed-20007.json.gz`
- `DATA/raw/run-0083-geometry_8d-seed-20007.json.gz`
- `DATA/raw/run-0084-fixed_graph_label_2d-seed-20007.json.gz`
- `DATA/raw/run-0085-fixed_graph_label_3d-seed-20007.json.gz`
- `DATA/raw/run-0086-fixed_graph_label_4d-seed-20007.json.gz`
- `DATA/raw/run-0087-fixed_graph_label_5d-seed-20007.json.gz`
- `DATA/raw/run-0088-fixed_graph_label_6d-seed-20007.json.gz`
- `DATA/raw/run-0089-fixed_graph_label_8d-seed-20007.json.gz`
- `DATA/raw/run-0090-random_graph-seed-20007.json.gz`
- `DATA/raw/run-0091-geometry_2d-seed-20008.json.gz`
- `DATA/raw/run-0092-geometry_3d-seed-20008.json.gz`
- `DATA/raw/run-0093-geometry_4d-seed-20008.json.gz`
- `DATA/raw/run-0094-geometry_5d-seed-20008.json.gz`
- `DATA/raw/run-0095-geometry_6d-seed-20008.json.gz`
- `DATA/raw/run-0096-geometry_8d-seed-20008.json.gz`
- `DATA/raw/run-0097-fixed_graph_label_2d-seed-20008.json.gz`
- `DATA/raw/run-0098-fixed_graph_label_3d-seed-20008.json.gz`
- `DATA/raw/run-0099-fixed_graph_label_4d-seed-20008.json.gz`
- `DATA/raw/run-0100-fixed_graph_label_5d-seed-20008.json.gz`
- `DATA/raw/run-0101-fixed_graph_label_6d-seed-20008.json.gz`
- `DATA/raw/run-0102-fixed_graph_label_8d-seed-20008.json.gz`
- `DATA/raw/run-0103-random_graph-seed-20008.json.gz`
- `DATA/raw/run-0104-geometry_2d-seed-20009.json.gz`
- `DATA/raw/run-0105-geometry_3d-seed-20009.json.gz`
- `DATA/raw/run-0106-geometry_4d-seed-20009.json.gz`
- `DATA/raw/run-0107-geometry_5d-seed-20009.json.gz`
- `DATA/raw/run-0108-geometry_6d-seed-20009.json.gz`
- `DATA/raw/run-0109-geometry_8d-seed-20009.json.gz`
- `DATA/raw/run-0110-fixed_graph_label_2d-seed-20009.json.gz`
- `DATA/raw/run-0111-fixed_graph_label_3d-seed-20009.json.gz`
- `DATA/raw/run-0112-fixed_graph_label_4d-seed-20009.json.gz`
- `DATA/raw/run-0113-fixed_graph_label_5d-seed-20009.json.gz`
- `DATA/raw/run-0114-fixed_graph_label_6d-seed-20009.json.gz`
- `DATA/raw/run-0115-fixed_graph_label_8d-seed-20009.json.gz`
- `DATA/raw/run-0116-random_graph-seed-20009.json.gz`
- `DATA/raw/run-0117-geometry_2d-seed-20010.json.gz`
- `DATA/raw/run-0118-geometry_3d-seed-20010.json.gz`
- `DATA/raw/run-0119-geometry_4d-seed-20010.json.gz`
- `DATA/raw/run-0120-geometry_5d-seed-20010.json.gz`
- `DATA/raw/run-0121-geometry_6d-seed-20010.json.gz`
- `DATA/raw/run-0122-geometry_8d-seed-20010.json.gz`
- `DATA/raw/run-0123-fixed_graph_label_2d-seed-20010.json.gz`
- `DATA/raw/run-0124-fixed_graph_label_3d-seed-20010.json.gz`
- `DATA/raw/run-0125-fixed_graph_label_4d-seed-20010.json.gz`
- `DATA/raw/run-0126-fixed_graph_label_5d-seed-20010.json.gz`
- `DATA/raw/run-0127-fixed_graph_label_6d-seed-20010.json.gz`
- `DATA/raw/run-0128-fixed_graph_label_8d-seed-20010.json.gz`
- `DATA/raw/run-0129-random_graph-seed-20010.json.gz`
- `DATA/runs_compact.json`
- `DATA/runs_index.json`
- `manifest.json`
- `report.md`
- `workflow.json`

## 10. Wissenschaftliche Grenze und Schlussfolgerung

Die technischen Laufdaten duerfen deskriptiv ausgewertet werden. Eine Hypothese gilt dadurch nicht automatisch als bestaetigt oder widerlegt. Kausale Aussagen sind nur fuer explizit kontrollierte Interventionen und nur innerhalb des simulierten Systems zulaessig; biologische Generalisierung erfordert zusaetzliche Evidenz. Die KI-Auswertung ist post-hoc und besitzt keine Evidenzfreigabe.

**Gesamtstatus:** technische Ausfuehrung `completed`, Tick-Vertrag `SATISFIED`, semantische Zuordnung `NOT_AUTOMATICALLY_CLASSIFIED`, wissenschaftliche Evidenz `false` bis zur menschlichen Review/Freigabe.
