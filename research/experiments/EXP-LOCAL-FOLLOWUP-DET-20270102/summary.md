# EXP-LOCAL-FOLLOWUP-DET-20270102: Wissenschaftliche Zusammenfassung

Diese Zusammenfassung wird deterministisch aus Manifest, Workflow, DATA und — sofern vorhanden — dem AIRR aufgebaut. Zahlen und Formeln stammen aus den gespeicherten Laufdaten beziehungsweise dem deterministischen Statistics Engine; KI-Text bleibt davon getrennt.

## 1. Identifikation und Status

- Experimentstatus: `completed`
- Forschungsfrage: `RQ-DET-001`
- Hypothese: `H-SNN-003-A`
- Protokoll: `deterministic_replica_v1`
- Durchlaeufe: `12`
- Seeds: `[101, 102, 103]`
- Angeforderte Ticks: `256`
- Tickgebundene SNN-Läufe (PING/TEMP/5D): `256 .. 256` ausgeführte Ticks
- Tick-Vertrag: `SATISFIED`
- TIME-Ladder: Der angeforderte Endpunkt wird je Seed separat validiert; Zwischenstufen duerfen kleiner sein.
- Trial-/Regulationsprotokolle: Interne Versuchszyklen sind nicht mit `ticks_executed` gleichzusetzen und werden nicht in die SNN-Tickspanne eingerechnet.
- Laufmodus: `EXPLORATORY`
- Netzwerkmodus: `OFFLINE`

## 2. Semantische Konsistenz

- RQ/Condition-Pruefung: `DIRECT_MATCH`
- Evidence Readiness: `HUMAN_REVIEW_REQUIRED`
- Begründung: RQ-DET-001 erwartet gepaarte Replikate mit identischem Seed, Input und Ausgangszustand. Zulässig sind die isolierte Tonic-Replikapaar-Bedingung oder explizite A/B-Replikate beider Rekurrenzarme.
- Beobachtete Conditions: `recurrence_off_replica_a, recurrence_off_replica_b, recurrence_on_replica_a, recurrence_on_replica_b`

`DIRECT_MATCH` bezeichnet einen gezielten RQ-spezifischen Lauf. `CONTAINS_MATCH` bedeutet, dass die passende Teilstudie innerhalb einer Gesamtsuite enthalten ist; nur diese Teilstudie ist primaer fuer die registrierte RQ auszuwerten. `MISMATCH` blockiert die Nutzung als Evidenz fuer die registrierte Forschungsfrage, auch wenn die technische Ausfuehrung fehlerfrei war.

## 3. Ausfuehrungsparameter

- Titel: deterministic_replica_v1 — RQ-DET-001
- Bedingungen: registered_protocol_conditions
- Notizen: Registered exploratory repetition only; source 461a8abc14f4e9c80d9e104cec7c1470b5bb667b; frozen catalog_completion_v1; seeds 101–103, default 256 ticks. No automatic EVID promotion.
- Konfiguration: `F:\MHRN\configs\learning_experiment.yaml`
- Config SHA-256: `6f6cd457caf6216c286fee47ef03b529a0b496ed2dd53ee96b85d3b51e7b3a1c`
- Git Commit: `461a8abc14f4e9c80d9e104cec7c1470b5bb667b`
- Git dirty: `False`
- Runtime: `0.054240700002992526` s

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
| recurrence_off_replica_a | 3 | 101,102,103 | 256 | 3 | 2 | 3 | 0 | 1 |
| recurrence_off_replica_b | 3 | 101,102,103 | 256 | 3 | 2 | 3 | 0 | 1 |
| recurrence_on_replica_a | 3 | 101,102,103 | 256 | 33 | 33 | 3 | 10 | 61 |
| recurrence_on_replica_b | 3 | 101,102,103 | 256 | 33 | 33 | 3 | 10 | 61 |

**Wichtig:** `—` bedeutet in dieser Tabelle ausschließlich, dass die jeweilige SNN-Metrik für diese Bedingung nicht definiert oder nicht erhoben wird. Es bedeutet **nicht**, dass für die Bedingung keine DATA vorliegen. Protokollspezifische Messwerte werden direkt darunter ausgewiesen.

### 5.1 Protokollspezifische Metrikabdeckung

| Condition | zusätzliche numerische Mittelwerte |
| --- | --- |
| recurrence_off_replica_a | `first_response_latency=2`; `last_response_latency=2`; `max_synaptic_current_targets=1`; `peak_spike_rate=1`; `synaptic_activity_ticks=2`; `ticks_requested=256`; `total_synapses=2` |
| recurrence_off_replica_b | `first_response_latency=2`; `last_response_latency=2`; `max_synaptic_current_targets=1`; `peak_spike_rate=1`; `synaptic_activity_ticks=2`; `ticks_requested=256`; `total_synapses=2` |
| recurrence_on_replica_a | `first_response_latency=2`; `last_response_latency=62`; `max_synaptic_current_targets=1`; `peak_spike_rate=1`; `return_latency=3`; `synaptic_activity_ticks=33`; `ticks_requested=256`; `total_synapses=3` |
| recurrence_on_replica_b | `first_response_latency=2`; `last_response_latency=62`; `max_synaptic_current_targets=1`; `peak_spike_rate=1`; `return_latency=3`; `synaptic_activity_ticks=33`; `ticks_requested=256`; `total_synapses=3` |

#### Primäre und weitere boolesche Endpunkte

| Condition | Outcome | n | true | false | all_true |
| --- | --- | ---: | ---: | ---: | --- |
| recurrence_off_replica_a | `stopped_on_quiescence` | 3 | 0 | 3 | False |
| recurrence_off_replica_b | `stopped_on_quiescence` | 3 | 0 | 3 | False |
| recurrence_on_replica_a | `stopped_on_quiescence` | 3 | 0 | 3 | False |
| recurrence_on_replica_b | `stopped_on_quiescence` | 3 | 0 | 3 | False |

### 5.3 Inter-Spike-Intervalle

- `recurrence_off_replica_a`: n=6, mean=1, median=1, min=1, max=1 Ticks.
- `recurrence_off_replica_b`: n=6, mean=1, median=1, min=1, max=1 Ticks.
- `recurrence_on_replica_a`: n=96, mean=1.9375, median=2, min=1, max=4 Ticks.
- `recurrence_on_replica_b`: n=96, mean=1.9375, median=2, min=1, max=4 Ticks.

## 6. Einzelne Läufe

| Seed | Condition | Ticks | Spikes | Syn. events | Aktivierte Neuronen | Recurrent events | Depth | Runtime error |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 101 | recurrence_off_replica_a | 256 | 3 | 2 | 3 | 0 | 1 | — |
| 101 | recurrence_off_replica_b | 256 | 3 | 2 | 3 | 0 | 1 | — |
| 101 | recurrence_on_replica_a | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 101 | recurrence_on_replica_b | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 102 | recurrence_off_replica_a | 256 | 3 | 2 | 3 | 0 | 1 | — |
| 102 | recurrence_off_replica_b | 256 | 3 | 2 | 3 | 0 | 1 | — |
| 102 | recurrence_on_replica_a | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 102 | recurrence_on_replica_b | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 103 | recurrence_off_replica_a | 256 | 3 | 2 | 3 | 0 | 1 | — |
| 103 | recurrence_off_replica_b | 256 | 3 | 2 | 3 | 0 | 1 | — |
| 103 | recurrence_on_replica_a | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 103 | recurrence_on_replica_b | 256 | 33 | 33 | 3 | 10 | 61 | — |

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
- `DATA/raw/run-0000-recurrence_off_replica_a-seed-101.json.gz`
- `DATA/raw/run-0001-recurrence_off_replica_b-seed-101.json.gz`
- `DATA/raw/run-0002-recurrence_on_replica_a-seed-101.json.gz`
- `DATA/raw/run-0003-recurrence_on_replica_b-seed-101.json.gz`
- `DATA/raw/run-0004-recurrence_off_replica_a-seed-102.json.gz`
- `DATA/raw/run-0005-recurrence_off_replica_b-seed-102.json.gz`
- `DATA/raw/run-0006-recurrence_on_replica_a-seed-102.json.gz`
- `DATA/raw/run-0007-recurrence_on_replica_b-seed-102.json.gz`
- `DATA/raw/run-0008-recurrence_off_replica_a-seed-103.json.gz`
- `DATA/raw/run-0009-recurrence_off_replica_b-seed-103.json.gz`
- `DATA/raw/run-0010-recurrence_on_replica_a-seed-103.json.gz`
- `DATA/raw/run-0011-recurrence_on_replica_b-seed-103.json.gz`
- `DATA/runs_compact.json`
- `DATA/runs_index.json`
- `manifest.json`
- `report.md`
- `workflow.json`

## 10. Wissenschaftliche Grenze und Schlussfolgerung

Die technischen Laufdaten duerfen deskriptiv ausgewertet werden. Eine Hypothese gilt dadurch nicht automatisch als bestaetigt oder widerlegt. Kausale Aussagen sind nur fuer explizit kontrollierte Interventionen und nur innerhalb des simulierten Systems zulaessig; biologische Generalisierung erfordert zusaetzliche Evidenz. Die KI-Auswertung ist post-hoc und besitzt keine Evidenzfreigabe.

**Gesamtstatus:** technische Ausfuehrung `completed`, Tick-Vertrag `SATISFIED`, semantische Zuordnung `DIRECT_MATCH`, wissenschaftliche Evidenz `false` bis zur menschlichen Review/Freigabe.
