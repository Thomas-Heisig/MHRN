# MHRN – Vollständiger Verbesserungskatalog

[Umsetzungs- und Abnahmeplan mit 79 Definition-of-Done-Kriterien](MHRN-UMSETZUNGSPLAN-2027-01-01.md).
Stand: 01.01.2027, 22:00 MEZ. Arbeitskatalog, nicht Abnahmebericht. Priorität P0 = Blocker/Kern, P1 = nächste Forschungs-/Engineeringphase, P2 = anschließende Ausbau-/Publikationsphase. Alle Einträge bedürfen einer tatsächlichen Ergebnisprüfung. Der originale TODO-Bestand und alle Forschungsfragen bleiben erhalten.

## P0 · Release- und Integrationssicherheit (6)

- [ ] A01 · Gesamtregression reparieren: 4 Fehler aus 2878 bestandenen/75 übersprungenen Tests (UTF-8-Signalshutdown, zwei Dokumentations-/Governance-Prüfungen).
- [ ] A02 · Edition 1.8 ausschließlich aus parts/sources generieren; geprüfte Literatur in Zitationsledger, keine veralteten generierten Dateien.
- [ ] A03 · Governance-Klassifikation für sämtliche neuen Forschungsdokumente; Plan ≠ Ergebnis.
- [ ] A04 · Black/Ruff/mypy/Pyright, Python-Matrix, Browser-/API-/Sicherheitstests und echte CI auf exakt gepinntem Kandidaten.
- [ ] A05 · Dashboard-/LUT-Entwicklung, Research/Clean/Main sauber zusammenführen, keine alten Daten oder Receipt-Gates verlieren; separate Core-/Datenschichten.
- [ ] A06 · Reproduzierbare Release-Pakete: Version, Commit, Hash, Release Readiness, Backup/Rollback, Clean ohne Research-DATAs, Research mit Provenienz.

## P0 · Zentrale Oberfläche und tatsächliche Signalhierarchie (8)

- [ ] B01 · Alle Funktionen, Modelle und Einstellungen inventarisieren, einschließlich alter Bereiche und Playground; Status je Funktion statt Scheinbedienung.
- [ ] B02 · Ein zentraler Konfigurationsraum mit Basisparametern (Modell, Größe, Zeit, Seed, Topologie, Backend, Präzision), erweiterte Expertenschalter und Presets.
- [ ] B03 · Grafischer Editor für Neuronen, Synapsen, Cluster, Regionen, Kanäle, Gate-IR und reale Abhängigkeiten; Live-Trace ausschließlich aus echten Laufzeitdaten.
- [ ] B04 · Einheitliche Design-/Menüstruktur, Dashboard/Labor/Research/Catalog/Simulation/Embodiment/Ethik/Dokumente/System; geeignete Elemente aus Old und Playground integrieren.
- [ ] B05 · Einsteiger-Modus mit Tutorial, Lesepfaden, verständlichen Karten, animierten Echtzeit-Flowcharts, optional Profi-Ansicht und Status je Komponente.
- [ ] B06 · Research-Karten: kurze Antwort pro Forschungsfrage, verlinkte Hypothesen, Daten, EVID, Review, Einschränkungen; offene/unvollständige Experimente sichtbar.
- [ ] B07 · Ressourcen-Dashboard, CPU/RAM/GPU/VRAM/SSD, laufende Versuchszahl und Durchsatz, keine fiktiven Werte; separate technische und wissenschaftliche Kennzahlen.
- [ ] B08 · Git und Forschungsnetzwerke in UI zugänglich; Befundexport und Vergleichsansicht.

## P0 · Gate-Compiler, CPU/CUDA und Zustand (8)

- [ ] C01 · Kanonischer ExecutionBackend-Vertrag, einheitliche Neuron-/Synapsen-/Identitätsdaten, D1/D2/D3, numerische Fehler und Replay.
- [ ] C02 · Alle Gate-Typen inventarisieren: G_ATOM, G_HASH, G_SHUFFLE, G_SYNC Semantik/CPU-Referenz ergänzen, nicht blind emulieren.
- [ ] C03 · Gate-genaue CPU/CUDA-Verifikation: Gatter → Sequenz → 5-Neuronen-Cluster → größere Signalhierarchie; bit-exakt bei identischer Semantik, sonst präregistrierte Toleranz/Spike-Parität.
- [ ] C04 · Native Runtime-Integration des zentralen Signalraums und Fuzzy-LUT-Referenz, keine behauptete CUDA-Unterstützung ohne echte Lowering-Ausführung.
- [ ] C05 · Gemeinsamer Lern-/Synapsenvertrag STDP/STP, reward/eligibility, Gewicht, Decay, Delay, Clamping, parallele Kantenidentität und Ereignisreihenfolge.
- [ ] C06 · Checkpoint/Restore vollständiges neuronales, Lern-, RNG-, Queue-, PAN-, Membran-, Energie-, I/O-, Journal-, EXIF/Core-Metadaten-State erhalten; kein Datenverlust.
- [ ] C07 · Kanonische strukturelle Mutation, sichere Barrieren, Proposal/Approval/Journal/Undo, CSR/Schedule-Rebuild und deterministischer Resume.
- [ ] C08 · FE1/2/3 Frozen-Environment und reale RTX3060-CPU/CUDA-Physikprüfungen, neuronale I/O und kausale Trajektorien.

## P0 · Echte neuronale Lernfunktion (7)

- [ ] D01 · Reproduzierbares Minimum: AND/OR/XOR tatsächlich lernen statt handkodieren; einfache lineare und nichtlineare Kontrollen.
- [ ] D02 · Native Sequenz- und Assoziationsaufgabe, V82b/V84 Grenzen (25%/50% Überlappung) prüfen, Hemmung und separierte Readouts.
- [ ] D03 · GEN001-V2 negative Generalisierung diagnostizieren: 0/480, kontrollierte Lern-, Stimulus-, Readout- und Positivkontrollen; neues Protokoll statt Altbefund umwerten.
- [ ] D04 · Etablierte Aufgaben SHD, Sequential MNIST, Few-Shot, gegebenenfalls TEMPO; feste Split/Seeds/Trainingsbudget und unabhängige Testdaten.
- [ ] D05 · LIF/RS/FS/LTS/Resonator/HH/Izhikevich und Open Loop, PAN/Feedback mit gleichen Ressourcen und getrennten Lernregeln; nur nach fertiger Integration neue Versuche.
- [ ] D06 · Tatsächliche native Lernupdates messen: richtige und falsche Signale, Ausschluss von Label-Leckage, Robustheit, Forgetting, Transfer, Out-of-distribution und Abstention.
- [ ] D07 · Prospektiv aussichtsreichste Konfiguration anhand Validierung auswählen, dann größere eingefrorene Simulation; keine Siegerwahl anhand Holdout.

## P0 · Fuzzy-LUT, Komposition und graduelle Dynamik (7)

- [ ] E01 · Binäre LUT zu gradueller Ausgabe: analoge Werttabelle, Interpolation, numerische Auflösung, hard/linear/sigmoid Membership, separate Spike/Wahrscheinlichkeit.
- [ ] E02 · Native dynamisch lernende LUT-Einträge; vier Fälle TP/TN/FP/FN, signed reward/eligibility, Anti-Hebbian und Confidence/Width getrennt, negative Credit-Regel.
- [ ] E03 · Selbstgebildete Cluster/Prototypen statt fest codierter Vorbilder; unbekanntes Muster in First Area aufnehmen, Wiederholung → Promotion, Pruning/Retention/Novelties nachvollziehbar.
- [ ] E04 · Einmalspeicherung mit referenzbasierter Hierarchie und expliziter Versionierung/GC; Komposition durch Indexreferenzen, nicht unkontrollierte Datenkopien.
- [ ] E05 · Extrapolation mit Unsicherheits- und Enthaltungslogik; kontinuierlicher Kontext, Messfenster, Nicht-Ereignisse und fehlende Daten getrennt behandeln.
- [ ] E06 · Noradrenalin-Schwellenreferenz, unabhängiger Gain, Clamp/Baseline, andere Modulatoren, Rauschen und Drift in klarer physikalischer/algorithmischer Semantik.
- [ ] E07 · Stochastische Aktivierung, hybride Tick/Event-Approximation, Precision/dt-Konvergenz gegen analytische/independent Referenz; keine willkürlichen Tick-Skips.

## P1 · Biophysik und neuronale Architektur (7)

- [ ] F01 · Einzelne frühe Aktivierung, intrinsische Selbsterhaltung, Bildung neuer Zellen/Synapsen und Antwort auf externe Sinnesreize als separate Hypothesen.
- [ ] F02 · Astrozyten, Neuromodulatoren, dendritische Mechanismen, Homeostase, Metaplastizität, STDP/STP und konkurrierende Regeln optional neutral/aktiv testen.
- [ ] F03 · Beliebige Zellmodelle, Punkt- und Multikompartimentneuronen, elektrische Kopplung, kontinuierliche Ströme und diskrete Spikes getrennt.
- [ ] F04 · PAN-Open-Loop/Closed-Loop/Feedback, Izhikevich-Varianten und alle Playground-Richtungen integrieren; Semantik vor kanonischer Ausführung.
- [ ] F05 · Topologievergleich 2D–5D und weitere/hypercube bei kontrollierter Verkabelung, Grad, Modellgröße und geometrischer Konstruktion; 5D-Überlegenheit erst beweisen.
- [ ] F06 · Einzel- und Populationskodierung, Reizkanäle, echte Daten, Rauschen, Drift, Läsion, Dropout, Dimension ablation, Regeneration und Grenzlast.
- [ ] F07 · Metaplasticity, Bildung/Alter/Verlust von Neuronen und Synapsen, Growth/Pruning/Apoptosis; Energie- und Erholungsparameter kontrollieren.

## P1 · Skalierung, Timing und Speicherhierarchie (7)

- [ ] G01 · 50-Hz-Wandzeit-Ziel (20 ms je vereinbarter Einheit), Logikzeit separat; p50/p95/p99/max, Deadline-Misses und echte Ereignis-/Neuron-Updates.
- [ ] G02 · CPU/GPU/Tiered-Referenzprofile: tatsächliche vollständige Bytes (Zelle, Kante, Queue, Trace, Metadaten, Checkpoint), VRAM/RAM/SSD und I/O messen.
- [ ] G03 · Aktivitätsorientiertes VRAM/RAM/SSD Hot/Warm/Cold, Vergleich LRU/Prefetch/Vollspeicher; seltene kausale Ereignisse schützen, State- und Checkpoint-Parität.
- [ ] G04 · Physische VRAM-/RAM-Kapazitätssimulation getrennt von gleichzeitig verarbeiteten Neuronen; keine Behauptung 80 Mio./Milliarden ohne Messung.
- [ ] G05 · Progressive 10k/100k/1M/5M und erst nach Preflight weiter; 100k/10M Synapsen und große Lastgrenzen mit Speicher- und Ressourcenmonitoring.
- [ ] G06 · Multirate FAST/MEDIUM/SLOW, logisch deterministischer Scheduler, kausale Event-Queue, kein stilles Tick-Skippen; physische Parallelität erst mit Digest-Parität.
- [ ] G07 · Rechenaufwand, CPU/GPU-Transfer, Strom/Energie pro korrekt gelöster Aufgabe, Compile/Warmup getrennt; Multi-GPU erst nach Single-GPU-Parität.

## P1 · Fremdsimulatoren und gemeinsame Benchmarkplattform (8)

- [ ] H01 · Versionsfixiertes Funktionsinventar je Backend mit Parameter-, Einheiten-, Modell-, Stimulus-, Solver-, Delay-, RNG- und Resultat-Mapping.
- [ ] H02 · Brian2 vorhandene Referenzrunner/Worker ausbauen; CPU LIF/HH/f-I/Netz/STDP-Referenzen, Timing/Voltage/Spike-Abweichung.
- [ ] H03 · NEST/NESTML, NEURON, ANNarchy, BindsNET, snnTorch, Brian2CUDA/GeNN, PyNN/NeuroML, SpikingJelly/Norse/Arbor schrittweise als ausführbare Adapter.
- [ ] H04 · Izhikevich/SNN, Spiky/LUTorch, HCEspino, SNN-Transformer, TinyTapeout, Maes, neuroSush, Funasaki, SAL, FSNN, Nguyen, SpikeX, OSCEN, Anti-LIF und NeuroTrain berücksichtigen; Lizenz/Semantik/Version prüfen.
- [ ] H05 · STEP und TEMPO als standardisierte Benchmarkfamilien; Positiv-/Negativ-/Null-/Shuffled-Kontrollen und matched einfache/starke Baselines.
- [ ] H06 · Gemeinsamer JSON/JSONL/CSV-Export, Run-Manifest und Trace-Schema, IDs/Units/Timestamp/Provenienz; optional Parquet/HDF5/NWB nach Prüfung, NeuroML/PyNN/BIDS nur passende Daten.
- [ ] H07 · Adapter separat isolieren, keine fremden Codepfade als eigene MHRN-Lernleistung verbuchen, fehlende Funktionen explizit markieren; CLI/API für externe Auswertung.
- [ ] H08 · Reproduktion fremder Originalresultate vor gemeinsamen Vergleichen, unabhängiger Parser/Import/Export-Roundtrip, reproduzierbares fremd nutzbares Benchmarkpaket.

## P1 · Experiment-Katalog, Evidenz und methodische Priorisierung (8)

- [ ] I01 · Historische, formale, explorative, PAN, Proofing und RQ-Läufe vollständig inventarisieren; fertig, audit-only, invalid, blocked und echte DATA getrennt.
- [ ] I02 · Alle noch fehlenden Implementierungen/Adapter operational machen, Protokolle einfrieren, erforderliche Freigabe und sichere Gates; auf Thomas-PC echte Läufe.
- [ ] I03 · Vorabregistrierung inkl. Falsifikationsschwellen, Tests, Auswertung, Power/Budget, statistischer Einheit, Mehrfachkorrektur, Ausschlüsse und Stopps.
- [ ] I04 · Positivkontrolle der Messkette, Negativ-, Null-Lern-/Shuffle-Kontrollen und realistische Baselines für jede Serie; bei ungültiger Messkette keine EVID.
- [ ] I05 · Systematische Komponentenablation A–F, separate Lern-/Speicher-/Topologie-/Zeit-Semantik; negative Ergebnisse erhalten, keine nachträgliche Erfolgsdefinition.
- [ ] I06 · Alle RQ beantworten mit Befund, Beleg, Grenzen, offen mit Grund; R6–R12 als prospektive Kandidaten, nicht als abgeschlossen ausweisen.
- [ ] I07 · Menschliche Review-Entscheidung vs. KI-Review separat; historische IDs und zurückgezogenes EVID17 unverändert, 19 vorhandene EVID auf fünf Claims korrekt darstellen.
- [ ] I08 · Echte positive und negative Replikationspakete, V84/GEN001 separat, externe Replikation und EVID-Promotion nur mit tatsächlichen Voraussetzungen.

## P2 · Embodiment, funktionales Denken und Selbstmodell (6)

- [ ] J01 · Neural-I/O als Sinneskanal; Internet als nativ codierter Sensorstrom nur kontrolliert, read-only/isoliert, keine unkontrollten externen Aktionen.
- [ ] J02 · EfferenceCopy, EffectPrediction, ObservedEffect, Selbst-/Fremd-/Misch-/Ungewiss-Attribution, SelfCausalModel und Observer-/Feedback-Loopback.
- [ ] J03 · Self-/World-/Memory-Model, Prediction Error, intern persistenter Zustand, kontrafaktische Wahl, Metakognition/Confidence, reflektierende Schleifen; ablatieren und LLM-off prüfen.
- [ ] J04 · Entwicklungsphasen, multimodale Kanäle, Open-loop/closed-loop, simulierte Körper/Umgebungen und Sensor/Aktor-Mapping, Safety-/Ethikgrenzen.
- [ ] J05 · Funktionalen Denkbegriff operationalisieren: interne Persistenz, Gegenwartsentkopplung, kontrafaktische Verarbeitung, Selbstkausalität, erinnerungsbasierte Revision, Metarepräsentation und Generalisierung.
- [ ] J06 · Langzeit- und verteiltes Embodiment erst nach Single-System-Nachweis; kein Schluss auf subjektives Bewusstsein aus Spike-Aktivität oder Modelloutput.

## P2 · Wissenschaftliches Gesamtwerk und Veröffentlichung (7)

- [ ] K01 · Vollständige sprachliche Überarbeitung, Buchstruktur: Theorie, Architektur, Methoden/Versuche, Nebenstränge, Software-Referenz, Quellen/Index und fokussierte Paper.
- [ ] K02 · Alle Kernfragen und Begriffe, Definitionen, lesbare Diagramme, RQ-Hypothesen-Claims-Evidence-Matrix, Ergebnisse einschließlich Nullbefunde.
- [ ] K03 · Systematische Prior-Art-Recherche und korrekte Zitation inkl. exakter Edition/DOI/Status, keine Neuheitsbehauptung aus fehlender Suche.
- [ ] K04 · Release, Software/Research-DOIs, Dataset-DOIs, Reproduktionspakete, ORCID/GitHub/Zenodo/HuggingFace/OSF/Neurostars und korrekte fremde Namenszuordnung.
- [ ] K05 · Clean- und Research-Version, öffentliche Demo und Tutorial, FAIR-Export, unabhängige Reviewer, wissenschaftliches Fachnetzwerk und gezielte Kontaktentwürfe erst nach Vergleich.
- [ ] K06 · NICE-Fokus Jan 6, Ergebnisse Jan 13, Draft Jan 20, Go/no-go Jan 26; nur bei tatsächlichem neuen Ergebnis; arXiv/NeuroLibre/PCI/JOSS je nach Scope und Autorfreigabe.
- [ ] K07 · Öffentlichkeitsarbeit erst bei belastbarer Reife, Fachbuch + fokussierte Artikel, transparente begrenzte Claims und keine verfrühte Durchbruchswerbung.

**Neue konsolidierte Arbeitspositionen: 79.** Diese gruppieren überlappende Aufgaben, zählen keine Forschungsfragen oder tatsächlichen Erfolge. Die historischen Checklisten im Anhang werden unverändert als offene Quellpositionen übernommen; viele überlappen mit A–K, einige können bereits technisch erledigt sein und müssen vor erneutem Lauf geprüft werden.

## Anhang – originale noch nicht abgehakte TODO-Positionen (mit Quellenzeile)


### docs/08-roadmap/TODO.md (85 nicht abgehakt)

- Zeile 30: - [ ] Complete next-source CI and trusted verification refresh, rebind Clean export, and obtain release approval.
- Zeile 31: - [ ] Owner-PC source-specific one-use authorization and actual formal EVAL003-V2 execution; no result or EVID claimed.
- Zeile 64: - [ ] Add the remaining recurrent/plastic/sparse workloads, an appropriate restricted adapter and separately measured build, initialization, simulation and memory phases before calling the full suite complete.
- Zeile 77: - [ ] Execute the locked sparse tiers on the authorized local host, expand reference/plastic parity beyond the fixed fixture, measure runtime/OS memory comparably and review any formal study separately.
- Zeile 83: - [ ] Register the canonical RQ/H for memory compression, obtain scientific review, bind the required clean freeze and separately authorize execution: [R1 protocol](../../research/preregistrations/PREREG-MEM-COMPRESSION-R1.md).
- Zeile 88: - [ ] Complete the 5D ablation executable runner and preflight, freeze the executable package and obtain execution authorization: [R2 design](../../research/preregistrations/PREREG-5D-MATCHED-R2.md).
- Zeile 92: - [ ] Obtain scientific review of the exploratory H-EMB-001-B V4 results and make any EVID decision separately: [report](../../research/experiments/EXP-EMB001B-UNSEEN-V4-20261024/report.md).
- Zeile 95: - [ ] Obtain genuine independent external assessment of the prior-art review: [review](../../research/reviews/PRIOR_ART_REVIEW_20261024.md).
- Zeile 99: - [ ] Before enabling online external-review collection, resolve storage, backup/restore, custom-domain DNS/TLS if used, study-specific legal/ethics and independent administration/review requirements. Collection remains disabled: [deployment readiness](../../research/external_review/deployment_readiness.json).
- Zeile 128: - [ ] **GEN-001: genuine held-out stimulus generalization (post-0.7 source audit, `102f7a256`).** The current partition loop [`probe_learning_partitions`](../../src/experiments/learning_lab.py) iterates validation/holdout labels but does not use `_trial_index` when probing (lines 341–370); the direct `run_learning_experiment` loop repeats the same omission (lines 390–405). Each partition thus repeats the deterministic configuration and weight vector; the episode count is not evidence of distinct stimuli. [`run_generalization`](../../src/research/followup_experiments.py) changes drive scale across 0.85/1.00/1.15 but writes empty before/after state digests. Its `generalization_success=trained_spiked` and `p_success_after` are derived from a single diagnostic probe despite separately recorded holdout fractions; the direct learning lab instead tests positive holdout fraction against validation fraction. The two decision rules are inconsistent. Retain the existing observations only as bounded drive-perturbation results, not proof of unseen-stimulus generalization. Before any new execution, preregister a separately versioned protocol with distinct, seed-bound stimulus identities and disjoint train/validation/holdout manifests. Use one shared episode-driven evaluator for both entry points; freeze trained weights before evaluation, preserve learning-on/off/sham matched controls, record actual delivered schedules, weight/state hashes and spike/response traces per episode, and reject train/holdout schedule identity even when stimulus IDs differ. Freeze the per-seed decision rule so actual held-out performance and perturbation improvement are compared against **both** learning-off and sham controls; do not score a diagnostic cue as generalization. Add an explicit fixture where the diagnostic cue succeeds but genuine holdout fails, and require the generalization decision to fail. Require source-bound engineering fixtures and human protocol review before separate owner-PC execution authorization. Preserve historical protocol, observations and review state; do not retroactively reclassify SNN005, V82b or V84, or promote EVID automatically. Candidate engineering implementation: [proposal](../../research/proposals/PROPOSED-GEN001-V2.json) and [native episode evaluator](../../src/research/generalization_episode_v2.py). The [review package](../../research/proposals/PROPOSED-GEN001-V2-review.md) materializes all 20 exact seed schedules, freezes the complete parameter candidate and prespecifies paired descriptive/conditional analyses. The public fixture path remains limited to six tiny synthetic episodes. The separate protected local worker requires genuine source-bound CI/Gates A–C, explicit human plan review and a one-use THOMAS-PC authorization outside Git; none is issued by this candidate. No registered scientific runner, claim of confirmatory inference, or scientific result.
- Zeile 215: - [ ] Execute the 100k-neuron/10M-synapse upper point on a memory-appropriate
- Zeile 269: - [ ] **Sustained-activity V2 campaign dispatch (post-0.7 source audit, `102f7a256`).** The registered [`sustained_activity_stability_v2` protocol](../../research/protocols/SNN_STABILITY_V2.operational.json) names `run_sustained_stability_v2` in [`stability_followups`](../../src/research/stability_followups.py), but [`empirical_campaign.runner`](../../scripts/empirical_campaign.py) searches only `experiment_suite` and `followup_experiments`. At the audited base this campaign dispatch could not resolve the registered runner; this dispatch defect does not negate a separate valid local run. Add one explicit allowlisted protocol-to-runner resolution and an engineering fixture proving exact registration resolves, while unknown/arbitrary runners still fail closed. Preserve the existing frozen seed-bound paired-control contract and resource preflight; a distinct source-bound review and local execution authorization are required before any further formal run. The technical note is not a scientific result. Candidate dispatcher implementation and exact registered-runner fixture are prepared, preserving the existing foundational composite. This change only verifies technical name resolution. Separately, the owner-authorized local SNN006 V2 run has already completed (20/20 valid, 19/20 old traces exactly reproduced); human review remains pending and raw DATA is not published by this candidate. This dispatch correction is not a scientific result and does not imply a missing SNN006 execution or authorize another run.
- Zeile 307: - [ ] Obtain independent replication, human EVID review and required external ethics decisions. Existing internal reviews and EVID records remain scoped project evidence; genuine external gates are documented as incomplete: [External evidence gate](../../research/external_evidence_gate.json).
- Zeile 328: - [ ] Complete the separate scientific Human Review of R2 before EVID or replication-credit changes.
- Zeile 341: - [ ] Introduce a canonical `ExecutionBackend` boundary; RuntimeController decides when to run, backend decides how state advances. An optional backend path exists, but native execution does not yet implement the complete backend contract, and external backend/network state and homeostasis are not integrated. (`src/runtime/backend.py`, `src/controller/runtime.py`, `tests/test_execution_backend_contract.py`)
- Zeile 343: - [ ] Freeze one canonical neuron/synapse state and identity contract consumed by CPU and CUDA.
- Zeile 345: - [ ] Freeze one canonical Learning/Synapse contract for STDP, STP, eligibility, reward timing, update ordering, delayed emission, decay and clamping.
- Zeile 347: - [ ] Move D1/D2/D3, fail-closed numeric checks, execution fingerprint and replay contracts out of Playground-specific ownership.
- Zeile 349: - [ ] Bind CUDA execution to canonical RuntimeCheckpoint/RuntimeBundle/StructuralJournal storage rather than Playground session persistence.
- Zeile 351: - [ ] Canonicalize BoundaryFrame/codec/gateway contracts for backend-neutral Neural I/O.
- Zeile 356: - [ ] Execute CUDA-1.6 as frozen-boundary parity first, then deterministic live closed-loop parity.
- Zeile 360: - [ ] Freeze PAN hyperstate semantics before porting Health/Energy/Consolidation/Apoptosis/Growth to CUDA.
- Zeile 361: - [ ] Route CUDA structural mutation through deterministic host barriers and canonical Proposal -> Approval -> StructuralPlasticityEngine -> Journal/Undo.
- Zeile 365: - [ ] Design a versioned restricted model-description/equation contract; do not begin with unrestricted user code.
- Zeile 366: - [ ] Add explicit physical-unit metadata and dimensional validation at model/configuration boundaries.
- Zeile 367: - [ ] Design a generalized versioned synapse-rule interface that first reproduces the canonical MHRN learning contract.
- Zeile 369: - [ ] Implement a restricted Brian 2 reference adapter for preregistered comparisons with explicit units/integrator/delay/RNG mapping.
- Zeile 370: - [ ] Evaluate multicompartment neurons as a separate optional model family.
- Zeile 371: - [ ] Evaluate electrical/gap-junction synapses only after spike-event and continuous-current edge semantics are separated.
- Zeile 372: - [ ] Evaluate broader stochastic/SDE model support only where required by registered research protocols.
- Zeile 373: - [ ] Treat Brian2GeNN/Brian2Lava/Loihi/SpiNNaker-class targets as optional interoperability adapters, not hidden MHRN core dependencies.
- Zeile 374: - [ ] Evaluate multi-GPU only after single-GPU canonical semantics, checkpointing and parity are closed.
- Zeile 386: - [ ] Implement and test `mhrn-learning-synapse-v1` on both CPU and CUDA backends.
- Zeile 387: - [ ] Extend RuntimeCheckpoint/RuntimeBundle to every active
- Zeile 398: - [ ] Complete the broader FE-1/FE-2/FE-3 trajectory-capture matrix and fail-closed physical replay validation. The bounded FE-1/FE-2/FE-3 implementations and three-tick deterministic-target D3c acceptance exist, but broader workload and resident-state coverage remain open.
- Zeile 402: - [ ] Add canonical approval-policy artifact hashing and structural-barrier execution-segment tests.
- Zeile 423: - [ ] Complete the remaining native parity and resident-state promotion; the extraction itself does not complete productive backend integration.
- Zeile 425: - [ ] Align Playground CUDA plasticity with the canonical Learning/Synapse contract before promotion.
- Zeile 427: - [ ] Promote closed-loop environment pieces only after Frozen-Environment FE-1/FE-2/FE-3 contracts are executable.
- Zeile 429: - [ ] Promote PAN hyperstate only after RQ-PAN-SEM-001 semantic freeze.
- Zeile 446: - [ ] Extend canonical D1/D2 parity beyond the bounded passing workload. The optional full hardware matrix remains open: [hardware acceptance](../canonical/HARDWARE_ACCEPTANCE_2026-12-29.md).
- Zeile 451: - [ ] Keep learning/plasticity promotion blocked until the canonical Learning/Synapse contract is implemented by both compared backends.
- Zeile 461: - [ ] Execute the optional post-extraction full recurrent/plasticity matrix on RTX 3060 with `python scripts/run_cuda_hardware_acceptance.py --require-gpu "RTX 3060" --full`. The standalone bounded D1/D2 acceptance and canonical Frozen-Environment FE-3 test already passed on 2026-12-29; this checkbox is for the broader optional matrix, not for those bounded acceptance results.
- Zeile 466: - [ ] Keep D3 incomplete until Frozen-Environment FE-2/FE-3 causal trajectory parity exists.
- Zeile 468: - [ ] Keep plasticity non-canonical until the CPU/CUDA learning-contract alignment is complete.
- Zeile 482: - [ ] Extend the bounded physical CPU/CUDA closed-loop binding to every continuation-critical field in the broader FE-3 workload.
- Zeile 484: - [ ] Execute broader physical CPU-vs-CUDA D1/D2/D3 acceptance on RTX 3060.
- Zeile 485: - [ ] Preserve the result as Engineering Verification until a separately preregistered study exists.
- Zeile 503: - [ ] Review/freeze RQ-PAN-SEM-001 contract semantics.
- Zeile 504: - [ ] Canonicalize feedback projection semantics.
- Zeile 505: - [ ] Canonicalize PAN checkpoint/restore continuation state.
- Zeile 506: - [ ] Move PAN execution to canonical CUDA only after semantic freeze and physical FE-3 acceptance.
- Zeile 508: - [ ] Keep structural Growth/Pruning/Apoptosis behind the separate Proposal/Approval/Journal barrier contract.
- Zeile 520: - [ ] Wire every structural mutation through the canonical execution barrier.
- Zeile 521: - [ ] Verify topology-generation/CSR/schedule rebuild before resume.
- Zeile 522: - [ ] Review and freeze the contract.
- Zeile 531: - [ ] Decide canonical edge identity for parallel synapses.
- Zeile 532: - [ ] Decide STP contract semantics.
- Zeile 533: - [ ] Align credit-window/delayed-reward semantics.
- Zeile 534: - [ ] Align weight-decay semantics and pair parameters.
- Zeile 535: - [ ] Freeze contract and implement both CPU/CUDA against the same version.
- Zeile 536: - [ ] Run learning D2/checkpoint parity and only then preregister learning studies.
- Zeile 545: - [ ] Bind an exact post-merge source/config digest and separately authorize execution of `cpu_self_parity_v1`.
- Zeile 546: - [ ] Perform the physical RTX-3060 Wave-5B acceptance separately; it remains Engineering Verification and is not substituted by this CPU study.
- Zeile 547: - [ ] Resolve all five Wave-7 learning divergences before freezing a common CPU/CUDA learning contract.
- Zeile 555: - [ ] Complete the resulting human reviews; execution and review requests do not substitute for reviewer decisions.
- Zeile 556: - [ ] Keep gateway Plastic and confirmatory executions blocked until their own frozen, registered preregistration and execution authorization exist.
- Zeile 572: - [ ] Create separate DOI deposits for release-quality experiment datasets rather than misusing software tags
- Zeile 574: - [ ] Finalize appropriate OSF registrations/preregistrations after actual protocol freeze.
- Zeile 576: - [ ] Verify DOI auto-update permissions (public profile completion does not prove permissions).
- Zeile 582: - [ ] Verify correction of the OpenAlex authorship assignment to the correct ORCID; a correction request has been submitted. No claim to unrelated author records.
- Zeile 583: - [ ] Claim/merge only correct Semantic Scholar author/paper records after MHRN is indexed. Exact concept/version DOI lookups did not return an eligible work; no namesake claim.
- Zeile 584: - [ ] Verify Google Scholar indexing / author profile. Exact MHRN title search has not yet returned an eligible owned paper; registration requires selecting a work. Never select unrelated namesakes.
- Zeile 586: - [ ] Verify archival of the latest release/current GitHub origin separately.
- Zeile 589: - [ ] Prepare a focused English arXiv-ready manuscript (cs.NE likely for SNN model/methods; q-bio.NC only for genuine neuroscience contribution), verify new-category endorsement and provenance ([categories](https://arxiv.org/category_taxonomy), [endorsement](https://info.arxiv.org/help/endorsement.html)). Current WIP Edition 1.8 is not a finished submission.
- Zeile 591: - [ ] Prepare NeuroLibre-compatible focused public Git repository, pinned input data, MyST/notebooks, Binder runtime, paper.md/paper.bib; verify scope and uncached local build ([structure](https://docs.neurolibre.org/en/latest/STRUCTURE.html), [submission scope](https://docs.neurolibre.org/en/latest/SUBMIT.html)).
- Zeile 592: - [ ] Run actual [NeuroLibre/RoboNeuro preview](https://docs.neurolibre.org/en/latest/TEST_SUBMISSION.html) after scope, reproducibility package, verified release.
- Zeile 593: - [ ] Submit suitable focused preprint to matching PCI for external recommendation/review after actual release and approval. PCI Neuroscience for a quantitative neural contribution; PCI Network Science only for an actual topology-method contribution ([submission rules](https://peercommunityin.org/submit-a-preprint-to-pci/)).
- Zeile 600: - [ ] Complete WorkflowHub profile after the announced holiday downtime (Jan 4). Consider JOSS later for genuine research software peer review, not a substitute for evidence.
- Zeile 601: - [ ] Claim/update ResearchGate profile with legally shareable DOI/preprint links. Registration currently requires an institution and department; independent researcher entry has no matching institution. Obtain legitimate eligibility; do not invent an affiliation.
- Zeile 603: - [ ] Prepare narrow reproducibility invitation and verify conflict/affiliation before approved targeted outreach. No external contact or independent replication yet.
- Zeile 605: - [ ] Prepare a focused reproducibility package and candidate abstract; internal checkpoints Jan 6 (focus), Jan 13 (results), Jan 20 (draft), Jan 26 go/no-go; these are scheduled for the author. The [official NICE call](https://easychair.org/cfp/nice2027) accepts 1–2 page work-in-progress abstracts by Feb 1 AoE, for a poster or 10-minute lightning talk, not IEEE proceedings; decision Feb 16. Lead with newly reviewed learned-function results if ready, or genuinely new reviewed resource-matched topology/temporal-order reproducibility analysis against EVID-2026-19 (64 neurons/246 edges, 20 paired seeds, mixed metrics, no established 5D advantage), not the old result marketed as new. Skip deadline if no qualifying new result. [Regular registration](https://niceworkshop.org/nice-2027/registration/) is £450 through Jan 17, then £550; acceptance follows discount expiry. No travel or payment without separate decision, confirmed terms and owner approval.
- Zeile 606: - [ ] Publish the independent-replication call as its own DOI-bearing research object
- Zeile 616: - [ ] Review the six stale Space files absent from the current canonical source (`.lla-embeddings.json`, `.lla-index.json`, `.lla-profile.json`, `.publication-integration-result.json`, `huggin.ps1`, `noop`) and establish an explicit reviewed allowlist/cleanup procedure. No remote deletions until provenance, visibility, backups and owner approval are settled; incremental upload does not prune old paths.
- Zeile 619: - [ ] Verify Alpha.9 indexing in OpenAIRE and Software Heritage separately; previous verified records remain historical. Verify the GitHub/Zenodo/ORCID linkage and DOI auto-update permissions through actual account inspection if authorized.

### docs/08-roadmap/TODO_ALPHA8_RECURSIVE_LOOPBACKS.md (117 nicht abgehakt)

- Zeile 9: - [ ] Bestehende Black-Fehler beheben; keine neue Feature-Implementierung auf ungeformattetem Stand beginnen
- Zeile 10: - [ ] Die aktuell sechs mypy-Fehler sauber typisieren statt pauschal zu ignorieren
- Zeile 11: - [ ] Python 3.11/3.12/3.13 Vollsuite erneut ausführen
- Zeile 12: - [ ] Black, Ruff, Pylint, mypy, Pyright und Scientific Integrity Gate vollständig grün bekommen
- Zeile 13: - [ ] Clean-Freeze mit Git SHA, Tree-Digest und Teststatus erzeugen
- Zeile 17: - [ ] Paket `src/self_causality/` anlegen
- Zeile 18: - [ ] `EfferenceCopy` als immutable Record vor autorisierten Aktionen implementieren
- Zeile 19: - [ ] `EffectPrediction` mit Signal, Richtung, Wertebereich, Verzögerung, Toleranz und Confidence implementieren
- Zeile 20: - [ ] `ObservedEffect` ausschließlich aus realen Sensor-/Environment-Beobachtungen ableiten
- Zeile 21: - [ ] `CausalAttributionClass` mit `SELF_CAUSED`, `EXTERNAL_CAUSE`, `MIXED`, `UNCERTAIN`, `NO_EFFECT` implementieren
- Zeile 22: - [ ] `CausalAttribution` mit Match-, Temporal-, Alternative-Cause-Score und Confidence implementieren
- Zeile 23: - [ ] Deterministischen `CausalComparator` implementieren
- Zeile 24: - [ ] `SelfCausalModel` mit actuator-/sensorbezogener Causal Confidence und Replay-Support implementieren
- Zeile 25: - [ ] `SelfCausalLoopback` implementieren, der Attributionen optional wieder als typisierten Input verfügbar macht
- Zeile 26: - [ ] Observer Mode sicherstellen: `feedback_gain=0.0` erzeugt Records ohne SNN-Rückwirkung
- Zeile 27: - [ ] Rückführung nur bei `self_causal_feedback_enabled=true` und positivem `feedback_gain` zulassen
- Zeile 28: - [ ] LLM/Language Organ ausdrücklich von kausalen Schreibrechten ausschließen
- Zeile 29: - [ ] Fehlende oder veraltete Beobachtungen als `UNCERTAIN` bzw. Confidence-Abfall behandeln
- Zeile 30: - [ ] Loopback-off muss funktional und digest-seitig die Alpha.7-Baseline reproduzieren
- Zeile 34: - [ ] Deterministischen `MultirateScheduler` in die bestehende Runtime integrieren
- Zeile 35: - [ ] SNN-Tick unverändert lassen; Multirate als übergeordnete Kontrollschicht implementieren
- Zeile 36: - [ ] FAST-Layer mit Default `100 Hz` einführen
- Zeile 37: - [ ] MEDIUM-Layer mit Default `10 Hz` einführen
- Zeile 38: - [ ] SLOW-Layer mit Default `1 Hz` einführen
- Zeile 39: - [ ] VERY_SLOW/ADAPTIVE-Layer optional und standardmäßig deaktiviert vorbereiten
- Zeile 40: - [ ] `logical_time` als wissenschaftlichen Default implementieren
- Zeile 41: - [ ] `wall_clock` nur explizit klassifiziert im Operator Mode zulassen
- Zeile 42: - [ ] `catch_up_policy` mit `drop`, `catch_up`, `single_latest` implementieren
- Zeile 43: - [ ] Effektive Ausführungsticks aller Layer protokollieren
- Zeile 44: - [ ] Frequenzabbildung ohne driftende Float-Zeit implementieren
- Zeile 45: - [ ] Beispiel verifizieren: `dt_ms=1.0`, FAST=100 Hz -> FAST alle 10 Ticks
- Zeile 46: - [ ] Beispiel verifizieren: `dt_ms=0.5`, FAST=100 Hz -> FAST alle 20 Ticks
- Zeile 50: - [ ] `parallel_mode=logical` als Default einführen
- Zeile 51: - [ ] Logische Parallelität klar von physischer Thread-/GPU-Parallelität trennen
- Zeile 52: - [ ] Keine unkontrollierte physische Parallelität im wissenschaftlichen Default aktivieren
- Zeile 53: - [ ] Für spätere physische Parallelisierung Digest-Gleichheit und kanonische Output-Reihenfolge als Pflicht definieren
- Zeile 54: - [ ] Sequenziell vs. parallel nur als eigenes Performance-/Equivalence-Treatment messen
- Zeile 58: - [ ] `recursive_loopback.enabled` explizit in `build_parameters()` aufnehmen
- Zeile 59: - [ ] `recursive_loopback.self_causal_feedback_enabled` aufnehmen
- Zeile 60: - [ ] `recursive_loopback.prediction_horizon_ticks` aufnehmen
- Zeile 61: - [ ] `recursive_loopback.causal_window_ticks` aufnehmen
- Zeile 62: - [ ] `recursive_loopback.attribution_threshold` aufnehmen
- Zeile 63: - [ ] `recursive_loopback.uncertainty_threshold` aufnehmen
- Zeile 64: - [ ] `recursive_loopback.max_pending_actions` aufnehmen
- Zeile 65: - [ ] `recursive_loopback.persist_records` aufnehmen
- Zeile 66: - [ ] `recursive_loopback.feedback_gain` aufnehmen
- Zeile 67: - [ ] `multirate.enabled` aufnehmen
- Zeile 68: - [ ] `multirate.mode` aufnehmen
- Zeile 69: - [ ] `multirate.fast_hz` mit Default 100 Hz aufnehmen
- Zeile 70: - [ ] `multirate.medium_hz` mit Default 10 Hz aufnehmen
- Zeile 71: - [ ] `multirate.slow_hz` mit Default 1 Hz aufnehmen
- Zeile 72: - [ ] `multirate.very_slow_hz` mit Default 0 Hz aufnehmen
- Zeile 73: - [ ] `multirate.catch_up_policy` aufnehmen
- Zeile 74: - [ ] `multirate.parallel_mode` aufnehmen
- Zeile 75: - [ ] Alle neuen Werte `scientific_sensitive=True` markieren
- Zeile 76: - [ ] Restart-/Runtime-Mutability-Metadaten gemäß Architekturdokument setzen
- Zeile 77: - [ ] Confirmatory Mode gegen unregistrierte Änderungen absichern
- Zeile 78: - [ ] Pending-Change-Mechanik wiederverwenden, keine zweite Settings-Infrastruktur bauen
- Zeile 79: - [ ] Settings-Parameter-/Sensitive-/Restart-Zähler testen
- Zeile 83: - [ ] Frequenzen <= 0 für aktive Layer fail-closed ablehnen
- Zeile 84: - [ ] Thresholds außerhalb `[0,1]` ablehnen
- Zeile 85: - [ ] Negative Horizon-/Window-Werte ablehnen
- Zeile 86: - [ ] Unbekannte `mode`, `catch_up_policy` und `parallel_mode` ablehnen
- Zeile 87: - [ ] `feedback_gain` auf dokumentierten Bereich begrenzen
- Zeile 88: - [ ] Effektiven Observer-Mode sichtbar melden, wenn Feedback deaktiviert oder Gain 0 ist
- Zeile 92: - [ ] Efference Copies, Predictions, Observed Effects und Attributions persistent im korrekten Scope speichern
- Zeile 93: - [ ] Action-/Loopback-Records mit Experiment-ID, Git SHA, Tick und Digests verknüpfen
- Zeile 94: - [ ] Layer Execution Timeline im Experimentmanifest bzw. DATA-Artefakt speichern
- Zeile 95: - [ ] Effektive Loopback-/Multirate-Konfiguration vollständig in Run-Metadaten persistieren
- Zeile 96: - [ ] Read-only Dashboard-Metriken für Loopback-Status, Pending Actions, letzte Attribution, Confidence und Prediction Error ergänzen
- Zeile 97: - [ ] Effektive FAST/MEDIUM/SLOW-Frequenzen und letzte Ausführungsticks anzeigen
- Zeile 98: - [ ] Keine synthetischen Dashboardwerte erzeugen, wenn Runtime nichts publiziert
- Zeile 102: - [ ] Eigene Aktion + erwarteter Effekt -> `SELF_CAUSED`
- Zeile 103: - [ ] Identischer Effekt ohne eigene Aktion -> `EXTERNAL_CAUSE`
- Zeile 104: - [ ] Eigene Aktion ohne Wirkung -> klar definierte `NO_EFFECT`/`UNCERTAIN`-Regel
- Zeile 105: - [ ] Eigene Aktion + externe Ursache -> `MIXED`
- Zeile 106: - [ ] Verzögerter Effekt innerhalb Window korrekt attribuieren
- Zeile 107: - [ ] Effekt außerhalb Window nicht selbst attribuieren
- Zeile 108: - [ ] Fehlende Beobachtung -> `UNCERTAIN`
- Zeile 109: - [ ] Loopback disabled -> Alpha.7-Baseline identisch
- Zeile 110: - [ ] Feedback Gain 0 -> keine Rückwirkung auf SNN-State
- Zeile 111: - [ ] Replay -> identische Attribution-Digests
- Zeile 112: - [ ] FAST=100 Hz deterministisch testen
- Zeile 113: - [ ] Alle neuen Settings im Scientific Settings Catalog testen
- Zeile 114: - [ ] Confirmatory Pending-Change-Regeln testen
- Zeile 115: - [ ] Ungültige Config fail-closed testen
- Zeile 121: - [ ] Forschungsfrage und Hypothesen preregistrieren
- Zeile 122: - [ ] Own-action / expected-effect Bedingung definieren
- Zeile 123: - [ ] External-identical-effect Bedingung definieren
- Zeile 124: - [ ] Blocked-own-effect Bedingung definieren
- Zeile 125: - [ ] Mixed-cause Bedingung definieren
- Zeile 126: - [ ] Delayed-observation Bedingung definieren
- Zeile 127: - [ ] Missing-observation Bedingung definieren
- Zeile 128: - [ ] Attribution Accuracy als primäre Metrik definieren
- Zeile 129: - [ ] False Self-Attribution und False External-Attribution definieren
- Zeile 130: - [ ] Uncertainty Calibration und Attribution Latency definieren
- Zeile 131: - [ ] Keine EVID erzeugen, bevor Clean Freeze, unabhängige Runs und Review abgeschlossen sind
- Zeile 135: - [ ] Single-rate Baseline definieren
- Zeile 136: - [ ] FAST 10 Hz Treatment definieren
- Zeile 137: - [ ] FAST 50 Hz Treatment definieren
- Zeile 138: - [ ] FAST 100 Hz Treatment definieren
- Zeile 139: - [ ] FAST 200 Hz Treatment definieren
- Zeile 140: - [ ] FAST 100 Hz ohne MEDIUM/SLOW definieren
- Zeile 141: - [ ] Default Multirate Stack definieren
- Zeile 142: - [ ] Attribution Latency, Task Success und Stability messen
- Zeile 143: - [ ] CPU/RAM/Storage-Kosten messen
- Zeile 144: - [ ] Deterministic Digest vergleichen
- Zeile 145: - [ ] Missed/Late Safety Signals messen
- Zeile 146: - [ ] Keine Frequenz vor experimenteller Evidenz als wissenschaftlich optimal bezeichnen
- Zeile 150: - [ ] Loopback-off reproduziert Alpha.7
- Zeile 151: - [ ] Neue Settings erscheinen im bestehenden Scientific Settings Workspace
- Zeile 152: - [ ] Keine neue parallele Settings-Infrastruktur
- Zeile 153: - [ ] Alle wissenschaftlichen Parameter sind provenance-gebunden
- Zeile 154: - [ ] Keine LLM-Schreibrechte auf kausale Klassifikation
- Zeile 155: - [ ] Alle Qualitätsgates grün
- Zeile 156: - [ ] `EXP-SELF-0001` und `EXP-RATE-0001` preregistriert
- Zeile 157: - [ ] Noch keine Aussage über Bewusstsein, subjektive Selbstreflexion oder biologische Gleichwertigkeit

### docs/08-roadmap/TODO_LEARNING_STUDIO.md (46 nicht abgehakt)

- Zeile 30: - [ ] `PreparedLearningPlan` im Experiment-Storage persistieren
- Zeile 31: - [ ] Proposal-Digest, Approval, AI-Provenienz, Quellen-Digests und effektive Settings im Manifest registrieren
- Zeile 32: - [ ] Plan-Status `draft -> proposed -> approved -> registered -> running -> evaluated -> archived` einführen
- Zeile 33: - [ ] Änderungen an einem approved/registered Plan nur über neue Revision zulassen
- Zeile 34: - [ ] Confirmatory Runs gegen nachträgliche Planänderungen sperren
- Zeile 38: - [ ] `/api/learning/preparation` als typisierte, nicht ausführende API ergänzen
- Zeile 39: - [ ] GET für aktuellen Draft/Plan und Status
- Zeile 40: - [ ] POST ausschließlich für Proposal-Erstellung und menschliche Approval-Metadaten
- Zeile 41: - [ ] Keine API-Funktion zum direkten Setzen von Gewichten, Spikes, Currents oder Rewards zulassen
- Zeile 42: - [ ] AI-Payload serverseitig erneut durch `LearningPreparationGuard` validieren; Frontend-Prompt allein ist keine Sicherheitsgrenze
- Zeile 43: - [ ] Scientific AI Firewall und LearningPreparationGuard gemeinsam testen
- Zeile 47: - [ ] `KnowledgeItem` ausschließlich über provenance-gebundene `LearningSourceRef` in Lernpläne aufnehmen
- Zeile 48: - [ ] Sensor-/Environment-Quellen ebenfalls als digestierbare Source References abbilden
- Zeile 49: - [ ] Train/Validation/Holdout-Leakage automatisiert prüfen
- Zeile 50: - [ ] Curriculum auf Aufgaben-/Environment-Ebene definieren, nicht als gewünschte Spikefolge
- Zeile 51: - [ ] Schwierigkeitssteigerung als kontrollierten Treatment-Faktor protokollieren
- Zeile 52: - [ ] KI darf Curriculum-Vorschläge erstellen; menschliche Freigabe und Protokollregistrierung bleiben erforderlich
- Zeile 56: - [ ] Vorbereitung und Ausführung strikt als zwei getrennte Services führen
- Zeile 57: - [ ] Execution nur aus `PreparedLearningPlan` + registriertem Workflow erlauben
- Zeile 58: - [ ] LearningEngine erhält weiterhin nur reale Spike-/Eligibility-/Reward-Ereignisse aus den vorhandenen Runtime-Grenzen
- Zeile 60: - [ ] Learning Studio explizit an den bestehenden `TaskOutcomeVerifier` anbinden, ohne einen alternativen Rewardpfad zu eröffnen
- Zeile 61: - [ ] LLM, Research Assistant und Language Organ von direkter Reward-Autorität ausschließen
- Zeile 62: - [ ] Reward-Provenienz je Episode persistieren
- Zeile 66: - [ ] Pre-Learning Task Baseline automatisch mit Plan-Digest verknüpfen
- Zeile 67: - [ ] optionale `NetworkImpulseProbe` vor Lernen als sekundäre Diagnose speichern
- Zeile 68: - [ ] optionale `TemporalStateFrame`-Referenzen vor Lernintervall speichern
- Zeile 69: - [ ] Post-Learning Task Evaluation unter identischen Bedingungen durchführen
- Zeile 70: - [ ] Post-Learning `NetworkResponseSignature` mit Pre-Probe vergleichen
- Zeile 71: - [ ] TemporalComparator für Drift/Discrepancy verwenden
- Zeile 72: - [ ] Änderungen an Impulsantwort oder Netzwerkzustand niemals allein als Lernerfolg klassifizieren
- Zeile 76: - [ ] Curriculum-Progression aus gemessener Aufgabenleistung ableiten
- Zeile 77: - [ ] Schwierigkeitsanpassung zunächst deterministisch, später als AI proposal-only Treatment vergleichen
- Zeile 78: - [ ] `curriculum_source = deterministic | human | ai_proposal` im Manifest erfassen
- Zeile 79: - [ ] Counterfactual Twin Runs mit identischem Zustand für unterschiedliche Curricula ermöglichen
- Zeile 80: - [ ] prüfen, ob AI-vorbereitete Curricula gegenüber deterministischen/humanen Baselines messbaren Vorteil bieten
- Zeile 84: - [ ] `EXP-LEARN-0001`: Baseline → Learning → identische Post-Evaluation preregistrieren
- Zeile 85: - [ ] mindestens Learning-On und Learning-Off Control verwenden
- Zeile 86: - [ ] Pre/Post-Taskleistung als primäre Metrik definieren
- Zeile 87: - [ ] Weight-/Impulse-/Temporal-Änderungen nur als sekundäre Mechanismusmetriken behandeln
- Zeile 88: - [ ] Holdout-Generalisation messen
- Zeile 89: - [ ] unabhängige Seeds und Replikation vor positivem Claim
- Zeile 93: - [ ] `EXP-CURR-0001`: Human vs deterministic vs AI-prepared curriculum vergleichen
- Zeile 94: - [ ] identische SNN-Ausgangszustände und Lernregeln verwenden
- Zeile 95: - [ ] AI darf nur Vorbereitungsplan beeinflussen, nicht Lernmechanismus oder Bewertung
- Zeile 96: - [ ] AIExposure und CausalTaint für den vorbereiteten Treatmentpfad registrieren
- Zeile 97: - [ ] prüfen, ob ein möglicher Vorteil aus besserer Aufgabenstruktur statt aus versteckter Information/Leakage stammt

### docs/08-roadmap/TODO_SELF_MODEL_THINKING.md (101 nicht abgehakt)

- Zeile 9: - [ ] Philosophische Research-Questions `RQ-PHIL-001` bis `RQ-PHIL-009` in die kanonische Research Registry übernehmen
- Zeile 10: - [ ] Claims `CLAIM-PHIL-*`, `CLAIM-THINK-*`, `CLAIM-META-*`, `CLAIM-REFL-*` und `CLAIM-CONSC-001` in den kanonischen Claim-Generator integrieren
- Zeile 11: - [ ] Scientific Integrity Gate ergänzen: funktionale Evidenz darf keinen automatischen `conscious`/`sentient`/`subjective_experience`-Claim erzeugen
- Zeile 12: - [ ] Dashboard klar zwischen `functional_self_model`, `functional_thinking_criteria` und `consciousness_claim=unsupported` unterscheiden
- Zeile 13: - [ ] Language Organ daran hindern, funktionale Zustände ohne Provenienz als subjektives Erleben zu formulieren
- Zeile 14: - [ ] Terminologie-Glossar mit operationalen Definitionen für Selbstmodell, Selbstreflexion, Denken, Metakognition und Bewusstsein pflegen
- Zeile 18: - [ ] `EfferenceCopy` als unveränderlichen Datentyp implementieren
- Zeile 19: - [ ] `EffectPrediction` mit Prediction-Horizon und Confidence implementieren
- Zeile 20: - [ ] `ObservedEffect` unabhängig vom Aktor-ACK erfassen
- Zeile 21: - [ ] `CausalAttribution` mit `SELF_CAUSED`, `EXTERNAL_CAUSE`, `MIXED`, `UNCERTAIN`, `NO_EFFECT` implementieren
- Zeile 22: - [ ] Eindeutige `command_id`/`action_id` über ActionRouter, Audit, Prediction und Observation führen
- Zeile 23: - [ ] Attribution niemals allein aus zeitlicher Korrelation ableiten; Sham- und External-Intervention-Kontrollen vorsehen
- Zeile 24: - [ ] Observer-only Modus als Default verwenden
- Zeile 25: - [ ] rekursives Feedback erst nach erfolgreicher Attribution-Ablation aktivieren
- Zeile 29: - [ ] `SelfModelState` mit versionierter Provenienz definieren
- Zeile 30: - [ ] Körperzugehörigkeit pro Sensor/Aktor als Konfidenz statt binärem Besitz modellieren
- Zeile 31: - [ ] `self_model_confidence`, `sensor_confidence`, `actuator_confidence` getrennt führen
- Zeile 32: - [ ] Restore des Self Models mit Netzwerk-/Memory-Restore koppeln, aber separat digestieren
- Zeile 33: - [ ] Aktorwechsel und Sensorverlust als explizite Self-Model-Ereignisse protokollieren
- Zeile 34: - [ ] Prüfen, ob ein neuer Aktor erst nach erlernter Vorhersagbarkeit als `EMBODIED` klassifiziert wird
- Zeile 35: - [ ] Entfernte Aktoren nicht sofort aus dem Modell löschen, sondern Verlust-/Decay-Dynamik untersuchen
- Zeile 39: - [ ] `MultirateScheduler` deterministisch implementieren
- Zeile 40: - [ ] FAST Default 100 Hz für Safety, kurzfristige Kausalität und Aktorfeedback
- Zeile 41: - [ ] MEDIUM Default 10 Hz für Drives, Body Schema und Self-Model-Updates
- Zeile 42: - [ ] SLOW Default 1 Hz für Trends, Langzeitintegration und World-Model-/Memory-Konsolidierung
- Zeile 43: - [ ] optional VERY_SLOW für Morphologie und Entwicklungsprozesse
- Zeile 44: - [ ] Layerfrequenzen als Scientific Settings exponieren
- Zeile 45: - [ ] sequentielle und parallelisierte Ausführung gegen identische Digests vergleichen
- Zeile 46: - [ ] physische Parallelisierung erst nach Gleichheitsnachweis freigeben
- Zeile 50: - [ ] Zustandstyp definieren, der nach Wegfall eines Sensorreizes fortbestehen kann
- Zeile 51: - [ ] Persistenzdauer, Decay und Interferenz messbar machen
- Zeile 52: - [ ] Stimulus-Abwesenheit explizit von Sensor-Ausfall unterscheiden
- Zeile 53: - [ ] prüfen, ob interner Zustand spätere Entscheidung kausal beeinflusst
- Zeile 54: - [ ] Nullkontrolle mit rein reaktivem Controller implementieren
- Zeile 55: - [ ] Memory-Ablation und Self-Model-Ablation als Standardkontrollen vorsehen
- Zeile 59: - [ ] WorldModelFrame mit State Prediction und Unsicherheit definieren
- Zeile 60: - [ ] eigene Handlungen als Interventionen statt nur als weitere Beobachtungen modellieren
- Zeile 61: - [ ] Vorhersagefehler nach selbst verursachten und externen Ereignissen getrennt messen
- Zeile 62: - [ ] World Model und Self Model logisch trennen und ihre Kopplung explizit machen
- Zeile 63: - [ ] interne Simulation darf keinen versteckten LLM-Prior als SNN-eigene Vorhersage ausgeben
- Zeile 67: - [ ] `CounterfactualFrame` für mindestens zwei alternative Zukunftszustände definieren
- Zeile 68: - [ ] Alternativen vor Aktorausführung erzeugen und digestieren
- Zeile 69: - [ ] Vergleichs-/Auswahlmechanismus ohne Language-Organ-Autorität implementieren
- Zeile 70: - [ ] Counterfactual-Manipulationsexperiment unterstützen
- Zeile 71: - [ ] prüfen, ob Manipulation einer intern erwarteten, aber noch nicht realen Folge die Wahl verändert
- Zeile 72: - [ ] Random-Future-Sham-Kontrolle implementieren
- Zeile 76: - [ ] `MetacognitionFrame` mit kalibrierbarer Vorhersagekonfidenz definieren
- Zeile 77: - [ ] Modell-Selbstvertrauen strikt von empirischer Kalibrierung trennen
- Zeile 78: - [ ] Calibration Error, Brier Score bzw. geeignete nichtsprachliche Kalibrierungsmetriken erfassen
- Zeile 79: - [ ] Unsicherheit als kausalen Faktor für Information Seeking testen
- Zeile 80: - [ ] gezielte Confidence-Intervention ermöglichen, ohne den zugrunde liegenden Sensorwert zu ändern
- Zeile 84: - [ ] `self_causal_attribution` in späteren SNN-/Self-Model-Input zurückführen
- Zeile 85: - [ ] rekursive Tiefe begrenzen und protokollieren
- Zeile 86: - [ ] `feedback_gain` wissenschaftlich sensitiv und standardmäßig 0 setzen
- Zeile 87: - [ ] Recursive-Feedback-On/Off-Ablation implementieren
- Zeile 88: - [ ] prüfen, ob nur der rekursive Rückweg und nicht zusätzliche Datenmenge den Effekt erklärt
- Zeile 89: - [ ] Oszillation bzw. selbstverstärkende Fehlattribution erkennen und begrenzen
- Zeile 93: - [ ] `EXP-SELF-0001`: Self-caused vs External Cause preregistrieren
- Zeile 94: - [ ] Bedingungen: echte Eigenaktion, Sham Action, externe identische Zustandsänderung, Mixed Cause
- Zeile 95: - [ ] Attribution Accuracy, Calibration und False-Self-Attribution messen
- Zeile 96: - [ ] mindestens 30 Seeds je Hauptbedingung
- Zeile 97: - [ ] `EXP-BODY-0002`: Sensor-/Aktor-Rekonfiguration preregistrieren
- Zeile 98: - [ ] `EXP-ID-0001`: Self-Model-Kontinuität über Restore untersuchen
- Zeile 102: - [ ] `EXP-RATE-0001`: FAST/MEDIUM/SLOW gegen Single-Rate-Control testen
- Zeile 103: - [ ] gleiche Inputs, Seeds, Lernparameter und Gesamt-Simulationszeit verwenden
- Zeile 104: - [ ] Stabilität, Reaktionslatenz, Lernwirkung und Reproduzierbarkeit vergleichen
- Zeile 105: - [ ] keine Leistungssteigerung allein wegen höherer Rechenmenge als kognitive Wirkung interpretieren
- Zeile 109: - [ ] `EXP-THINK-0001`: Stimulus Decoupling preregistrieren
- Zeile 110: - [ ] definierte reizfreie Intervalle mit vorheriger Aufgabe nutzen
- Zeile 111: - [ ] prüfen, ob intern persistenter Zustand spätere Wahl vorhersagt
- Zeile 112: - [ ] aktuellen Sensorframe, Memory und Self Model als getrennte Prädiktoren auswerten
- Zeile 113: - [ ] `EXP-THINK-0002`: Counterfactual Choice preregistrieren
- Zeile 114: - [ ] `EXP-THINK-0003`: gezielte Manipulation interner Zukunftsmodelle
- Zeile 115: - [ ] `EXP-THINK-0010`: Integrated Functional Thinking Battery erst nach Einzelvalidierung aller Komponenten
- Zeile 119: - [ ] `EXP-META-0001`: Confidence Calibration and Intervention
- Zeile 120: - [ ] `EXP-REFL-0001`: Recursive Feedback On/Off
- Zeile 121: - [ ] matched nonrecursive control mit gleicher Informationsmenge implementieren
- Zeile 122: - [ ] Generalisierung auf unbekannte Sensor-/Aktor-Kombinationen prüfen
- Zeile 128: - [ ] T1 interne Persistenz
- Zeile 129: - [ ] T2 Gegenwartsentkopplung
- Zeile 130: - [ ] T3 kontrafaktische Verarbeitung
- Zeile 131: - [ ] T4 Selbstkausalität
- Zeile 132: - [ ] T5 erinnerungsbasierte Revision
- Zeile 133: - [ ] T6 rekursive Metarepräsentation
- Zeile 134: - [ ] Generalisierung außerhalb der Trainingsbedingungen
- Zeile 135: - [ ] Ablationen zeigen, dass mehrere Komponenten notwendig sind
- Zeile 136: - [ ] LLM-off-Kontrolle zeigt, dass der Effekt nicht vom Language Organ stammt
- Zeile 137: - [ ] unabhängige Replikation
- Zeile 141: - [ ] Descartes' Cogito als philosophischen Bezug, nicht als technischen Bewusstseinstest behandeln
- Zeile 142: - [ ] Erste-Person-/Dritte-Person-Problem explizit in der Dissertation diskutieren
- Zeile 143: - [ ] funktionales Selbstmodell von phänomenalem Selbst unterscheiden
- Zeile 144: - [ ] personale Identität bei dynamischem/verteiltem Körper untersuchen
- Zeile 145: - [ ] Grenze zwischen Selbstschutz und erlebter Angst systematisch diskutieren
- Zeile 146: - [ ] epistemische Unsicherheit bei möglichem moralischem Status als eigene Folgearbeit definieren
- Zeile 147: - [ ] Autorenschaft und Verantwortung neu bewerten, falls das System intern Alternativen erzeugt und eigene Modellrevisionen vornimmt
- Zeile 151: - [ ] Langzeitläufe über Wochen/Monate mit stabiler Identitäts- und Memory-Provenienz vorbereiten
- Zeile 152: - [ ] verteiltes Embodiment über mehrere Rechner und räumlich getrennte Aktoren untersuchen
- Zeile 153: - [ ] Robotik, Druckdienste und virtuelle Aktoren über denselben Body-Schema-Vertrag integrieren
- Zeile 154: - [ ] Entwicklungsphasen und Struktur-/Synapsenalter als mögliche Zeitdimension des Selbstmodells untersuchen
- Zeile 155: - [ ] interdisziplinäres Protokoll für Philosophie des Geistes, Kognitionswissenschaft und KI-Ethik erstellen
- Zeile 156: - [ ] Bewusstseinsfragen nur als separate Theorie-/Interpretationsschicht führen; keine automatische Claim-Eskalation

### research/experiments/SAFETY_EXPERIMENT_BACKLOG.md (0 nicht abgehakt)


### research/experiments/STAGES_8_10_EXPERIMENT_BACKLOG.md (0 nicht abgehakt)


### research/reports/pan-comparison-proposal-20270101/MHRN-PAN-Versuchsreihe-TODO-Entwurf.md (26 nicht abgehakt)

- Zeile 6: - [ ] 12.096-Zellen-Matrix fachlich und auf exakten Research-Quellstand prüfen; alle nicht implementierten und aliasgleichen Fälle sichtbar lassen.
- Zeile 7: - [ ] Native Izhikevich-/LIF-Verträge und Playground-Profile getrennt führen; RS/Sensory/Motor als parameteridentische Rollen; FS-Label nicht mit kanonischer inhibitorischer Synapse verwechseln.
- Zeile 8: - [ ] Core-Lernfunktionen STDP, Eligibility und Reward mit ausgeschaltetem Lernen, Sham und nativer teacher-/reward-freier Probe; native AND/OR/XOR, Assoziation, Überlappung als separate präregistrierte Aufgaben planen.
- Zeile 9: - [ ] PAN-Off-Adapter für gleiche PAN-AdEx-Membranparameter/Bias, PAN-Zustands-Off/zero-Feedback/closed-live/yoked replay klar trennen; Dosis und zeitlicher Verlauf des Feedbacks messen.
- Zeile 10: - [ ] Exakte Yoked-Replay-Aufzeichnung/Wiedergabe pro Tick/Neuron mit Input-/Spender-/Empfänger-Hash, zusätzlicher externer Aktions-/Reward-Kontrollpfad, kein Ziel-/Policy-Leak.
- Zeile 11: - [ ] CPU-PAN-Semantik (RQ-PAN-SEM-001) einfrieren, D2/D3c-Verträge und physische RTX3060-FE3-Quittung fachlich prüfen; keine automatische Wave5B-Freigabe.
- Zeile 12: - [ ] CUDA-Membran-Hybrid, CUDA-PAN-Hybrid und kanonischen CUDA-Replay getrennt bezeichnen; GPU-Plastizität Alignment-Draft schließen, vollständige Reward-/Trace-/State-/Restore-Parität und Grenzfälle.
- Zeile 13: - [ ] Nicht implementierte CUDA-Neuronenprofile nur nach validierter Portierung integrieren; keine stille CPU-Substitution.
- Zeile 14: - [ ] Festes Seed-/Input-/Topology-/Config-/Source-Schema, Kollisionsaudit gegen lokale Archivdaten, Ressourcen-/Idle-/Gate-Receipts, exklusive neue Run-IDs. Keine Wiederholung ohne neue dokumentierte Freigabe.
- Zeile 16: - [ ] A0: 14 Playground und 9 native Profil-Labels, 4 Stimuli und 6 Seeds, bedingte 3 GPU-Membranprofile; numerische Konformität, tatsächliche Spike-/Reset-/Zeitordnung; Modelle/Parameter nach Quelle ausweisen.
- Zeile 17: - [ ] A1: 9 Core-Profile × 4 Lernbedingungen × 2 Homeostasebedingungen × 12 Seeds je Lern-Task, echte native Gewichtsänderungen und Ausgabe; Reizschwellen/Spontanaktivität gesondert untersuchen.
- Zeile 18: - [ ] B0: 2.952 CPU-Zellen × 2 Screening-Seeds, 64 Neuronen/256 Kanten/512 Ticks; tatsächliche Funktionsaktivierung und Alias-Kontrollen.
- Zeile 19: - [ ] B1: alle nach Semantikprüfung freigegebenen CPU-Zellen × gemeinsame 12 Seeds; negative, stille, mehrfache und falsche Ausgaben erhalten.
- Zeile 20: - [ ] C: 720 bedingt mögliche GPU-Zellen mit gleichen CPU-Partnern erst nach Parität; 2 Screening-Seeds, dann 12 gepaarte Seeds; CPU-/VRAM-/Host-RSS-/Laufzeit-Messung mit tatsächlichen Komponenten.
- Zeile 21: - [ ] E: 1.296 Yoked- und 216 PAN-Off-Zellen nach geprüften Adaptern hinzufügen; restliche 6.912 nicht unterstützte Backendfälle ausdrücklich blockiert erhalten und Portierung separat planen.
- Zeile 22: - [ ] Topologie, PAN-Feedbackparameter, Growth/Health/Apoptose, EVENT_ONLY/TICK_ONLY/HYBRID und gemischte Neuronen in getrennten matched Blöcken erweitern; explizite Extrem-/Null-/Perturbationsversuche.
- Zeile 24: - [ ] UCI-HAR-Rohdaten, SHD, DANDI 001351/000021: Lizenz/Version/Asset-SHA und exakte Probanden-/Session-Splits prüfen, keine Datenleckage, keine persönlichen Identitätsdaten.
- Zeile 25: - [ ] Physikalisch dokumentierte Encoder/Decoder und Datenadapter; Realdaten-Holdout ohne Reward/Lehrer/Policy-Bias und getrennt von technischen Fixture-Läufen.
- Zeile 26: - [ ] D0: feste kleine reale Trainings-/Validation-/Holdout-Kohorten auf allen kompatiblen Konfigurationen mit 2 Seeds; echte native Funktion oder negativer Befund, keine automatische Klassifizierung über externes Modell als Ersatz.
- Zeile 27: - [ ] D1: nach Pilot und Freigabe vollständige gepaarte Datensatz-Reihe mit 12 neuen Seeds je kompatibler Zelle; später volle Datenkollektion, starke externe Referenzen.
- Zeile 28: - [ ] Patch-clamp f-I-/Rheobase-/ISI-/Spannung-/Spike-Modelle an Trainingstieren kalibrieren, unabhängige Holdout-Tiere; Neuropixels nur begrenzte Teilmenge, keine biologische Kausalitätsbehauptung.
- Zeile 29: - [ ] Referenzbenchmarks (Brian2/gerecht vergleichbares SNN, einfache RB-/Logistik-/Mehrheits-/Random-Baseline), gleiche Input-/Output-/Trainingsbudgets. Keine „besser“ ohne gemessenen Effekt.
- Zeile 31: - [ ] Katalog: nominale Matrixgröße, technisch wählbar, Adapter fehlt, nicht unterstützt, ausgeführt/ungelaufen, valide negativ/positiv, Review offen, unabhängige Replikation — getrennt zählen.
- Zeile 32: - [ ] Pro Modell/Mechanismus/Feedback/Backend: gemessene Vor-/Nachteile, Rohdaten-/Manifestlinks, Scope, Ressourcendaten, Fehlerfälle und fachliches Review; filterbarer Vergleich im Experimentlabor, keine Vermischung mit Live-Playground.
- Zeile 33: - [ ] Geplante Hypothesenfamilien und Mehrfachvergleich, Konfidenz-/Effektgrößen, heldout Bestätigung; Review jeder Versuchsgruppe unabhängig von Ergebnisrichtung, keine automatische EVID-Promotion.
- Zeile 34: - [ ] Erst reviewed, reproduzierbare sauber abgegrenzte positive/negative Befunde und Daten-/Lizenzfreigabe in Research/Manuskript. Externe wissenschaftliche Replikation gesondert.

**Originale nicht abgehakte Quellpositionen: 375.** Verbindliche Backlogs bleiben in den verlinkten Originaldateien; keine doppelte Summierung.
