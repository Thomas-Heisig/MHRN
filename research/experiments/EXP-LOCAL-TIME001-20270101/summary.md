# EXP-LOCAL-TIME001-20270101: Wissenschaftliche Zusammenfassung

Diese Zusammenfassung wird deterministisch aus Manifest, Workflow, DATA und — sofern vorhanden — dem AIRR aufgebaut. Zahlen und Formeln stammen aus den gespeicherten Laufdaten beziehungsweise dem deterministischen Statistics Engine; KI-Text bleibt davon getrennt.

## 1. Identifikation und Status

- Experimentstatus: `completed`
- Forschungsfrage: `RQ-TIME-001`
- Hypothese: `H-TIME-001-A`
- Protokoll: `learning_timescale_registered_v1`
- Durchlaeufe: `12`
- Seeds: `[101, 102, 103]`
- Angeforderte Ticks: `100000`
- Tickgebundene SNN-Läufe (PING/TEMP/5D): `nicht direkt messbar .. nicht direkt messbar` ausgeführte Ticks
- Tick-Vertrag: `NOT_APPLICABLE`
- TIME-Ladder: Der angeforderte Endpunkt wird je Seed separat validiert; Zwischenstufen duerfen kleiner sein.
- Trial-/Regulationsprotokolle: Interne Versuchszyklen sind nicht mit `ticks_executed` gleichzusetzen und werden nicht in die SNN-Tickspanne eingerechnet.
- Laufmodus: `EXPLORATORY`
- Netzwerkmodus: `OFFLINE`

## 2. Semantische Konsistenz

- RQ/Condition-Pruefung: `DIRECT_MATCH`
- Evidence Readiness: `BLOCKED_DIRTY_SOURCE_TREE`
- Begründung: TIME erwartet numerische Tick-Leiter-Bedingungen.
- Beobachtete Conditions: `100, 1000, 10000, 100000`

`DIRECT_MATCH` bezeichnet einen gezielten RQ-spezifischen Lauf. `CONTAINS_MATCH` bedeutet, dass die passende Teilstudie innerhalb einer Gesamtsuite enthalten ist; nur diese Teilstudie ist primaer fuer die registrierte RQ auszuwerten. `MISMATCH` blockiert die Nutzung als Evidenz fuer die registrierte Forschungsfrage, auch wenn die technische Ausfuehrung fehlerfrei war.

## 3. Ausfuehrungsparameter

- Titel: learning_timescale_registered_v1 — RQ-TIME-001
- Bedingungen: registered_protocol_conditions
- Notizen: Technische Wiederholung von EXP-BATCH-20260914074039-09, Seeds 101–103, Tick-Leiter 100/1000/10000/100000, vollständige Bedingungen; keine neue formale Evidenz.
- Konfiguration: `F:\MHRN\configs\learning_experiment.yaml`
- Config SHA-256: `6f6cd457caf6216c286fee47ef03b529a0b496ed2dd53ee96b85d3b51e7b3a1c`
- Git Commit: `b29020a7bbb47a0debb3812cd59c00a281464194`
- Git dirty: `True`
- Runtime: `2.4253410999663174` s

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
| 100 | 3 | 101,102,103 | — | — | — | — | — | — |
| 1000 | 3 | 101,102,103 | — | — | — | — | — | — |
| 10000 | 3 | 101,102,103 | — | — | — | — | — | — |
| 100000 | 3 | 101,102,103 | — | — | — | — | — | — |

**Wichtig:** `—` bedeutet in dieser Tabelle ausschließlich, dass die jeweilige SNN-Metrik für diese Bedingung nicht definiert oder nicht erhoben wird. Es bedeutet **nicht**, dass für die Bedingung keine DATA vorliegen. Protokollspezifische Messwerte werden direkt darunter ausgewiesen.

### 5.1 Protokollspezifische Metrikabdeckung

| Condition | zusätzliche numerische Mittelwerte |
| --- | --- |
| 100 | `duration_seconds=0.0007532`; `ticks=100`; `ticks_per_second=133991`; `ticks_requested=100000` |
| 1000 | `duration_seconds=0.0067496`; `ticks=1000`; `ticks_per_second=148220`; `ticks_requested=100000` |
| 10000 | `duration_seconds=0.0733174`; `ticks=10000`; `ticks_per_second=136601`; `ticks_requested=100000` |
| 100000 | `duration_seconds=0.71583`; `ticks=100000`; `ticks_per_second=139722`; `ticks_requested=100000` |

## 6. Einzelne Läufe

| Seed | Condition | Ticks | Spikes | Syn. events | Aktivierte Neuronen | Recurrent events | Depth | Runtime error |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 101 | 100 | 100 | — | — | — | — | — | — |
| 101 | 1000 | 1000 | — | — | — | — | — | — |
| 101 | 10000 | 10000 | — | — | — | — | — | — |
| 101 | 100000 | 100000 | — | — | — | — | — | — |
| 102 | 100 | 100 | — | — | — | — | — | — |
| 102 | 1000 | 1000 | — | — | — | — | — | — |
| 102 | 10000 | 10000 | — | — | — | — | — | — |
| 102 | 100000 | 100000 | — | — | — | — | — | — |
| 103 | 100 | 100 | — | — | — | — | — | — |
| 103 | 1000 | 1000 | — | — | — | — | — | — |
| 103 | 10000 | 10000 | — | — | — | — | — | — |
| 103 | 100000 | 100000 | — | — | — | — | — | — |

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
- `DATA/raw/run-0000-100-seed-101.json.gz`
- `DATA/raw/run-0001-1000-seed-101.json.gz`
- `DATA/raw/run-0002-10000-seed-101.json.gz`
- `DATA/raw/run-0003-100000-seed-101.json.gz`
- `DATA/raw/run-0004-100-seed-102.json.gz`
- `DATA/raw/run-0005-1000-seed-102.json.gz`
- `DATA/raw/run-0006-10000-seed-102.json.gz`
- `DATA/raw/run-0007-100000-seed-102.json.gz`
- `DATA/raw/run-0008-100-seed-103.json.gz`
- `DATA/raw/run-0009-1000-seed-103.json.gz`
- `DATA/raw/run-0010-10000-seed-103.json.gz`
- `DATA/raw/run-0011-100000-seed-103.json.gz`
- `DATA/runs_compact.json`
- `DATA/runs_index.json`
- `manifest.json`
- `report.md`
- `workflow.json`

## 10. Wissenschaftliche Grenze und Schlussfolgerung

Die technischen Laufdaten duerfen deskriptiv ausgewertet werden. Eine Hypothese gilt dadurch nicht automatisch als bestaetigt oder widerlegt. Kausale Aussagen sind nur fuer explizit kontrollierte Interventionen und nur innerhalb des simulierten Systems zulaessig; biologische Generalisierung erfordert zusaetzliche Evidenz. Die KI-Auswertung ist post-hoc und besitzt keine Evidenzfreigabe.

**Gesamtstatus:** technische Ausfuehrung `completed`, Tick-Vertrag `NOT_APPLICABLE`, semantische Zuordnung `DIRECT_MATCH`, wissenschaftliche Evidenz `false` bis zur menschlichen Review/Freigabe.
