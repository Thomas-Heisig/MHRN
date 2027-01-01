# EXP-LOCAL-EVAL005-20270101: active_scaling_v2 — RQ-EVAL-005

## Forschungszuordnung
Forschungsfrage: `RQ-EVAL-005`
Hypothese: `H-EVAL-005-A`
Aufgeloester Runner: `run_eval_scaling_v2`

## Protokoll und Einstellungen
Protokoll: `active_scaling_v2`
Angeforderte Mindest-Ticks: `1000`
Seeds: `21001, 21002, 21003`
Tick-Vertrag: `{"mode": "protocol_defined_internal_trials", "requested_ticks": 1000, "status": "NOT_APPLICABLE"}`

## Bedingungen
n128; n1024; n5000; n25000; n100000
Runs: 15; Dauer: 56.621604 s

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
Wiederholung des historischen EXP-BATCH-20260914074039-82, Seeds 21001–21003, fünf Größen, je 32 interne Ticks (UI-Metadatum 1000 wie historisch). Serielle CPU-Messung, keine Lern- oder CUDA-Aussage.
