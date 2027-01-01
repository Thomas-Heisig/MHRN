# EXP-LOCAL-REC002-20270101: Wissenschaftliche Zusammenfassung

Diese Zusammenfassung wird deterministisch aus Manifest, Workflow, DATA und — sofern vorhanden — dem AIRR aufgebaut. Zahlen und Formeln stammen aus den gespeicherten Laufdaten beziehungsweise dem deterministischen Statistics Engine; KI-Text bleibt davon getrennt.

## 1. Identifikation und Status

- Experimentstatus: `completed`
- Forschungsfrage: `RQ-REC-002`
- Hypothese: `H-REC-002-A`
- Protokoll: `recurrence_scale_v1`
- Durchlaeufe: `80`
- Seeds: `[101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120]`
- Angeforderte Ticks: `256`
- Tickgebundene SNN-Läufe (PING/TEMP/5D): `256 .. 256` ausgeführte Ticks
- Tick-Vertrag: `SATISFIED`
- TIME-Ladder: Der angeforderte Endpunkt wird je Seed separat validiert; Zwischenstufen duerfen kleiner sein.
- Trial-/Regulationsprotokolle: Interne Versuchszyklen sind nicht mit `ticks_executed` gleichzusetzen und werden nicht in die SNN-Tickspanne eingerechnet.
- Laufmodus: `CONFIRMATORY`
- Netzwerkmodus: `OFFLINE`

## 2. Semantische Konsistenz

- RQ/Condition-Pruefung: `DIRECT_MATCH`
- Evidence Readiness: `BLOCKED_DIRTY_SOURCE_TREE`
- Begründung: REC-002 erwartet die registrierte Loop-Delay-Leiter.
- Beobachtete Conditions: `loop_delay_1, loop_delay_2, loop_delay_4, loop_delay_8`

`DIRECT_MATCH` bezeichnet einen gezielten RQ-spezifischen Lauf. `CONTAINS_MATCH` bedeutet, dass die passende Teilstudie innerhalb einer Gesamtsuite enthalten ist; nur diese Teilstudie ist primaer fuer die registrierte RQ auszuwerten. `MISMATCH` blockiert die Nutzung als Evidenz fuer die registrierte Forschungsfrage, auch wenn die technische Ausfuehrung fehlerfrei war.

## 3. Ausfuehrungsparameter

- Titel: recurrence_scale_v1 — RQ-REC-002
- Bedingungen: loop_delay_1 (control); loop_delay_2_4_8 (treatment)
- Notizen: Technische Wiederholung von EXP-BATCH-20260914074039-42, Seeds 101–120, 256 Ticks, Loop-Verzögerungen 1/2/4/8; keine neue formale Evidenz.
- Konfiguration: `F:\MHRN\configs\learning_experiment.yaml`
- Config SHA-256: `6f6cd457caf6216c286fee47ef03b529a0b496ed2dd53ee96b85d3b51e7b3a1c`
- Git Commit: `b29020a7bbb47a0debb3812cd59c00a281464194`
- Git dirty: `True`
- Runtime: `0.27547469991259277` s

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
| loop_delay_1 | 20 | 101,102,103,104,105,106,107,108,109,110,111,112,113,114,115,116,117,118,119,120 | 256 | 33 | 33 | 3 | 10 | 61 |
| loop_delay_2 | 20 | 101,102,103,104,105,106,107,108,109,110,111,112,113,114,115,116,117,118,119,120 | 256 | 102 | 102 | 3 | 33 | 251 |
| loop_delay_4 | 20 | 101,102,103,104,105,106,107,108,109,110,111,112,113,114,115,116,117,118,119,120 | 256 | 87 | 87 | 3 | 28 | 250 |
| loop_delay_8 | 20 | 101,102,103,104,105,106,107,108,109,110,111,112,113,114,115,116,117,118,119,120 | 256 | 61 | 61 | 3 | 20 | 244 |

**Wichtig:** `—` bedeutet in dieser Tabelle ausschließlich, dass die jeweilige SNN-Metrik für diese Bedingung nicht definiert oder nicht erhoben wird. Es bedeutet **nicht**, dass für die Bedingung keine DATA vorliegen. Protokollspezifische Messwerte werden direkt darunter ausgewiesen.

### 5.1 Protokollspezifische Metrikabdeckung

| Condition | zusätzliche numerische Mittelwerte |
| --- | --- |
| loop_delay_1 | `first_response_latency=2`; `last_response_latency=62`; `loop_delay_ticks=1`; `max_synaptic_current_targets=1`; `peak_spike_rate=1`; `return_latency=3`; `synaptic_activity_ticks=33`; `ticks_requested=256`; `total_synapses=3` |
| loop_delay_2 | `first_response_latency=2`; `last_response_latency=252`; `loop_delay_ticks=2`; `max_synaptic_current_targets=1`; `peak_spike_rate=1`; `return_latency=4`; `synaptic_activity_ticks=102`; `ticks_requested=256`; `total_synapses=3` |
| loop_delay_4 | `first_response_latency=2`; `last_response_latency=251`; `loop_delay_ticks=4`; `max_synaptic_current_targets=1`; `peak_spike_rate=1`; `return_latency=6`; `synaptic_activity_ticks=87`; `ticks_requested=256`; `total_synapses=3` |
| loop_delay_8 | `first_response_latency=2`; `last_response_latency=245`; `loop_delay_ticks=8`; `max_synaptic_current_targets=1`; `peak_spike_rate=1`; `return_latency=10`; `synaptic_activity_ticks=61`; `ticks_requested=256`; `total_synapses=3` |

#### Primäre und weitere boolesche Endpunkte

| Condition | Outcome | n | true | false | all_true |
| --- | --- | ---: | ---: | ---: | --- |
| loop_delay_1 | `stopped_on_quiescence` | 20 | 0 | 20 | False |
| loop_delay_2 | `stopped_on_quiescence` | 20 | 0 | 20 | False |
| loop_delay_4 | `stopped_on_quiescence` | 20 | 0 | 20 | False |
| loop_delay_8 | `stopped_on_quiescence` | 20 | 0 | 20 | False |

### 5.3 Inter-Spike-Intervalle

- `loop_delay_1`: n=640, mean=1.9375, median=2, min=1, max=4 Ticks.
- `loop_delay_2`: n=2020, mean=2.49505, median=2, min=1, max=4 Ticks.
- `loop_delay_4`: n=1720, mean=2.9186, median=2, min=1, max=5 Ticks.
- `loop_delay_8`: n=1200, mean=4.23333, median=2, min=1, max=9 Ticks.

## 6. Einzelne Läufe

| Seed | Condition | Ticks | Spikes | Syn. events | Aktivierte Neuronen | Recurrent events | Depth | Runtime error |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 101 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 101 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 101 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 101 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |
| 102 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 102 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 102 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 102 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |
| 103 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 103 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 103 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 103 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |
| 104 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 104 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 104 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 104 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |
| 105 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 105 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 105 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 105 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |
| 106 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 106 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 106 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 106 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |
| 107 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 107 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 107 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 107 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |
| 108 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 108 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 108 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 108 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |
| 109 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 109 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 109 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 109 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |
| 110 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 110 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 110 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 110 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |
| 111 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 111 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 111 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 111 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |
| 112 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 112 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 112 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 112 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |
| 113 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 113 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 113 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 113 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |
| 114 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 114 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 114 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 114 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |
| 115 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 115 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 115 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 115 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |
| 116 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 116 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 116 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 116 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |
| 117 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 117 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 117 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 117 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |
| 118 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 118 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 118 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 118 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |
| 119 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 119 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 119 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 119 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |
| 120 | loop_delay_1 | 256 | 33 | 33 | 3 | 10 | 61 | — |
| 120 | loop_delay_2 | 256 | 102 | 102 | 3 | 33 | 251 | — |
| 120 | loop_delay_4 | 256 | 87 | 87 | 3 | 28 | 250 | — |
| 120 | loop_delay_8 | 256 | 61 | 61 | 3 | 20 | 244 | — |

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
- `DATA/raw/run-0000-loop_delay_1-seed-101.json.gz`
- `DATA/raw/run-0001-loop_delay_2-seed-101.json.gz`
- `DATA/raw/run-0002-loop_delay_4-seed-101.json.gz`
- `DATA/raw/run-0003-loop_delay_8-seed-101.json.gz`
- `DATA/raw/run-0004-loop_delay_1-seed-102.json.gz`
- `DATA/raw/run-0005-loop_delay_2-seed-102.json.gz`
- `DATA/raw/run-0006-loop_delay_4-seed-102.json.gz`
- `DATA/raw/run-0007-loop_delay_8-seed-102.json.gz`
- `DATA/raw/run-0008-loop_delay_1-seed-103.json.gz`
- `DATA/raw/run-0009-loop_delay_2-seed-103.json.gz`
- `DATA/raw/run-0010-loop_delay_4-seed-103.json.gz`
- `DATA/raw/run-0011-loop_delay_8-seed-103.json.gz`
- `DATA/raw/run-0012-loop_delay_1-seed-104.json.gz`
- `DATA/raw/run-0013-loop_delay_2-seed-104.json.gz`
- `DATA/raw/run-0014-loop_delay_4-seed-104.json.gz`
- `DATA/raw/run-0015-loop_delay_8-seed-104.json.gz`
- `DATA/raw/run-0016-loop_delay_1-seed-105.json.gz`
- `DATA/raw/run-0017-loop_delay_2-seed-105.json.gz`
- `DATA/raw/run-0018-loop_delay_4-seed-105.json.gz`
- `DATA/raw/run-0019-loop_delay_8-seed-105.json.gz`
- `DATA/raw/run-0020-loop_delay_1-seed-106.json.gz`
- `DATA/raw/run-0021-loop_delay_2-seed-106.json.gz`
- `DATA/raw/run-0022-loop_delay_4-seed-106.json.gz`
- `DATA/raw/run-0023-loop_delay_8-seed-106.json.gz`
- `DATA/raw/run-0024-loop_delay_1-seed-107.json.gz`
- `DATA/raw/run-0025-loop_delay_2-seed-107.json.gz`
- `DATA/raw/run-0026-loop_delay_4-seed-107.json.gz`
- `DATA/raw/run-0027-loop_delay_8-seed-107.json.gz`
- `DATA/raw/run-0028-loop_delay_1-seed-108.json.gz`
- `DATA/raw/run-0029-loop_delay_2-seed-108.json.gz`
- `DATA/raw/run-0030-loop_delay_4-seed-108.json.gz`
- `DATA/raw/run-0031-loop_delay_8-seed-108.json.gz`
- `DATA/raw/run-0032-loop_delay_1-seed-109.json.gz`
- `DATA/raw/run-0033-loop_delay_2-seed-109.json.gz`
- `DATA/raw/run-0034-loop_delay_4-seed-109.json.gz`
- `DATA/raw/run-0035-loop_delay_8-seed-109.json.gz`
- `DATA/raw/run-0036-loop_delay_1-seed-110.json.gz`
- `DATA/raw/run-0037-loop_delay_2-seed-110.json.gz`
- `DATA/raw/run-0038-loop_delay_4-seed-110.json.gz`
- `DATA/raw/run-0039-loop_delay_8-seed-110.json.gz`
- `DATA/raw/run-0040-loop_delay_1-seed-111.json.gz`
- `DATA/raw/run-0041-loop_delay_2-seed-111.json.gz`
- `DATA/raw/run-0042-loop_delay_4-seed-111.json.gz`
- `DATA/raw/run-0043-loop_delay_8-seed-111.json.gz`
- `DATA/raw/run-0044-loop_delay_1-seed-112.json.gz`
- `DATA/raw/run-0045-loop_delay_2-seed-112.json.gz`
- `DATA/raw/run-0046-loop_delay_4-seed-112.json.gz`
- `DATA/raw/run-0047-loop_delay_8-seed-112.json.gz`
- `DATA/raw/run-0048-loop_delay_1-seed-113.json.gz`
- `DATA/raw/run-0049-loop_delay_2-seed-113.json.gz`
- `DATA/raw/run-0050-loop_delay_4-seed-113.json.gz`
- `DATA/raw/run-0051-loop_delay_8-seed-113.json.gz`
- `DATA/raw/run-0052-loop_delay_1-seed-114.json.gz`
- `DATA/raw/run-0053-loop_delay_2-seed-114.json.gz`
- `DATA/raw/run-0054-loop_delay_4-seed-114.json.gz`
- `DATA/raw/run-0055-loop_delay_8-seed-114.json.gz`
- `DATA/raw/run-0056-loop_delay_1-seed-115.json.gz`
- `DATA/raw/run-0057-loop_delay_2-seed-115.json.gz`
- `DATA/raw/run-0058-loop_delay_4-seed-115.json.gz`
- `DATA/raw/run-0059-loop_delay_8-seed-115.json.gz`
- `DATA/raw/run-0060-loop_delay_1-seed-116.json.gz`
- `DATA/raw/run-0061-loop_delay_2-seed-116.json.gz`
- `DATA/raw/run-0062-loop_delay_4-seed-116.json.gz`
- `DATA/raw/run-0063-loop_delay_8-seed-116.json.gz`
- `DATA/raw/run-0064-loop_delay_1-seed-117.json.gz`
- `DATA/raw/run-0065-loop_delay_2-seed-117.json.gz`
- `DATA/raw/run-0066-loop_delay_4-seed-117.json.gz`
- `DATA/raw/run-0067-loop_delay_8-seed-117.json.gz`
- `DATA/raw/run-0068-loop_delay_1-seed-118.json.gz`
- `DATA/raw/run-0069-loop_delay_2-seed-118.json.gz`
- `DATA/raw/run-0070-loop_delay_4-seed-118.json.gz`
- `DATA/raw/run-0071-loop_delay_8-seed-118.json.gz`
- `DATA/raw/run-0072-loop_delay_1-seed-119.json.gz`
- `DATA/raw/run-0073-loop_delay_2-seed-119.json.gz`
- `DATA/raw/run-0074-loop_delay_4-seed-119.json.gz`
- `DATA/raw/run-0075-loop_delay_8-seed-119.json.gz`
- `DATA/raw/run-0076-loop_delay_1-seed-120.json.gz`
- `DATA/raw/run-0077-loop_delay_2-seed-120.json.gz`
- `DATA/raw/run-0078-loop_delay_4-seed-120.json.gz`
- `DATA/raw/run-0079-loop_delay_8-seed-120.json.gz`
- `DATA/runs_compact.json`
- `DATA/runs_index.json`
- `manifest.json`
- `report.md`
- `workflow.json`

## 10. Wissenschaftliche Grenze und Schlussfolgerung

Die technischen Laufdaten duerfen deskriptiv ausgewertet werden. Eine Hypothese gilt dadurch nicht automatisch als bestaetigt oder widerlegt. Kausale Aussagen sind nur fuer explizit kontrollierte Interventionen und nur innerhalb des simulierten Systems zulaessig; biologische Generalisierung erfordert zusaetzliche Evidenz. Die KI-Auswertung ist post-hoc und besitzt keine Evidenzfreigabe.

**Gesamtstatus:** technische Ausfuehrung `completed`, Tick-Vertrag `SATISFIED`, semantische Zuordnung `DIRECT_MATCH`, wissenschaftliche Evidenz `false` bis zur menschlichen Review/Freigabe.
