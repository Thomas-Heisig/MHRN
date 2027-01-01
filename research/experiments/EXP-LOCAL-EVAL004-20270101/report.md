# EXP-LOCAL-EVAL004-20270101: active_scaling_v1 — RQ-EVAL-004

## Forschungszuordnung
Forschungsfrage: `RQ-EVAL-004`
Hypothese: `H-EVAL-004-A`
Aufgeloester Runner: `run_eval_scaling`

## Protokoll und Einstellungen
Protokoll: `active_scaling_v1`
Angeforderte Mindest-Ticks: `32`
Seeds: `20001, 20002, 20003`
Tick-Vertrag: `{"mode": "protocol_defined_internal_trials", "requested_ticks": 32, "status": "NOT_APPLICABLE"}`

## Bedingungen
n128; n1024; n5000; n25000; n100000
Runs: 15; Dauer: 56.627551 s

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
Wiederholung des registrierten historischen Plans EXP-EMP-20260910-028 (damals Koordinatenfehler, 0 Messarme); aktuelle Adresskodierung base256 korrigiert, keine neue Änderung. Seeds 20001–20003, fünf Größen, 32 interne Ticks (UI-Metadatum 32, historisch null). Serielle CPU-Messung, 1200s Sicherheitsbudget.
