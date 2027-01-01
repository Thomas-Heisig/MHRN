# EXP-LOCAL-REG002-20270101: closed_loop_regulation_v1 — RQ-REG-002

## Forschungszuordnung
Forschungsfrage: `RQ-REG-002`
Hypothese: `H-REG-002-A`
Aufgeloester Runner: `run_regulation_recovery`

## Protokoll und Einstellungen
Protokoll: `closed_loop_regulation_v1`
Angeforderte Mindest-Ticks: `128`
Seeds: `101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120`
Tick-Vertrag: `{"mode": "minimum_per_run", "observed_max": 128, "observed_min": 128, "requested_ticks": 128, "status": "SATISFIED"}`

## Bedingungen
regulation_off (control); regulation_on (treatment)
Runs: 40; Dauer: 0.225997 s

## Daten und Statistik
Versionierte kompakte Run-Projektion: `DATA/runs_compact.json`
Unveränderlicher Rohdatenindex: `DATA/runs_index.json`
KI-Eingabepaket: `analysis/ai_packet.json` (hart begrenzt)
Deterministische deskriptive Statistik: `analysis/statistics.json`
Die Summary verbindet Rohdaten, Formeln, Einzelruns, Bedingungen, Reproduzierbarkeit und AIRR ohne KI-generierte Statistik.

## Epistemische Ebenen
UI-Zustand: Dashboard-Steuerung und Fortschritt; kein wissenschaftliches Ergebnis.
DATA: Rohdaten, Run-Index und deterministische Statistik.
EVID: nicht erzeugt; Clean Freeze, semantische Zuordnung und Human Review erforderlich.
Interpretation: nachgelagerte KI-/Human-Interpretation; keine Ausfuehrungseingabe.

## Evidenzstatus
DATA, Manifest, Workflow und deterministische Statistik sind erzeugt. Wissenschaftliche EVID entsteht erst nach passender semantischer Zuordnung, Clean Freeze und Human Review.

## Hinweise
Technische Wiederholung des bestehenden registrierten EXP-BATCH-20260914074039-39: 20 gleiche Seeds 101–120, 128 Ticks, regulation_off/on. Keine neue formale Evidenzfreigabe.
