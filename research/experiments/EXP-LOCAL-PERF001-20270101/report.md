# EXP-LOCAL-PERF001-20270101: subsystem_performance_v1 — RQ-PERF-001

## Forschungszuordnung
Forschungsfrage: `RQ-PERF-001`
Hypothese: `H-PERF-001-A`
Aufgeloester Runner: `run_performance_profile`

## Protokoll und Einstellungen
Protokoll: `subsystem_performance_v1`
Angeforderte Mindest-Ticks: `10000`
Seeds: `101, 102, 103, 104, 105, 106, 107, 108, 109, 110`
Tick-Vertrag: `{"mode": "minimum_per_run", "observed_max": 10000, "observed_min": 10000, "requested_ticks": 10000, "status": "SATISFIED"}`

## Bedingungen
subsystem_profile (comparison)
Runs: 10; Dauer: 0.793799 s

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
Technische Wiederholung von EXP-BATCH-20260914074039-41, Seeds 101–110, 10000 Ticks, registriertes Subsystem-Profil; Zeitmessung ist hardware- und lastabhängig.
