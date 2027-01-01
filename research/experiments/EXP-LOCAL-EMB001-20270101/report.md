# EXP-LOCAL-EMB001-20270101: embodied_closed_loop_v1 — RQ-EMB-001

## Forschungszuordnung
Forschungsfrage: `RQ-EMB-001`
Hypothese: `H-EMB-001-B`
Aufgeloester Runner: `run_embodied_closed_loop`

## Protokoll und Einstellungen
Protokoll: `embodied_closed_loop_v1`
Angeforderte Mindest-Ticks: `600`
Seeds: `101, 102, 103`
Tick-Vertrag: `{"mode": "minimum_per_run", "observed_max": 600, "observed_min": 600, "requested_ticks": 600, "status": "SATISFIED"}`

## Bedingungen
closed_loop; yoked_replay; feedback_absent
Runs: 9; Dauer: 0.179274 s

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
Wiederholung des historischen EXP-EMP-20260910-019, 3 Seeds, 600 Ticks, closed_loop/yoked_replay/feedback_absent. Bestehende Design-Lock-Prüfsummen stimmen; explorativer, begrenzter Körperregelkreis, keine Produktionsaktivierung.
