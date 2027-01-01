# EXP-LOCAL-MSBAE04-20270101: Wissenschaftliche Zusammenfassung

Diese Zusammenfassung wird deterministisch aus Manifest, Workflow, DATA und — sofern vorhanden — dem AIRR aufgebaut. Zahlen und Formeln stammen aus den gespeicherten Laufdaten beziehungsweise dem deterministischen Statistics Engine; KI-Text bleibt davon getrennt.

## 1. Identifikation und Status

- Experimentstatus: `completed`
- Forschungsfrage: `RQ-MSBA-E04`
- Hypothese: `H-MSBA-E04-A`
- Protokoll: `msba_digital_integrity_v1`
- Durchlaeufe: `9`
- Seeds: `[101, 102, 103]`
- Angeforderte Ticks: `64`
- Tickgebundene SNN-Läufe (PING/TEMP/5D): `nicht direkt messbar .. nicht direkt messbar` ausgeführte Ticks
- Tick-Vertrag: `NOT_APPLICABLE`
- TIME-Ladder: Der angeforderte Endpunkt wird je Seed separat validiert; Zwischenstufen duerfen kleiner sein.
- Trial-/Regulationsprotokolle: Interne Versuchszyklen sind nicht mit `ticks_executed` gleichzusetzen und werden nicht in die SNN-Tickspanne eingerechnet.
- Laufmodus: `CONFIRMATORY`
- Netzwerkmodus: `OFFLINE`

## 2. Semantische Konsistenz

- RQ/Condition-Pruefung: `NOT_AUTOMATICALLY_CLASSIFIED`
- Evidence Readiness: `BLOCKED_UNCLASSIFIED_SEMANTICS`
- Begründung: Keine automatische semantische Regel fuer diese RQ-Familie registriert.
- Beobachtete Conditions: `deterministic_replay, no_throttling, throttled`

`DIRECT_MATCH` bezeichnet einen gezielten RQ-spezifischen Lauf. `CONTAINS_MATCH` bedeutet, dass die passende Teilstudie innerhalb einer Gesamtsuite enthalten ist; nur diese Teilstudie ist primaer fuer die registrierte RQ auszuwerten. `MISMATCH` blockiert die Nutzung als Evidenz fuer die registrierte Forschungsfrage, auch wenn die technische Ausfuehrung fehlerfrei war.

## 3. Ausfuehrungsparameter

- Titel: msba_digital_integrity_v1 — RQ-MSBA-E04
- Bedingungen: throttled; no_throttling; deterministic_replay
- Notizen: Technische Wiederholung von EXP-BATCH-20260914074039-93, Seeds 101–103, 64 Ticks, throttled/no_throttling/deterministic_replay; keine neue formale Evidenz.
- Konfiguration: `F:\MHRN\configs\learning_experiment.yaml`
- Config SHA-256: `6f6cd457caf6216c286fee47ef03b529a0b496ed2dd53ee96b85d3b51e7b3a1c`
- Git Commit: `b29020a7bbb47a0debb3812cd59c00a281464194`
- Git dirty: `True`
- Runtime: `0.022747499868273735` s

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
| deterministic_replay | 3 | 101,102,103 | — | — | — | — | — | — |
| no_throttling | 3 | 101,102,103 | — | — | — | — | — | — |
| throttled | 3 | 101,102,103 | — | — | — | — | — | — |

**Wichtig:** `—` bedeutet in dieser Tabelle ausschließlich, dass die jeweilige SNN-Metrik für diese Bedingung nicht definiert oder nicht erhoben wird. Es bedeutet **nicht**, dass für die Bedingung keine DATA vorliegen. Protokollspezifische Messwerte werden direkt darunter ausgewiesen.

### 5.1 Protokollspezifische Metrikabdeckung

| Condition | zusätzliche numerische Mittelwerte |
| --- | --- |
| deterministic_replay | `admitted_symbol_count=43`; `admitted_symbol_rate=0.671875`; `checksum_mismatches=0`; `exact_payload_mismatches=0`; `input_count=64` |
| no_throttling | `admitted_symbol_count=64`; `admitted_symbol_rate=1`; `checksum_mismatches=0`; `exact_payload_mismatches=0`; `input_count=64` |
| throttled | `admitted_symbol_count=43`; `admitted_symbol_rate=0.671875`; `checksum_mismatches=0`; `exact_payload_mismatches=0`; `input_count=64` |

#### Primäre und weitere boolesche Endpunkte

| Condition | Outcome | n | true | false | all_true |
| --- | --- | ---: | ---: | ---: | --- |
| deterministic_replay | `exact_integrity_pass` | 3 | 3 | 0 | True |
| deterministic_replay | `gateway_state_separate_persistence_required` | 3 | 3 | 0 | True |
| deterministic_replay | `production_peripheral_activation_enabled` | 3 | 0 | 3 | False |
| no_throttling | `exact_integrity_pass` | 3 | 3 | 0 | True |
| no_throttling | `gateway_state_separate_persistence_required` | 3 | 3 | 0 | True |
| no_throttling | `production_peripheral_activation_enabled` | 3 | 0 | 3 | False |
| throttled | `exact_integrity_pass` | 3 | 3 | 0 | True |
| throttled | `gateway_state_separate_persistence_required` | 3 | 3 | 0 | True |
| throttled | `production_peripheral_activation_enabled` | 3 | 0 | 3 | False |

## 6. Einzelne Läufe

| Seed | Condition | Ticks | Spikes | Syn. events | Aktivierte Neuronen | Recurrent events | Depth | Runtime error |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 101 | throttled | — | — | — | — | — | — | — |
| 101 | deterministic_replay | — | — | — | — | — | — | — |
| 101 | no_throttling | — | — | — | — | — | — | — |
| 102 | throttled | — | — | — | — | — | — | — |
| 102 | deterministic_replay | — | — | — | — | — | — | — |
| 102 | no_throttling | — | — | — | — | — | — | — |
| 103 | throttled | — | — | — | — | — | — | — |
| 103 | deterministic_replay | — | — | — | — | — | — | — |
| 103 | no_throttling | — | — | — | — | — | — | — |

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
- `DATA/raw/run-0000-throttled-seed-101.json.gz`
- `DATA/raw/run-0001-deterministic_replay-seed-101.json.gz`
- `DATA/raw/run-0002-no_throttling-seed-101.json.gz`
- `DATA/raw/run-0003-throttled-seed-102.json.gz`
- `DATA/raw/run-0004-deterministic_replay-seed-102.json.gz`
- `DATA/raw/run-0005-no_throttling-seed-102.json.gz`
- `DATA/raw/run-0006-throttled-seed-103.json.gz`
- `DATA/raw/run-0007-deterministic_replay-seed-103.json.gz`
- `DATA/raw/run-0008-no_throttling-seed-103.json.gz`
- `DATA/runs_compact.json`
- `DATA/runs_index.json`
- `manifest.json`
- `report.md`
- `workflow.json`

## 10. Wissenschaftliche Grenze und Schlussfolgerung

Die technischen Laufdaten duerfen deskriptiv ausgewertet werden. Eine Hypothese gilt dadurch nicht automatisch als bestaetigt oder widerlegt. Kausale Aussagen sind nur fuer explizit kontrollierte Interventionen und nur innerhalb des simulierten Systems zulaessig; biologische Generalisierung erfordert zusaetzliche Evidenz. Die KI-Auswertung ist post-hoc und besitzt keine Evidenzfreigabe.

**Gesamtstatus:** technische Ausfuehrung `completed`, Tick-Vertrag `NOT_APPLICABLE`, semantische Zuordnung `NOT_AUTOMATICALLY_CLASSIFIED`, wissenschaftliche Evidenz `false` bis zur menschlichen Review/Freigabe.
