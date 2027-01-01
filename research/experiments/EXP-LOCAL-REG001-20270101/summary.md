# EXP-LOCAL-REG001-20270101: Wissenschaftliche Zusammenfassung

Diese Zusammenfassung wird deterministisch aus Manifest, Workflow, DATA und — sofern vorhanden — dem AIRR aufgebaut. Zahlen und Formeln stammen aus den gespeicherten Laufdaten beziehungsweise dem deterministischen Statistics Engine; KI-Text bleibt davon getrennt.

## 1. Identifikation und Status

- Experimentstatus: `completed`
- Forschungsfrage: `RQ-REG-001`
- Hypothese: `H-REG-001-A`
- Protokoll: `regulation_telemetry_v1`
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
- Beobachtete Conditions: `chronic_pressure, nominal, telemetry_unknown`

`DIRECT_MATCH` bezeichnet einen gezielten RQ-spezifischen Lauf. `CONTAINS_MATCH` bedeutet, dass die passende Teilstudie innerhalb einer Gesamtsuite enthalten ist; nur diese Teilstudie ist primaer fuer die registrierte RQ auszuwerten. `MISMATCH` blockiert die Nutzung als Evidenz fuer die registrierte Forschungsfrage, auch wenn die technische Ausfuehrung fehlerfrei war.

## 3. Ausfuehrungsparameter

- Titel: regulation_telemetry_v1 — RQ-REG-001
- Bedingungen: registered_protocol_conditions
- Notizen: Technische Wiederholung von EXP-BATCH-20260914074039-10, Seeds 101–103, 1000 Ticks als historische Metadaten; nominal/chronic_pressure/telemetry_unknown.
- Konfiguration: `F:\MHRN\configs\learning_experiment.yaml`
- Config SHA-256: `6f6cd457caf6216c286fee47ef03b529a0b496ed2dd53ee96b85d3b51e7b3a1c`
- Git Commit: `b29020a7bbb47a0debb3812cd59c00a281464194`
- Git dirty: `True`
- Runtime: `0.011132599785923958` s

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
| chronic_pressure | 3 | 101,102,103 | — | — | — | — | — | — |
| nominal | 3 | 101,102,103 | — | — | — | — | — | — |
| telemetry_unknown | 3 | 101,102,103 | — | — | — | — | — | — |

**Wichtig:** `—` bedeutet in dieser Tabelle ausschließlich, dass die jeweilige SNN-Metrik für diese Bedingung nicht definiert oder nicht erhoben wird. Es bedeutet **nicht**, dass für die Bedingung keine DATA vorliegen. Protokollspezifische Messwerte werden direkt darunter ausgewiesen.

### 5.1 Protokollspezifische Metrikabdeckung

| Condition | zusätzliche numerische Mittelwerte |
| --- | --- |
| chronic_pressure | `functional_activation=0.666667`; `functional_safety=0`; `functional_uncertainty=0.428571`; `functional_valence=-1`; `regulatory_continuity_risk=1`; `regulatory_energy_reserve=0.333333`; `regulatory_resource_pressure=0.666667`; `regulatory_sensory_integrity=1`; `regulatory_thermal_margin=0.333333` |
| nominal | `functional_activation=0`; `functional_safety=1`; `functional_uncertainty=0.428571`; `functional_valence=1`; `regulatory_continuity_risk=0`; `regulatory_energy_reserve=1`; `regulatory_resource_pressure=0`; `regulatory_sensory_integrity=1`; `regulatory_thermal_margin=1` |
| telemetry_unknown | `functional_uncertainty=0.964286`; `regulatory_sensory_integrity=0.25` |

## 6. Einzelne Läufe

| Seed | Condition | Ticks | Spikes | Syn. events | Aktivierte Neuronen | Recurrent events | Depth | Runtime error |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 101 | nominal | — | — | — | — | — | — | — |
| 101 | chronic_pressure | — | — | — | — | — | — | — |
| 101 | telemetry_unknown | — | — | — | — | — | — | — |
| 102 | nominal | — | — | — | — | — | — | — |
| 102 | chronic_pressure | — | — | — | — | — | — | — |
| 102 | telemetry_unknown | — | — | — | — | — | — | — |
| 103 | nominal | — | — | — | — | — | — | — |
| 103 | chronic_pressure | — | — | — | — | — | — | — |
| 103 | telemetry_unknown | — | — | — | — | — | — | — |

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
- `DATA/raw/run-0000-nominal-seed-101.json.gz`
- `DATA/raw/run-0001-chronic_pressure-seed-101.json.gz`
- `DATA/raw/run-0002-telemetry_unknown-seed-101.json.gz`
- `DATA/raw/run-0003-nominal-seed-102.json.gz`
- `DATA/raw/run-0004-chronic_pressure-seed-102.json.gz`
- `DATA/raw/run-0005-telemetry_unknown-seed-102.json.gz`
- `DATA/raw/run-0006-nominal-seed-103.json.gz`
- `DATA/raw/run-0007-chronic_pressure-seed-103.json.gz`
- `DATA/raw/run-0008-telemetry_unknown-seed-103.json.gz`
- `DATA/runs_compact.json`
- `DATA/runs_index.json`
- `manifest.json`
- `report.md`
- `workflow.json`

## 10. Wissenschaftliche Grenze und Schlussfolgerung

Die technischen Laufdaten duerfen deskriptiv ausgewertet werden. Eine Hypothese gilt dadurch nicht automatisch als bestaetigt oder widerlegt. Kausale Aussagen sind nur fuer explizit kontrollierte Interventionen und nur innerhalb des simulierten Systems zulaessig; biologische Generalisierung erfordert zusaetzliche Evidenz. Die KI-Auswertung ist post-hoc und besitzt keine Evidenzfreigabe.

**Gesamtstatus:** technische Ausfuehrung `completed`, Tick-Vertrag `NOT_APPLICABLE`, semantische Zuordnung `NOT_AUTOMATICALLY_CLASSIFIED`, wissenschaftliche Evidenz `false` bis zur menschlichen Review/Freigabe.
