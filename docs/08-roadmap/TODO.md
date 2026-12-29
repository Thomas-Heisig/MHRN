# Alpha.3 - wissenschaftlicher Abgleich, 2026-09-13

- [x] Die registrierte maschinelle Kampagne ausfuehren und alle Receipts/Negativbefunde bewahren.
- [x] Vollstaendige Publikationsfassung 1.5 und eigenstaendige Forschungsarbeit erzeugen.
- [x] Ausfuehrung, Grenzaudit und EVID-Freigabe getrennt dokumentieren.
- [x] Offene wissenschaftliche Human Reviews bearbeiten: `EXP-GEN-0041`
  und `EXP-S6-SEM-CL-003`. Beide Reviews sind als
  `accepted_as_interpretation` archiviert; eine automatische EVID-Promotion
  bleibt deaktiviert.
- [ ] Direkte Messvertraege fuer die ausgewiesenen Grenzfragen und gekoppelte Kognitions-/Langzeitplastizitaetspruefungen vervollstaendigen.
- [x] Unabhaengige Replikation vorbereiten und konkrete, scoped EVID-Freigaben
  einholen. Der öffentliche Replikationsaufruf und das Issue-Template sind
  vorhanden; kanonische Freigaben sind unter `EVID-2026-18`,
  `EVID-2026-19` und `EVID-2026-20` dokumentiert. Eine genuinely external
  Replikation bleibt als eigener, nicht erfüllter Nachweis offen und darf nicht
  aus internen Promotion-Replikationen abgeleitet werden.

## 2026-09-19 Experiment archive follow-up

- [x] Einzelarchivierung idempotent machen.
- [x] Metadata-only Archivierung und Wiederherstellung für Experimentreihen ergänzen.
- [x] Kanonische Experiment- und Workflow-Artefakte unverändert am Platz lassen.
- [x] Teilweise archivierte Reihen im Archiv mit ihrem Kinderstatus ausweisen.
- [x] Archivfrontend standardmäßig ausblenden und Reihen/Einzelexperimente gemeinsam durchsuchen.

## 2026-09-19 Public identity linking

- [x] Public ORCID authorship link in project, citation and provenance metadata.
- [x] Keep private ORCID contact data out of the repository.
- [x] Add GitHub-to-Zenodo release metadata with the public ORCID creator link.
- [x] Add the verified Zenodo Alpha.6 record URL, version DOI and concept DOI:<https://zenodo.org/records/22860683>, `10.5281/zenodo.22860683`,`10.5281/zenodo.22860682`. Alpha.7 and publication 1.8 remain separate.
- [x] Link the public OSF project as a research/provenance resource.

## 2026-09-20 Seed DATA documentation

- [x] Record seed construction and derived DATA fields in a canonical research specification.
- [x] Link seed provenance documentation from README, Current Scientific State and the integrity gate.
- [x] Distinguish paired deterministic repetitions from independent biological samples.

## 2026-09-20 Experiment status overview

- [x] Show technical run counts and WhatsApp-like status markers in the RQ overview.
- [x] Show per-experiment execution status without implying scientific evidence.

## 2026-09-20 Hugging Face namespace

- [x] Update the GitHub Actions username secret to `ThomasHeisig`.
- [x] Rerun the Hugging Face publication after the current LFS rate limit clears. GitHub Actions run [37201795384](https://github.com/Thomas-Heisig/MHRN/actions/runs/37201795384) succeeded on `main` at `963d68d523b38096619e41743c8c4b5b2ac1d42c`; the workflow's publication step completed for the model, Space, and research-data mirrors.

## 2026-09-26 External Review Deployment

- [x] GitHub-Pages export-only deployment documented.
- [x] Isolated Hugging Face Docker deployment prepared.
- [x] Sanitized aggregate export implemented and tested.
- [ ] Configure and independently review the real public domain, storage, TLS, backups and legal study settings.
- [x] Provision GitHub Pages in workflow-only mode at <https://thomas-heisig.github.io/MHRN/>; GitHub reports HTTPS enforced and workflow run [37202191034](https://github.com/Thomas-Heisig/MHRN/actions/runs/37202191034) published the static artifact.
- [x] Publish the relative-path asset fix from canonical `main` and repeat the live smoke test. Review-portal run `37214631300` deployed `main@4a105137`; root, `/MHRN/review.css`, `/MHRN/app.js` and `/MHRN/admin.html` return HTTP 200.
- Audit 2026-10-04: Pages is export-only and has no central response storage. The private study config is absent; the example remains disabled with legal/contact placeholders, and the Compose volume is not a backup plan. Online collection, backup/restore, custom-domain DNS/TLS and study-specific legal/ethics review remain unconfigured. Keep collection disabled.
- [x] Make experiment cards open a complete detail dialog with form prefill.

## 2026-09-20 Publication navigation

- [x] Move Open Science portals into a dedicated publication sub-tab.
- [x] Keep the publication reader focused on manuscript content and attachments.
- [x] Make „Einfach erklärt“ the first publication tab and keep the manuscript as a separate tab.

Aeltere offene Zaehler unten sind zeitgebundene Bestandsaufnahmen; der aktuelle Registerabgleich steht in research/generated/EXPERIMENT_COVERAGE_ALPHA3.json.

## Naming update — 2026-09-08

MHRN / Multi-Scale Homeostatic Recurrence Network. Publication: Recursive Epistemics / Rekursive Epistemik. [Migration and compatibility](../../NAMING.md). Historical scientific artifacts remain unchanged.

## MHRN Current TODO

## 2026-10-17 Alpha.8 Release

- [x] Restore green `develop` CI and merge integration PR #282 at `343d1634`.
- [x] Prepare `release/v0.6.0-alpha.8` with version `0.6.0a8`, release notesand release records.
- [x] Merge release PR #283 to `main` (`466ae6e8`), verify post-merge CI run`39035891664`, tag the exact source freeze and publish the GitHub pre-release.
- [x] Verify Zenodo record `23437187` / DOI `10.5281/zenodo.23437187` and record the publication state.

## 2026-10-17 Manuscript-review follow-up

- [x] Reproduce the documented determinism finding from a clean, exact source
  tree; record the commit, environment, command and result artifacts.
  Completed 2026-10-24 on `556dd5e0`: 36 runs / 18 identical replica pairs;
  [source-bound reproduction](../../research/reviews/DETERMINISM_REPRODUCTION_20261024/README.md).
- [ ] Before executing `OBJ-MEM-COMPRESSION-001`, freeze the complete 10%
  budget accounting, matched-budget baselines, acceptable performance loss
  and the decision rule for retaining or de-centering SemanticMemory.
  R1 design completed 2026-10-24; full freeze remains blocked on executable
  accounting and scientific approval: [review-ready protocol](../../research/preregistrations/PREREG-MEM-COMPRESSION-R1.md).
- [x] Complete `H-EMB-001-B` with a controlled closed-loop/yoked comparison
  whose disturbance and control logic test the claimed causal difference.
  Completed exploratory V4: 120 runs, 20 paired seeds;
  [report and limits](../../research/experiments/EXP-EMB001B-UNSEEN-V4-20261024/report.md).
  Human scientific review/EVID promotion remain pending.
- [x] For the planned 5D ablation, freeze matched neuron/edge budgets,
  topology, training and hyperparameter-search effort, resource limits and
  primary outcome before execution.
  [R2 design freeze](../../research/preregistrations/PREREG-5D-MATCHED-R2.md)
  completed 2026-10-24; executable-runner freeze/authorization remain pending.
- [ ] Complete an independent prior-art review of the research-provenance,
  preregistration, executable-publication and reflexive-methodology claims;
  state the limits of any novelty claim.
  [Source-based review prepared](../../research/reviews/PRIOR_ART_REVIEW_20261024.md);
  independence requirement remains open until external assessment.
- [x] Explain the criteria, weighting, mandatory gates and limits of published
  scientific-maturity percentages; do not present them as probabilities.
  [Method and arithmetic correction](../05-quality/SCIENTIFIC_MATURITY_METHOD.md),
  2026-10-24; no evidence-status promotion.

## 2026-10-04 Develop synchronization and CI

- [x] Released `main@4a105137` into `develop` by merge commit `97fa42db`;preserve the four develop-only commits without rewriting history.
- [x] Reduce duplicate full-suite CI lanes to Python 3.13 while preserving thseparate security, type, contract, browser, build and Docker gates. Package metadata remains `requires-python >=3.11`, so 3.11/3.12 are no longer exercised in the CI matrix.
- [x] Publish the Pages asset-path fix from `main` with review-portal run`37214631300`; the live root, `review.css`, `app.js` and `admin.html` return HTTP 200. The portal remains static/export-only.
- [x] Restore the develop lint gate by formatting the Stage-4 integrationhelper and correcting the stale stability-helper name in the benchmark test; focused tests pass without runtime behavior changes.

## 2026-10-02 CUDA-/Parity-UI-Provenienz

- [x] Laufstatus für CUDA-Smoke, RNG, rekurrente Parität, Plastizität,
Builder-D3, Cue-Kontrollen und Transfer sichtbar machen.
- [x] Start/Endzeit, Laufzeit und servergemeldeten HEAD je Request anzeigen;
fehlende Hardware-Identität und fehlgeschlagene Persistenz bleiben explizit.
- [x] CUDA-1.3, CUDA-1.4 und CUDA-1.5 in Ergebnisflächen trennen und auf die
vorhandene Wave-/FE-3-/Hardware-/PAN-Governance-Übersicht verweisen.
- [x] CUDA-/Parity-, Cue-Control- und Transfer-Läufe als atomare JSON-Receipts
unter dem gitignorierten `artifacts/cuda_diagnostics/` speichern; Start/Ende,
Outcome, Request-Hash, HEAD, Source-Working-Tree-Digest samt Scope, geänderte
Sourcepfade und ein SHA-256-Prüfhash werden aufgezeichnet. Ein ID-validierter
GET-Link ist im Run-Status verfügbar, auch bei fehlgeschlagenen Runs.
- [x] Hardware soweit verfügbar exakt zuordnen (GPU-Modell, PCI-Bus-ID,
Treiber und gehashte UUID); nicht auflösbare Identität wird als unavailable
markiert und nie als Hardware-Akzeptanz gewertet.
- [ ] Echten Fortschritt und Abbruch nur dann anbieten, wenn die Backendläufe
dafür sichere Checkpoints/Abbruchsemantik bereitstellen.
- Audit 2026-10-04: Die CUDA-Rekurrenz startet den gesamten Tick-Horizont als
einen kooperativen Kernel und synchronisiert erst danach; Builder-, Cue- und
Transferdiagnosen rufen blockierende Läufe ohne Cancel-Token oder Resume-
Checkpoint auf. Die UI zeigt nur Request-Zustand/Laufzeit, keinen Prozent-
Fortschritt oder Abbruch. Nicht anbieten, bis Backend-Grenzen und Cleanup-
Tests sichere Unterbrechung belegen.

## 2026-09-27 Alpha.7 Release

- [x] Stage-0- und Stage-1-Maturity mit dem kanonischen Scientific-State abgleichen.
- [x] `EVID-2026-18/19/20` und ihre Claim-Grenzen in der Release-Dokumentation berücksichtigen.
- [x] Brian2-R2-Referenzpfad, CeCILL-2.1-Hinweis und Fachzitat dokumentieren.
- [x] PAN/Closed-Loop/Live-Monitor und CUDA/PTX-Preflight als Playground-only abgrenzen.
- [x] README, Changelog, Roadmap und `releases/current.json` auf Alpha.7 synchronisieren.
- [x] Integrations-PR #269 auf `main` zusammenführen (Commit `4a6eb988`); Stage-3-Benchmark und Publikationssynthese sind integriert, ohne wissenschaftliche Statuspromotion.
- [x] Release-PR #270 `release/v0.6.0-alpha.7 -> main` mit allen erforderlichen Checks grün zusammenführen.
- [x] Post-Merge-CI für Source-Freeze `8a0bb09530751df40da1ffa30f9ee1640c5370a7` vollständig grün abschließen (Run #37210840569).
- [x] Tag `v0.6.0-alpha.7` und GitHub-Pre-Release am exakten Source-Freeze veröffentlichen.
- [x] Zenodo-Archiv/DOI `10.5281/zenodo.23138847` öffentlich verifizieren und Hugging-Face-Sync am Release-Commit bestätigen.
- [ ] OSF/ORCID und institutionelle Empfänger nur über konfigurierte bzw. autorisierte Aktualisierungswege informieren; derzeit ist kein institutioneller Endpoint registriert.
- [x] Veralteten Remote-Branch `playground` nach bestätigter vollständiger Integration löschen; der Remote-Ref war bereits gelöscht und die lokale Tracking-Referenz wurde am 2026-10-01 gepruned.

## 2026-09-29 Post-hoc Experimentauswertung

- [x] Nacherfassung von Antworten und wissenschaftlichen Auswertungen je
Experiment ergänzen.
- [x] Beobachtungen, Limitationen und nächste wissenschaftliche Schritte
dokumentierbar machen.
- [x] Markdown-/JSON-Artefakte im Experimentmanifest verknüpfen.
- [x] Auswertung direkt im zentralen File Viewer öffnen.
- [x] Interpretation von Human Review und EVID getrennt halten.
- [x] Ausführbare und nur dokumentierte Playground-Bausteine unterscheiden.
- [x] Inkompatible experimentelle Topologien in der Auswahl deaktivieren.

## 2026-09-27 Release-Statusmarker

- [x] Fehlende Bausteinbeschreibungen im Playground-Katalog ergänzen.
- [x] Ausführliche Hover- und Popup-Erklärungen für Katalogeinträge anbieten.
- [x] Bausteine an den globalen EN/DE-Sprachselector anbinden.
- [x] Repo- und Playground-Komponenten im Bausteine-Tab sichtbar machen.
- [x] Hochauflösende Live-Zoomansichten ohne unscharfe Momentaufnahmen ergänzen.
- [x] Live-Aktualisierung und Session-Steuerung im vergrößerten View anbieten.
- [x] Skalierbare Live-Update-Faktoren und komprimierte Topologie-Payloads
ergänzen, ohne überlappende Ausführungen zu erzeugen.

- [x] Statusmarker in den Release-Ansichten für Entwicklung und Wissenschaft
ergänzen, ohne die kanonischen Statusbezeichnungen zu ändern.
- [x] Browserabdeckung für `met`, `partial` und die Entwicklungsdetailmarker
ergänzen.
- [x] Wissenschaftliche Kriterienkarten vereinheitlichen und Datei-Quellen
direkt im Popup-File-Viewer öffnen.
- [x] Claims, EVID, Experimente und Hypothesen je wissenschaftlicher Stufe
direkt zugänglich machen.
- [x] Lange wissenschaftliche Stufennamen ohne Kartenüberlauf darstellen.
- [x] Playground-Topologie, Erregbarkeit, Startgewicht und Lernparameter auf
den aktualisierten Referenzstand setzen.
- [x] Playground-Oberfläche mit klarer Kartenhierarchie und responsivem Raster
überarbeiten.
- [x] Izhikevich- und PAN-Presets mit lokaler Speicherung im Builder ergänzen.
- [x] Presetkatalog A–G inklusive Gewichts-Stabilisierung und Sanity-Checks
als auswählbare Playground-Konfigurationen ergänzen.
- [x] Interaktives Live-Monitor-Popup für PAN-Session und Auto-Start ergänzen.
- [x] Posture-Score, Reward-Trigger, getrennte Kanäle und Sandbox-Episodenreset
als opt-in Playground-Funktion ergänzen.
- [x] Temporäre Live-Sessions gesammelt löschbar machen.
- [x] Eigenen Release-Tab für die wissenschaftliche Gesamtarbeit mit elf Teilen
und File-Viewer-Zugriff ergänzen.
- [x] Prozent- und `met`/`partial`/`open`-Status je Manuskriptteil darstellen.
- [x] Gesamtarbeits-Tab strukturell an Scientific Maturity angleichen.
- [x] Root-Referenz `INDEPENDENT_REPLICATION.md` sicher im File Viewer öffnen.

## 2026-09-16 Release navigation

- [x] Expose Entwicklung and Wissenschaft as separate Release routes.
- [x] Add browser coverage for opening the scientific maturity timeline.

## 2026-09-16 Gateway experiment reporting

- [x] Explain Gateway conditions and the Plastic preregistration guard in the frontend.
- [x] Generate JSON state and Markdown report artifacts for Gateway activations.
- [x] Preserve the boundary that Gateway activity and reports are not scientific evidence.
- [x] Resolve public Plastic `protocol_id` values against the operational
registry; reject unknown and `boundary_audit` protocols before activation.
- [ ] Add a registered frozen functional Plastic protocol and independent
multi-seed runner with frozen input frames, executable stop rules and bound
outcomes. Keep single-seed Plastic activation disabled until that runner exists.
- Audit 2026-10-04: `RQ-GW-001` through `RQ-GW-007` are still only
`boundary_audit` protocols; their three-seed audit reexecutions are not
Plastic DATA. The public route now performs registry lookup and fails closed
for unknown/audit IDs. No functional Plastic runner, frozen input-frame
sequence or stop-rule execution contract exists yet. Do not count audit seeds
as independent Plastic execution; no DATA/EVID is promoted.

## 2026-09-16 Experiment archive results viewer

- [x] Add result-viewing buttons (Report, Summary, Statistics, Raw Data) on every experiment library item — active and archived.
- [x] Open past experiment artifacts in the file viewer via the existing `_openArtifact` pipeline.
- [x] Install popup artifact-switch buttons in the file viewer header for past experiments.
- [x] Expand the experiment detail view to group available artifacts, explicit human-review state and provenance digests in one panel.

## 2026-09-14 Stage 4 specialized neural areas

- [x] Add explicit audio, vision and digital specialized-area contracts with distinct adapter and plasticity rules.
- [x] Add an aggregated 100k-neuron / 10M-synapse lower-bound topology contract without pretending full dynamic execution.
- [x] Connect the existing E01-E05 MSBA runner/data programme to the Stage-4 engineering verification.
- [x] Publish Stage-4 area state through the Neural Symbiosis API and both integrated/public frontend surfaces.
- [x] Add deterministic Stage-4 tests and generated engineering verification.
- [ ] Scientific EVID promotion, independent review and dynamically materialized large-scale multimodal benchmarks remain separate research work.

**Canonical TODO for `main`**  
**Baseline:** `mhrn-core 0.6.0a8`
**Updated:** 2026-09-13
**Current release-blocking backlog:** **0**

## 2026-09-13 Stage 2 / Stage 3 development boundary

- [x] Close the scoped Stage-2 recurrent-SNN engineering contract with long-run,
  deterministic replay and restore verification.
- [x] Add a Stage-3 contract joining STDP, three-factor learning, homeostasis,
  structural plasticity and checkpointed adaptive state.
- [x] Add deterministic learning-on/off/sham controls and a generated
  verification artifact without automatic EVID promotion.
- [ ] Close R2 productive-learning evidence with preregistered independent
  runs, held-out evaluation and human evidence review.
- Audit 2026-10-04: `PREREG-GEN-001` is frozen/confirmatory and requires at
least 20 independent seeds, but `run_generalization` reports zero executed
validation and holdout episodes; declared partition counts are not executed
evaluation. Existing `EXP-STDP-0002` is a dirty, exploratory three-seed run
for `RQ-STDP-001`, not a substitute for `RQ-GEN-001`, and has no human review
or review request. Do not launch/promote this path until holdout execution is
protocol-faithful and auditable; human review remains a separate required gate.
- [ ] Benchmark plastic-network stability/throughput at the declared Stage-3
  target scale separately from the mechanism contract.
- Audit 2026-10-04: the 100k-neuron/10M-synapse profile estimates 20,889,600,000
bytes (about 19.45 GiB), above the benchmark's default 2 GiB budget. The
current host reports 31.2 GiB total but only 3.6 GiB free; do not override
preflight or run this allocation here. Keep the upper point open for a
memory-appropriate host.
- [x] Add a separate deterministic plastic-network benchmark with a preflight
memory estimate, real LearningEngine hooks, reward updates, weight-bound
snapshots, throughput and workload/hardware provenance.
- [x] Execute the 10k-neuron/100k-synapse lower bound (100 epochs) and
100k-neuron/1M-synapse point (20 epochs); both remained finite and within
configured weight bounds. The lower-bound run reached the minimum weight on
100% of synapses by epoch 100, an explicit saturation finding.
- [x] Add asymmetric-STDP, symmetric-STDP and learning-off profiles plus
deterministic heterogeneous cohorts; distinguish numeric bounds, active
weghts, ongoing spikes and workload-dependent weight diversity.
- [x] Re-run matched 10k/100k profiles for 100 epochs. Asymmetric STDP ended
with 56.25% at the lower bound and 43.75% active; symmetric STDP ended with
43.75% at the lower bound and 18.75% at the upper bound; learning-off kept
all weights at 0.05. The earlier uniform-input run's all-zero result is kept
as a separate symmetry/saturation diagnostic, not generalized to all inputs.
- Audit: `a_minus > a_plus` is consistent with the 12.5-point increase in
lower-bound occupancy versus symmetric STDP, but symmetric STDP also saturates
18.75% of weights at the upper bound. The current profile does not isolate a
sole cause or identify a universally stable parameterization.
- [x] Re-run heterogeneous asymmetric STDP at 100k/1M for 20 epochs; all
weights remained finite/in bounds, 50% were active, and the estimated visit
rate was about 195k/s. These remain single-seed engineering observations.
- [x] Make functional stability fail when no active synapses remain, even if
numeric bound checks pass; report variance and saturation separately.
- [x] Re-run the uniform asymmetric 10k/100k profile with the V2 functional
gate: all weights reach zero, so `numeric_stability_passed=true` but
`functional_activity_passed=false` and
`stability_invariants_passed=false`. The old collapse is now directly
reproduced and correctly rejected as functional stability.
- [x] Make `seed` permute target-node order reproducibly and bind each receipt
to both benchmark-source SHA-256 and topology SHA-256.
- [x] Run a three-seed (42, 43, 44), three-mode, 20-epoch engineering sweep at
10k/100k. Every run passed functional checks; asymmetric active fraction was
50%, symmetric 62.5%, and learning-off 100%. This is seed/topology sensitivity,
not biological replication or inferential evidence.
- [x] Add verified literature and explicit framework-comparability limits in
[Related Work](../../research/RELATED_WORK.md) and the Stage-3 contract.
- [ ] Execute the 100k-neuron/10M-synapse upper point on a memory-appropriate
host. Its preflight estimate is about 19.45 GiB; it was not attempted on this
machine. These deterministic engineering profiles do not establish general
stability or scientific evidence.

## 2026-09-13 Alpha.2 timeline and frontier reconciliation

- [x] Keep the canonical development version at `0.6.0a2` / `0.6.0-alpha.2` and derive active profile runtime defaults from `src.version`.
- [x] Reconcile Stage 6 with bounded working/episodic memory, one-step transition prediction and the executed exploratory cognition controls; semantic memory and canonical coupled-state restore remain open.
- [x] Reconcile Stage 7 with versioned Wesen identity, snapshot binding and the operational Behavior Profile while keeping causal self-attribution and a genuine self-model unimplemented.
- [x] Bind Stages 8-10 to merged theory, literature, experiment backlog and frontend placeholder contracts without raising their `planned`/0 % implementation maturity.
- [x] Keep historical experiment manifests immutable; recorded `0.6.0a1` provenance is not rewritten after the Alpha.2 advance.

## 2026-09-12 Scientific metrics workbench

- [x] Add `GET /api/science/metrics` with bounded live spike-window,
topology, criticality, learning, homeostasis, statistics and provenance
groups.
- [x] Expose ISI, CV(ISI), Fano factor, Victor-Purpura, van Rossum,
Avalanche/Branching, degree/fan-in/fan-out and 5D synapse-distance metrics
when the retained telemetry window supports them.
- [x] Add Research UI panels for measured values, explicit `UNKNOWN` states,
falsification annotations, baseline comparison and drill-down controls.
- [x] Keep Lyapunov, UMAP/latent dynamics, null/surrogate statistics,
confidence intervals, effect sizes, power and causal information flow
`UNKNOWN` until a validated experiment data contract exists.
- [x] Rebuild the Research scientific surface as a twelve-layer workbench:
Observatory, Spike trains, Topology/5D, Criticality, Learning,
Energy/Homeostasis, Statistics, Causality, Embodiment, Provenance,
Benchmarks and Falsification.
- [x] Wire the Observatory directly into the primary dashboard lifecycle and
version the frontend assets so stale browser bundles cannot hide the new UI.

## 2026-09-12 Research workspace sub-tabs

- [x] Group Research into Experiments, Files and Registry tabs.
- [x] Keep the experiment runner and quick-access lanes in Experiments.
- [x] Mount research documents and reports in the Registry tab.
- [x] Add browser coverage for Research sub-tab switching.

## 2026-09-12 Sidebar navigation fix and dashboard cleanup

- [x] Link sidebar menu 07 to the runtime Parameter Inspector and keep it
active while the inspector is open.
- [x] Remove all redundant dashboard elements: experience-status-cluster,
âŒ˜K button, header-context span, workspace headers, utility bars, ribbons,
welcome panel, overview-command-bar, overview-actions, overview-status-rail.
- [x] Fix sidebar navigation: `nav` click handler was matching
`data-primary-area` on `document.body` via `closest()`, causing all
sidebar global-workspace button clicks to reset to overview.
- [x] Verify all 8 sidebar links navigate to correct destinations.

## 2026-09-11 Full backend API integration into frontend

- [x] Audit all 130 backend API routes and identify 25 endpoints not yet used
in the frontend.
- [x] Create 7 new ES-module panels covering all 25 missing endpoints:
cognition, gateway-monitor, docs-browser, research-docs, ai-report-tools,
learning-prep, structural-inspector, system-info.
- [x] Wire all new modules into `index.js` `init()` and add shared CSS layout
rules in `shell.css`.
- [x] Verify all relevant dashboard shell tests pass (7/7; 2 pre-existing
failures from commit 9ef87300 remain unrelated).

## 2026-09-11 Frontend shell accessibility

- [x] Reserve measured fixed header/navigation and footer space so the active
workspace remains reachable and scrollable at desktop and mobile widths.
- [x] Add a browser regression check for workspace clearance from fixed chrome
and footer overlays.

## 2026-09-10 Memory / World Model / Behavior Profile foundation

- [x] Connect bounded working and episodic memory to the existing
`ExperienceEngine` data flow with independent read/write controls.
- [x] Add one-step observation-only prediction before environment feedback and
record later error and uncertainty without target-state leakage.
- [x] Add atomic, versioned and integrity-checked memory/world-model state plus
bounded retention and capacity controls.
- [x] Add an operational, non-psychological behavior profile with explicit
candidate-action influence and auditable bounded updates.
- [x] Construct configured Behavior Profiles in the canonical
`ExperienceEngine` composition path.
- [x] Expose cognition status, memory, episodes, predictions, world-model and
Behavior Profile telemetry in the existing Wesen surface.
- [x] Add backend-confirmed Memory Read/Write controls without arbitrary
memory-content injection.
- [x] Add individual sensor lifecycle routes and UI controls with fail-closed
adapter/authorization/safety checks and audit records.
- [x] Add experiment-only Gateway lifecycle controls while keeping productive
Gateway activation locked.
- [x] Add explicit Profile Snapshot binding metadata and central File Viewer
access, plus a machine-readable backend/frontend coverage contract.
- [x] Connect coupled cognition state to the canonical runtime snapshot/
checkpoint boundary through `ExperienceEngine.write_checkpoint_bundle` and
`restore_checkpoint_bundle`; the bundle binds memory/world-model, optional
behavior profile and neural episodic state, plus learning traces.
- [x] Prove deterministic pause/resume equivalence for the complete coupled
cognition state in the deterministic simulated Experience Engine path. Schema 3
binds environment/RNG, sensor source, task/experience contracts, embodiment
safety and action audit state; restore-and-continue suffix identity is tested.
Physical/hybrid and canonical CUDA/PAN/Neural-I/O continuation remain outside
this scoped closure.
- [x] Execute registered exploratory component controls for delayed information
(`016-memory_delayed_information_v1`) and one-step world-model prediction
(`017-world_model_prediction_v1`); these runs remain DATA, not automatic EVID.
- [x] Add explicit File Viewer drill-down for the existing cognition campaign.
Indexed runs are listed in batches of 100 with an explicit control to reveal
the remaining entries; each compressed raw-run preview is read-only,
SHA-256 checked against `runs_index.json`, and bounded to 256 KiB of
decompressed content. This exposes DATA only, not analysis or EVID.

Neural Symbiosis gateway status: **experimental activation implemented; Frozen / Random / Shuffle controls implemented; experimental plasticity implemented; productive activation locked pending validation**.

Profile & Identitaet status: **holistic technical profile implemented; senses / learning / morphology / actuators implemented; save / load / clone / import / export implemented; versioned identity + snapshot binding implemented; autonomous identity mutation locked**.

This file contains **active release-blocking work only**. Long-horizon engineering and scientific work is tracked in [ROADMAP.md](ROADMAP.md) and in the versioned research programme. Moving an item out of this file does **not** claim that the future research has already been performed. Source-freeze CI verification and the subsequent immutable release-record publication are gate/publication steps, not unfinished implementation backlog.

## 2026-09-08 Review and gate closure

- [x] Record the completed AIRR interpretation reviews as append-only `*.review.json` artifacts with reviewer, timestamp, comments and report-content digest.
- [x] Close the stale `AIRR-2026-0003` review-pending TODO: its human interpretation review is recorded on 2026-09-08 as `accepted_as_interpretation`.
- [x] Preserve the epistemic boundary: `accepted_as_interpretation` does not by itself promote DATA or an AI report to scientific EVID.
- [x] Complete the review disposition for `EXP-GEN-0033`: review is complete, while the source experiment remains exploratory and `git.dirty=true`; therefore no EVID promotion is performed.
- [x] Complete the retry-experiment review disposition: `EXP-REPL-0001-R1` remains non-promotable because its recorded run is `git.dirty=true`; `EXP-LIFE-0001-R1` remains an exploratory precursor and is not promoted to EVID.
- [x] Complete the `RQ-SNN-001` review decision conservatively: `EXP-SNN-001-R5` is a valid clean run (`dirty=false`), but no EvidenceEngine `human_review.json` containing a `supports` / `refutes` / `inconclusive` decision is present. No EVID promotion is inferred from an AIRR interpretation review.
- [x] Resolve RQ/H evidence-link synchronization for this closure: no new validated EVID was promoted, so canonical RQ/H evidence links intentionally remain unchanged.
- [x] Resolve dissertation EVID synchronization for this closure: no new promotable EVID record was created, therefore no EVID-derived DOCX mutation is required.
- [x] Keep a future clean replication of dirty/exploratory experiments in the scientific roadmap rather than misrepresenting the historical run metadata.

## 2026-09-08 Quality-gate state

- [x] Resolve **Cross-platform source-freeze digest mismatch on Windows** with Git-canonical text content, explicit dirty/untracked diagnostics and byte-exact binary handling.
- [x] Scientific Integrity Gate passes on the reviewed `main` state.
- [x] Lint/format checks pass: Black, Ruff, Pylint, pre-commit and whitespace/merge-conflict checks.
- [x] Type checks pass: Mypy and both Pyright scopes.
- [x] Documentation checks pass.
- [x] Security checks pass.
- [x] Catalog audit passes.
- [x] Chromium browser smoke and Playwright E2E checks pass.
- [x] Cognition Programme workflow passes.
- [x] Keep scientific validity independent from UI/checklist colour: a green engineering gate never substitutes for experimental evidence.

## 2026-09-08 Hugging Face Space disposition

- [x] Resolve the external Space smoke item as **non-blocking/deferred**, not as a claimed public smoke pass. The local Space-specific smoke contract and Chromium browser CI are green; a future public proxy check remains an operational follow-up when Hugging Face rate limiting permits it.

## Completed platform consolidation

- [x] Replace the t-SNE / UMAP / Clusterexport placeholder with a provenance-bound technical analysis job and Research UI controls.
- [x] Add Research experiment-series launch plus immutable archive/restore organization to the dashboard workflow.
- [x] `main` is the canonical development line and GitHub is the source of truth; Hugging Face is a derived mirror.
- [x] File Viewer is the canonical file renderer shared by Dashboard, Research and Chat surfaces.
- [x] Research Review Inbox is available for completing open interpretation reviews without automatic evidence promotion.
- [x] Runtime, Research, File Viewer, Release/Gate and responsive dashboard integrations have automated browser/API coverage.
- [x] Review records are append-only and preserve reviewer identity, decision semantics, comments and provenance digests.
- [x] Historical experiment artifacts remain immutable; dirty, exploratory or AI-generated records are not rewritten to appear scientifically validated.

## 2026-09-13 Frontend deterministic tab routing

- [x] Rewrite `workspace-router.js` with a central `setRouteElementVisibility()` function that consistently sets `hidden`, `aria-hidden`, `inert` and CSS classes.
- [x] Add `reconcileRouteVisibility()` as the single authority for panel visibility after every navigation, eliminating content leakage between subtabs.
- [x] Fix Science tab isolation: Observatory, Experiments, Network, Dynamics, Inspect,Data, Files and Registry subtabs now exclusively show their own panels.
- [x] Fix `focus` action: no longer just `scrollIntoView()` — now hides all other content in the workspace and shows only the targeted element(s).
- [x] Fix `focusOnly` action: properly isolates deeply nested panels, not just direct children.
- [x] Add `data-mhrn-persistent` attribute support for elements that must remain visibl across routes (e.g. context navigation).
- [x] Update `MutationObserver` to re-apply route visibility after dynamically loaded modules appear in the DOM, with debounce guard against infinite loops.
- [x] Remove old three-area `frontend-architecture.js` import from `console-log.js` to prevent conflicting navigation systems.
- [x] Strengthen CSS hide rules with `!important` cascade for all route-hidden states including `[hidden]`, `[aria-hidden="true"]`, `.mhrn-route-hidden`, etc.
- [x] Add 18 new automated tests covering: central visibility function, reconciliation,all route action handlers, valid workspace references, CSS hide rules, MutationObserver integration, old architecture removal, and route-specific ownership.
- [x] Verify: 24 workspace-architecture tests pass, 1130/1156 full suite pass(26 pre-existing failures from missing CSS files, sklearn dependency, etc.).

## Current development milestone — v0.6 Scaling & Deterministic Performance

The reviewed v0.5.0a7 release gate is closed. Version `0.6.0a1` opens the development line. The engineering acceptance contract is documented in [V06_ACCEPTANCE.md](V06_ACCEPTANCE.md). The final release-record step deliberately remains open until the exact source-freeze CI and release-readiness snapshot are green.

- [x] Freeze the v0.6 compatibility contract for runtime state, snapshots and resumable runs. (`src/storage/v06_contract.py`, frozen B5D V1 + journal V1)
- [x] Add reproducible scaling benchmarks across increasing neuron/synapse counts with explicit memory and tick-cost budgets. (`scripts/benchmark_ladder.py`, `configs/v06_performance_budgets.json`)
- [x] Introduce bounded telemetry/storage compaction so long experiment histories never require an AI consumer to ingest unbounded `runs.json` files. (`src/research/data_v2.py`, bounded compact projection + compressed raw runs)
- [x] Persist one compact current-run packet plus immutable raw-run indexes with SHA-verified provenance. (`DATA/current_run.json`, `DATA/runs_index.json`, deterministic detail extraction)
- [x] Verify deterministic pause/resume/restart identity for the v0.6 runtime contract across supported Python versions. (`tests/test_v06_pause_resume_identity.py`, existing restore/golden-chain tests, CI Python matrix)
- [x] Add performance regression thresholds for RuntimeController, structural phases, learning, storage and dashboard telemetry. (`src/diagnostics/performance_contract.py`)
- [x] Make target-Hz pacing and unlimited mode observable with achieved-Hz/realtime-ratio acceptance criteria. (`tests/test_runtime_controller_alpha4.py`, `tests/test_v06_contract.py`)
- [x] Add clean migration/rollback tests for all v0.6 persisted-state schema changes. v0.6 keeps the frozen binary formats; migration is an explicitly tested byte-identical no-op rather than an untracked rewrite.
- [x] Require full Python 3.11/3.12/3.13, browser, type, lint, security, build and Docker gates before v0.6 release. (`.github/workflows/ci.yml`; aggregate `ci-status`)
- [ ] Generate the v0.6 release record only after the exact source-freeze CI and release-readiness snapshot are both green. **Do not close this checkbox before the post-merge source-freeze gate is green.**

## 2026-09-09 Research workspace cleanup

- [x] Replace move-based experiment archiving with a non-destructive metadata-only work-view index; canonical experiment paths remain stable.
- [x] Preserve one-time restore compatibility for legacy archives that were physically moved by older dashboard versions.
- [x] Split Research into Planen & Ausführen, Läufe & Reihen, Reviews, and Dateien & Analyse work views.
- [x] Extend shared panel state controls to Research workspace surfaces so working areas can be minimized, restored and maximized.
- [x] Keep Review/AIRR handling separate from automatic EVID promotion.

## 2026-09-09 Complete roadmap audit

- [x] Verify the five requested v0.6 acceptance areas against implementation and focused tests: 10 passed.
- [x] Reconcile the roadmap archive description with the current metadata-only archive index and stable canonical experiment paths.
- [x] Separate the remaining v0.6 release publication gate from unfinished engineering implementation.
- [x] Record the remaining research backlog explicitly without promoting engineering completion to scientific evidence.

## 2026-09-09 Development Timeline

- [x] Add the routed Release tab **Entwicklungs-Timeline** without creating a separate application.
- [x] Add the second development bar to the existing chronological release timeline.
- [x] Derive stage classification from structured repository artifacts, implementation paths, tests, verification artifacts, registries and runtime/snapshot data.
- [x] Expose separate technical and scientific markers plus Engineering, Verification and Scientific Evidence scores.
- [x] Keep Stage 10 as a research frontier with `consciousness_claim=unsupported` and no automatic consciousness assertion.
- [x] Add stage detail panels, runtime `unavailable`/`last_observed` handling and responsive browser/API coverage.

## 2026-09-09 Trusted-LAN dashboard access

- [x] Make the standard Windows start wrappers bind the dashboard to `0.0.0.0:8767` for access through the machine's network IP.
- [x] Preserve loopback-only defaults for direct Python startup and support explicit host overrides.
- [x] Document private-network and Windows Firewall requirements; do not claim public Internet exposure is supported.
- [x] Improve terminal startup output with missing version, configuration, runtime mode, URL and process information; keep UTF-8 symbols readable on Windows.
- [x] Report the owning listener PID for occupied dashboard ports, including localized Windows `netstat` states.

## 2026-09-09 Versioned Wesen profile identity

- [x] Add schema-v1 holistic technical Wesen profiles and bounded registry metadata.
- [x] Add canonical digest, revision history, parent lineage and atomic writes.
- [x] Bind profiles to existing snapshots by digest without copying neural state into `profile.json`.
- [x] Add profile-only/state-bound load modes, clone, archive/delete guards and secure ZIP import/export.
- [x] Integrate senses, learning, morphology, actuators, gateway, memory, self-model, resources and safety declarations.
- [x] Add the Wesen Profile & Identitaet dashboard view and lifecycle actions.
- [x] Apply supported runtime pacing settings during profile-only load and bind optional profile identity into experiment manifests.
- [ ] Connect the canonical snapshot restore hook for Profile + State loading; it remains fail-closed with `runtime_applied: false`.
- [ ] Keep autonomous profile mutation locked until bounded domains, journal, rollback and experiment gates exist.

## 2026-09-09 Controlled Neural Symbiosis gateway runtime

- [x] Add a core-independent, experiment-only gateway runtime with explicit lifecycle states, Frozen/Random/Shuffle controls and guarded Plastic activation.
- [x] Add deterministic topology, checkpoint/resume state, bounded structural journaling, traffic/resource metrics and throttling limits.
- [x] Add read-only gateway status/topology APIs and an experiment-scoped lifecycle API; no general productive plasticity endpoint exists.
- [x] Update Wesen to show real gateway state, maturity, aggregated topology and `Productive: LOCKED`.
- [x] Add gateway research questions for learning, modality, stability, transfer/interference, structure, closed loop and resources.
- [ ] Execute the new gateway RQ programme with independent seeds, statistical comparisons and human scientific review.

### Non-blocking roadmap backlog

These items remain open but are not release blockers for the v0.6 engineering foundation. Their detailed task lists remain in the linked roadmap documents.

- [x] Close R0 research-catalog operationalization: unmatched RQ/H references are explicitly classified as historical, fixtures, or proposals; the generated audit is `CLEAN` with no disallowed missing IDs, link issues, or stale allow-list entries. All 95 operational protocols have valid frozen preregistrations. ([ROADMAP.md](ROADMAP.md), `research/generated/CATALOG_AUDIT_REPORT.md`)
- [ ] Execute and review the evidence programme for R1-R4: recurrence, productive learning, closed-loop embodiment and Neural Symbiosis/MSBA controls. ([ROADMAP.md](ROADMAP.md), [RESEARCH_ROADMAP.md](RESEARCH_ROADMAP.md))
- [ ] Design the versioned productive N-D storage/core migration and its equivalence tests before any productive core beyond 5D. ([ROADMAP.md](ROADMAP.md))
- [ ] Complete the remaining R6-R12 research tracks: time calibration, 5D ablations, regulation/sensor loss, memory/world model, multimodal grounding, AI treatments and evidence-driven scaling. ([ROADMAP.md](ROADMAP.md), [RESEARCH_ROADMAP.md](RESEARCH_ROADMAP.md))
- [ ] Implement the persistent Learning Studio/API and execution-boundary work before productive-learning claims. ([TODO_LEARNING_STUDIO.md](TODO_LEARNING_STUDIO.md))
- [ ] Complete the Alpha.8 recursive loopback, multirate and deterministic parallelism programme only after the release freeze. ([TODO_ALPHA8_RECURSIVE_LOOPBACKS.md](TODO_ALPHA8_RECURSIVE_LOOPBACKS.md))
- [ ] Complete self-model, functional-thinking, metacognition and philosophical research only through preregistered, controlled experiments. ([TODO_SELF_MODEL_THINKING.md](TODO_SELF_MODEL_THINKING.md), [RESEARCH_ROADMAP_POST_THESIS.md](RESEARCH_ROADMAP_POST_THESIS.md))

## Future work is roadmap work, not an open release blocker

The following programmes remain intentionally **future research/engineering**, and are therefore maintained in [ROADMAP.md](ROADMAP.md) rather than as release-blocking TODO checkboxes:

- v0.7 knowledge/learning experiments, interference, retention, transfer and retrieval;
- v0.8 Embodiment / Neural Symbiosis / MSBA validation and governed peripheral adapters;
- v0.9 controlled memory, world model and operational self-model experiments;
- v1.0 stable reproducible research-platform APIs and artifact schemas;
- v1.1 independent replication, cross-hardware reproducibility and control families;
- v1.2 governed adaptive allocation, structural growth, peripheral plasticity, rollback and failure recovery;
- productive N-D core/storage migration beyond the current persisted 5D core;
- additional preregistered projection sweeps, large-scale dimensionality ablations and energy calibration;
- confirmatory follow-ups for exploratory or dirty historical runs;
- additional independent reviews before any future EVID promotion;
- branch-reference deletion when repository tooling exposes a supported delete-ref action.

These items are **not marked completed here**. Their implementation, controls, preregistration, replication and evidence requirements remain governed by the roadmap and research registry.

## Definition of done for future scientific milestones

A scientific milestone is complete only when all applicable requirements are satisfied:

- protocol is frozen/preregistered;
- implementation and controls are tested;
- runs are reproducible from manifests;
- data partitions and AI/peripheral-network treatments are explicit;
- runtime errors and provenance checks pass;
- source cleanliness requirements pass for promotion-eligible runs;
- mandatory human scientific review is recorded in the required schema;
- evidence artifacts are accepted by the evidence gate before RQ/H promotion;
- documentation distinguishes positive, negative and inconclusive outcomes;
- dashboard visualization, review completion or pipeline reachability is never substituted for empirical evidence.

## Current status

**Release-blocking engineering implementation TODO:** none.
**Non-blocking integration TODO:** coupled cognition checkpoint binding and complete-state pause/resume identity. The cognition-campaign File Viewer drill-down is implemented and tested above.
**Source-freeze verification:** pending the exact final branch/main gate run; this is verification, not implementation backlog.  
**Release-record publication:** intentionally deferred until that verified source freeze is green.  
**Scientific roadmap:** active and intentionally not represented as completed work.

## Connectome-informed embodiment integration (2026-09-09)

- [x] Add canonical questions/hypotheses/source provenance without duplicate RQ-EMB-001, RQ-REG-002 or RQ-MSBA-E05.
- [x] Register six native exploratory joint/SNN screens and six explicitly blocked advanced designs.
- [x] Add bounded reference import, topology controls, body-state sidecars and design/evidence gates.
- [x] Add source-bytecode consistency, uncertainty-aware Wesen telemetry and a scientific supplement.
- [ ] Obtain and independently validate a pinned licensed biological subset; implement exact source-model replication.
- [ ] Validate three-factor sensorimotor learning, frozen/random gateway controls and disjoint holdout.
- [ ] Execute sensor-compensation, homeostasis, efference-copy and morphology-transfer studies after adapter review.
- [ ] Extend Wesen with separately labelled live/replay/reference modes, causal intervention links and File Viewer inspection.
- [ ] Run prospectively reviewed multi-seed confirmatory experiments and independent replication; no automatic EVID promotion.

[Architecture and execution](../02-architecture/CONNECTOME_EMBODIMENT.md) and
[scientific supplement](../../research/publications/2026-09-09_connectome-embodiment_supplement/README.md).

## 2026-09-10 External review integration

- [x] Preserve the 135-question portal and bind its public instrument provenance.
- [x] Connect the Research subtab Probanden & Ethik, read-only readiness API and central File Viewer.
- [x] Separate generated methodological templates from completed human reviews.
- [x] Exclude private response exports and symlinks from repository AI retrieval.
- [ ] Organize independent administration, pilot the instrument and freeze each cohort/wave.
- [ ] Obtain actual qualified reviews and any required institutional ethics decision; a questionnaire alone cannot close these findings.
- [ ] Complete coupled cognition snapshot/restore and controlled SNN-specific learning validation; component screens do not establish these capabilities.

## Empirical evaluation, 2026-09-10

- [x] Execute the available protocol campaign with immutable raw observations, failures and source receipts.
- [x] Add real graph geometry ablations, frozen native association tests, Brian2 conformance and active scaling with explicit amendment.
- [x] Publish manuscript 1.4 and data-bound uncertainty analysis without automatic EVID promotion.
- [ ] Diagnose Brian2 numerical divergence using separately frozen interventions.
- [x] Register operational contracts for the remaining 43 RQs: directly instrumentable questions resolve to dedicated runners; non-instrumented or non-causal questions resolve to explicit `boundary_audit` contracts with `direct_test_of_hypothesis=false`.
- [ ] Replace boundary-audit contracts with validated causal instruments only where scientifically appropriate; protected Connectome/Embodiment designs remain blocked until their native adapter/reference requirements are met.
- [ ] Obtain independent replication, human EVID review and required external ethics decisions.
- [ ] Add NEST/Lava task-matched network/learning benchmarks and long-horizon scaling.

## Stage-1 reference replication R2

- [x] Preserve R1 freeze and pre-DATA abort provenance.
- [x] Create corrected `PREREG-S1-TOPO-REFERENCE-R2`.
- [x] Make canonical coordinate-to-label ordering executable.
- [x] Add exact topology/edge mapping parity as a mandatory pre-freeze gate.
- [x] Keep runner blind to MHRN effects and verifier separate.
- [x] Define explicit execution-authorization criteria.
- [x] Freeze R2 only after every automated pre-freeze gate is green. Exact freeze source: `e5d2fe71`.
- [x] Record the user execution instruction separately after freeze and before Reference DATA, binding source and runner; no scientific Human Review is implied.
- [x] Execute and analyze all 120 R2 reference runs: `PARTIAL_REPLICATION` at DATA-analysis level; five primary criteria and five secondary directions pass. See [report](../../research/experiments/EXP-S1-TOPO-REFERENCE-R2-20261024/report.md).
- [ ] Complete the separate scientific Human Review of R2 before EVID or replication-credit changes.

## 2026-09-28 CUDA/PAN canonicalization and simulator capability gaps

Canonical research registration:

- [x] Register dedicated CUDA/PAN/Gate/interop research-question fragment without creating EVID.
- [x] Register untested hypotheses for determinism, backend parity, scaling, Gate-IR, PAN semantics/GPU, structural barriers, closed-loop parity and simulator interoperability.
- [x] Register current Brian 2/Brian2CUDA/Brian2GeNN/Brian2Lava and GPU structural-plasticity comparison sources with explicit limitations.
- [x] Document that existing Playground/RTX 3060 results remain engineering verification and are not retroactively promoted to DATA/EVID.

Mandatory canonicalization:

- [ ] Introduce a canonical `ExecutionBackend` boundary; RuntimeController decides when to run, backend decides how state advances.
- [ ] Freeze one canonical neuron/synapse state and identity contract consumed by CPU and CUDA.
- [ ] Freeze one canonical Learning/Synapse contract for STDP, STP, eligibility, reward timing, update ordering, delayed emission, decay and clamping.
- [ ] Move D1/D2/D3, fail-closed numeric checks, execution fingerprint and replay contracts out of Playground-specific ownership.
- [ ] Bind CUDA execution to canonical RuntimeCheckpoint/RuntimeBundle/StructuralJournal storage rather than Playground session persistence.
- [ ] Canonicalize BoundaryFrame/codec/gateway contracts for backend-neutral Neural I/O.
- [ ] Execute CUDA-1.6 as frozen-boundary parity first, then deterministic live closed-loop parity.
- [ ] Freeze PAN hyperstate semantics before porting Health/Energy/Consolidation/Apoptosis/Growth to CUDA.
- [ ] Route CUDA structural mutation through deterministic host barriers and canonical Proposal -> Approval -> StructuralPlasticityEngine -> Journal/Undo.

Simulator capability backlog:

- [ ] Design a versioned restricted model-description/equation contract; do not begin with unrestricted user code.
- [ ] Add explicit physical-unit metadata and dimensional validation at model/configuration boundaries.
- [ ] Design a generalized versioned synapse-rule interface that first reproduces the canonical MHRN learning contract.
- [ ] Create a stable benchmark suite separating codegen/build, initialization, simulation, memory and semantic parity.
- [ ] Implement a restricted Brian 2 reference adapter for preregistered comparisons with explicit units/integrator/delay/RNG mapping.
- [ ] Evaluate multicompartment neurons as a separate optional model family.
- [ ] Evaluate electrical/gap-junction synapses only after spike-event and continuous-current edge semantics are separated.
- [ ] Evaluate broader stochastic/SDE model support only where required by registered research protocols.
- [ ] Treat Brian2GeNN/Brian2Lava/Loihi/SpiNNaker-class targets as optional interoperability adapters, not hidden MHRN core dependencies.
- [ ] Evaluate multi-GPU only after single-GPU canonical semantics, checkpointing and parity are closed.

Reference: [MHRN simulator capability gaps](MHRN_SIMULATOR_CAPABILITY_GAPS.md).

### Contract refinements from PR #249 review

- [x] Specify the canonical Learning/Synapse contract and make its alignment a prerequisite for plastic CUDA-1.6.
- [x] Specify Frozen-Environment modes and replay/trajectory hashes before live closed-loop parity.
- [x] Specify complete target RuntimeCheckpoint contents for backend-neutral continuation.
- [x] Bind CUDA-1.6 explicitly to the existing canonical Neural-I/O type family: BoundaryFrame, CodecContract, PopulationLayout, SpikeFrame, DecodeResult and CodecStreamState.
- [x] Clarify structural approval into proposal eligibility, safety/policy approval and optional human authorization; prohibit direct in-kernel structural mutation.
- [x] Move the benchmark/restricted Brian 2 reference stage before live CUDA-1.6/PAN-GPU in the integration order.
- [ ] Implement and test `mhrn-learning-synapse-v1` on both CPU and CUDA backends.
- [ ] Extend RuntimeCheckpoint/RuntimeBundle to every active
continuation-critical field listed in the canonical checkpoint contract.
RuntimeCheckpoint V5 now binds the core topology signature and verifies it
after reconstruction, and rejects incomplete exact core state and ambiguous
parallel synapses. RuntimeBundle V4 now persists a typed, digest-validated
CodecStreamState; the Experience Engine requires stream and codec-contract
identity equality when restoring over an already configured stream. PAN/tissue,
Neural-I/O scheduler/refractory and hardware-level execution provenance remain
open. RuntimeBundle V5 also persists a backend-neutral BackendState and its
execution fingerprint, requiring the backend tick to match the core checkpoint;
compiler, kernel, precision and device/driver provenance are not yet bound.
- [ ] Implement FE-1/FE-2/FE-3 trajectory capture and fail-closed validation.
- [ ] Add canonical approval-policy artifact hashing and structural-barrier execution-segment tests.
- [ ] Add the early benchmark/reference suite with frozen workload manifests and explicit Brian 2 unit/integrator/delay/RNG mappings.

## 2026-09-29 Playground -> MHRN integration

- [x] Promote BoundaryFrame/CodecContract/PopulationLayout/SpikeFrame/DecodeResult
  into canonical `src/embodiment` ownership.
- [x] Keep the Playground neural-I/O contract path as a compatibility re-export.
- [x] Expose Playground -> MHRN integration status and transfer verification in
  the Playground Builder.
- [x] Expose GET integration catalog and POST transfer-verification API routes.
- [x] Keep OLD frontend routes visible in the integration catalog without
  promoting them into core.
- [x] Record wave 1 in a canonical research decision and the research-software
  paper without creating DATA/EVID.
- [x] Promote deterministic neural-I/O codecs after codec/frame-ID semantics
  are frozen.
- [x] Promote a framework-neutral NeuralIOAreaAdapter and keep the Playground
  adapter as an identity wrapper.
- [ ] Extract CUDA Driver/NVRTC/ABI/parity behind a canonical ExecutionBackend.
- [ ] Align Playground CUDA plasticity with the canonical Learning/Synapse
  contract before promotion.
- [ ] Promote closed-loop environment pieces only after Frozen-Environment
  FE-1/FE-2/FE-3 contracts are executable.
- [ ] Promote PAN hyperstate only after RQ-PAN-SEM-001 semantic freeze.

## 2026-09-29 Playground -> MHRN integration wave 3

- [x] Define canonical ExecutionBackend, BackendState, StepResult, RunResult and BackendCapabilities.
- [x] Require backend-neutral serializable continuation state.
- [x] Canonicalize D1/D2/D3 parity and fail-closed non-finite handling.
- [x] Add stable execution/config fingerprints independent of mapping insertion order and wall-clock state.
- [x] Canonicalize Counter-RNG, same-tick ordering and delay-ring semantics.
- [x] Convert Playground builder parity and CUDA plasticity determinism into canonical consumers.
- [x] Expose Wave-3 integration state in the Playground transfer panel.
- [x] Register RQ-CUDA-PAR-002 and untested methodology hypotheses without DATA/EVID promotion.
- [x] Add canonical ExecutionBackend and Parity contract documents.
- [x] Wave 4: extract CUDA Driver/NVRTC/recurrent launch ABI into src/acceleration/cuda.
- [x] Wave 4: implement a canonical CUDABackend against ExecutionBackend.
- [ ] Wave 4: run canonical CPU-vs-CUDA D1/D2 parity through the new framework.
  The ExecutionBackend parity comparator and opt-in physical acceptance test
  now use the same canonical D1/D2 path; target-GPU execution remains pending.
- Playground CUDA-1 gate and Builder-specific launch ABIs remain explicitly
  non-canonical and are not covered by the Wave-4 recurrent backend extraction.
- [ ] Keep learning/plasticity promotion blocked until the canonical Learning/Synapse contract is implemented by both compared backends.

## Wave 4 CUDA extraction verification

- [x] Canonical import-direction gate.
- [x] Byte-identical CUDA kernel-freeze gate.
- [x] Plasticity semantic boundary gate:
  `NON_CANONICAL_DRAFT / ALIGNMENT_PENDING`.
- [x] Canonical cross-backend parity-contract gate.
- [x] Physical CUDA hardware acceptance runner.
- [ ] Execute post-extraction acceptance on RTX 3060 with
  `python scripts/run_cuda_hardware_acceptance.py --require-gpu "RTX 3060" --full`.
- [ ] Keep D3 incomplete until Frozen-Environment FE-2/FE-3 causal trajectory
  parity exists.
- [ ] Keep plasticity non-canonical until the CPU/CUDA learning-contract
  alignment is complete.

## 2026-09-30 Frozen-Environment executable contract

- [x] Implement canonical frozen manifest, RNG provenance and exact BoundaryFrame freeze.
- [x] Add stable artifact serialization and fail-closed manifest hash verification.
- [x] Add FE-1 ordered BoundaryFrame integrity acceptance.
- [x] Add FE-2 deterministic replay acceptance with a default ten repetitions.
- [x] Add FE-3 CPU/self D3c control through the canonical parity framework.
- [x] Add `build_frozen_environment.py` and `run_fe_acceptance.py`.
- [x] Add a dedicated `fe-contracts` CI job to the global CI summary.
- [x] Keep `src/verification/frozen_environment` free of Playground imports.
- [x] Register `RQ-FE-001` and untested FE-method hypotheses without DATA/EVID promotion.
- [ ] Bind a physical CPU closed-loop backend and canonical CUDA backend to the same FE-3 manifest.
- [ ] Execute physical CPU-vs-CUDA D1/D2/D3 acceptance on RTX 3060.
- [ ] Preserve the result as Engineering Verification until a separately preregistered study exists.

## 2026-10-01 Playground -> MHRN Wave 5A

- [x] Add `mhrn-pan-hyperstate-v0.1-draft` as a backend-neutral draft state
  contract.
- [x] Move current PAN reference coefficients into the canonical Homeostasis
  layer without changing Playground behavior.
- [x] Validate PAN state width, finite values, normalized bounds and stable
  neuron identity fail-closed.
- [x] Show Wave 5 in the frontend as **Semantikvertrag in Arbeit**, not as
  integrated/accepted.
- [x] Record the engineering boundary in the research-software paper.
- [ ] Review/freeze RQ-PAN-SEM-001 contract semantics.
- [ ] Canonicalize feedback projection semantics.
- [ ] Canonicalize PAN checkpoint/restore continuation state.
- [ ] Move PAN execution to canonical CUDA only after semantic freeze and
  physical FE-3 acceptance.
- [ ] Keep structural Growth/Pruning/Apoptosis behind the separate
  Proposal/Approval/Journal barrier contract.

## Wave 6 / Wave 7 contract gates — 2026-10-01

### Wave 6

- [x] Implement deterministic Structural Approval descriptor/hash.
- [x] Make MANUAL_ONLY require explicit manual authorization.
- [x] Make POLICY_AUTO require enabled non-dry-run auto policy.
- [x] Make PREREGISTERED_AUTO additionally require frozen policy artifact.
- [x] Document journal commit/undo and the target host-barrier sequence.
- [ ] Wire every structural mutation through the canonical execution barrier.
- [ ] Verify topology-generation/CSR/schedule rebuild before resume.
- [ ] Review and freeze the contract.

### Wave 7

- [x] Add executable Learning/Synapse draft descriptor.
- [x] Record CPU nearest-neighbour STDP, same-tick zero rule, eligibility and
  delayed-reward semantics.
- [x] Record CUDA STP candidate semantics without promoting them.
- [x] Expose real CPU/CUDA mismatches as fail-closed blockers.
- [ ] Decide canonical edge identity for parallel synapses.
- [ ] Decide STP contract semantics.
- [ ] Align credit-window/delayed-reward semantics.
- [ ] Align weight-decay semantics and pair parameters.
- [ ] Freeze contract and implement both CPU/CUDA against the same version.
- [ ] Run learning D2/checkpoint parity and only then preregister learning studies.

## 2026-10-01 Wave 6/7 governance closeout

- [x] Classify the structural-approval and learning-contract drafts explicitly in document governance.
- [x] Select `MANUAL_ONLY` for the first future governed structural run while retaining global `DISABLED` as the safe default.
- [x] Record the five Wave-7 CPU/CUDA learning divergences as machine-readable open blockers.
- [x] Register `RQ-CPU-PAR-001` / `H-CPU-PAR-001-A`.
- [x] Freeze `PREREG-CPU-PAR-001` with seeds 910001..910020.
- [ ] Bind an exact post-merge source/config digest and separately authorize execution of `cpu_self_parity_v1`.
- [ ] Perform the physical RTX-3060 Wave-5B acceptance separately; it remains Engineering Verification and is not substituted by this CPU study.
- [ ] Resolve all five Wave-7 learning divergences before freezing a common CPU/CUDA learning contract.

## 2026-10-01 Sequential conceptual audits and review

- [x] Execute all 22 previously unrun registered cognition/epistemic/welfare conceptual-audit protocols in registered seed order (`101-103`).
- [x] Preserve each audit as completed `EXPLORATORY` DATA with `direct_test_of_hypothesis=false`, `scientific_evidence=false` and no
 automatic DATA-to-EVID promotion.
- [x] Add a direct `review_request.json` for each new audit and verify all 18 newly generated requests appear in the Human Review Inbox; earlier audit records remain reviewable through their AIRR artifacts.
- [ ] Complete the resulting human reviews; execution and review requests do not substitute for reviewer decisions.
- [ ] Keep gateway Plastic and confirmatory executions blocked until their own frozen, registered preregistration and execution authorization exist.
