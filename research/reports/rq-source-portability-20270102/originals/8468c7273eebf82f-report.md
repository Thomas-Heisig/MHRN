# EXP-LOCAL-SNN006-V2-20270101: SNN-006 current 0.7 local paired seed-bound robustness reexecution

## Forschungszuordnung
Forschungsfrage: `RQ-SNN-006`
Hypothese: `H-SNN-006-A`
Aufgeloester Runner: `run_sustained_stability_v2`

## Protokoll und Einstellungen
Protokoll: `sustained_activity_stability_v2`
Angeforderte Mindest-Ticks: `100000`
Seeds: `101, 102, 103, 104, 105, 106, 107, 108, 109, 110`
Tick-Vertrag: `{"mode": "minimum_per_run_with_control_and_treatment", "observed_max": 100000, "observed_min": 100000, "requested_ticks": 100000, "run_count": 20, "status": "SATISFIED"}`

## Bedingungen
paired no_input_control and tonic_drive; 10 registered deterministic realizations; 100000 ticks each; unchanged frozen preregistration
Runs: 20; Dauer: 20.113153 s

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
Authorized local 0.7 reexecution of historical EXP-GEN-0041 (older source), not independent replication. Only registered runner and frozen thresholds. AI backend disabled, all results retained, human review pending.
