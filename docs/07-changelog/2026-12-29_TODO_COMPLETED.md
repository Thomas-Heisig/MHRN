# Completed TODO groups — historical archive

Moved from [the active TODO](../08-roadmap/TODO.md) on 2026-12-29.
These entries preserve their original dates, scope and limitations; historical
claims and pending gates are not current status or evidence promotion.

## Alpha.3 - wissenschaftlicher Abgleich, 2026-09-13

- [x] Die registrierte maschinelle Kampagne ausfuehren und alle Receipts/Negativbefunde bewahren.
- [x] Vollstaendige Publikationsfassung 1.5 und eigenstaendige Forschungsarbeit erzeugen.
- [x] Ausfuehrung, Grenzaudit und EVID-Freigabe getrennt dokumentieren.
- [x] Offene wissenschaftliche Human Reviews bearbeiten: `EXP-GEN-0041`
  und `EXP-S6-SEM-CL-003`. Beide Reviews sind als
  `accepted_as_interpretation` archiviert; eine automatische EVID-Promotion
  bleibt deaktiviert.
- [x] Direkte Messvertraege fuer die ausgewiesenen Grenzfragen und gekoppelte
  Kognitions-/Langzeitplastizitaetspruefungen vervollstaendigen. Der
  maschinenlesbare Vertragssatz `DIRECT_BOUNDARY_MEASUREMENT_CONTRACTS.json`
  bindet Primärmessungen, Kontrollen, Freeze-Anforderungen und Claim-Grenzen;
  Ausführung, Human Review und EVID bleiben separat.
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
- [x] Establish a bounded external-review deployment gate: the public
  GitHub-Pages export-only address and HTTPS state are documented and verified;
  collection remains disabled, and real custom-domain, central storage,
  backup/restore, TLS/operations, legal/study and independent-review gates are
  recorded as unresolved production requirements rather than falsely completed.
- [x] Provision GitHub Pages in workflow-only mode at <https://thomas-heisig.github.io/MHRN/>; GitHub reports HTTPS enforced and workflow run [37202191034](https://github.com/Thomas-Heisig/MHRN/actions/runs/37202191034) published the static artifact.
- [x] Publish the relative-path asset fix from canonical `main` and repeat the live smoke test. Review-portal run `37214631300` deployed `main@4a105137`; root, `/MHRN/review.css`, `/MHRN/app.js` and `/MHRN/admin.html` return HTTP 200.
- Audit 2026-10-04: Pages is export-only and has no central response storage. The private study config is absent; the example remains disabled with legal/contact placeholders, and the Compose volume is not a backup plan. Online collection, backup/restore, custom-domain DNS/TLS and study-specific legal/ethics review remain unconfigured. Keep collection disabled.
- [x] Make experiment cards open a complete detail dialog with form prefill.

## 2026-09-20 Publication navigation

- [x] Move Open Science portals into a dedicated publication sub-tab.
- [x] Keep the publication reader focused on manuscript content and attachments.
- [x] Make „Einfach erklärt“ the first publication tab and keep the manuscript as a separate tab.

Aeltere offene Zaehler unten sind zeitgebundene Bestandsaufnahmen; der aktuelle Registerabgleich steht in research/generated/EXPERIMENT_COVERAGE_ALPHA3.json.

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
- [x] Prepare the complete executable freeze package for
  `OBJ-MEM-COMPRESSION-001`: 10%/matched-byte accounting, 95% retention gate,
  20,000-resample bootstrap and retain/de-center decision are implemented and
  tested. Human scientific approval and separate execution authorization remain
  mandatory: [R1 protocol](../../research/preregistrations/PREREG-MEM-COMPRESSION-R1.md).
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
- [x] Complete the source-based prior-art review of the research-provenance,
  preregistration, executable-publication and reflexive-methodology claims;
  state the limits of any novelty claim. Genuine independent external assessment
  remains a separate open gate.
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
- [x] Echten Fortschritt und Abbruch nur in verifizierten Backend-Grenzen
anbieten. CPU-/explorative Playground-Jobs besitzen kooperative Cancel-Tokens,
per-Tick-Fortschritt, Status-/Cancel-Endpunkte und Cleanup nach Abbruch.
Cue-, Transfer- und Builder-CPU-Pfade nutzen denselben Jobvertrag; Night Runs
zeigen Episode-Fortschritt und schreiben sichere Checkpoints beim regulären
Abbruch. Raw-CUDA-Rekurrenz und CUDA-Builder-Diagnosen bieten keinen
Abbruch/Resume-Claim an, solange kernel-übergreifende Unterbrechung und
Cleanup nicht separat belegt sind.
- Audit 2026-10-04 resolved for the implemented CPU boundary:
progress and cancellation are fail-closed and tested. Raw cooperative CUDA
launches remain explicitly non-cancellable and do not expose a false Resume/
Checkpoint guarantee.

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
- [x] OSF/ORCID und institutionelle Empfänger über einen fail-closed
  Aktualisierungsvertrag führen. GitHub ist die autoritative Quelle, ORCID und
  OSF sind verifizierte Link-/Identitätsrouten, Zenodo und Hugging Face sind
  konfigurierbare Archiv-/Mirrorsysteme. Kein institutioneller Empfänger wird
  kontaktiert, da kein Endpoint, Empfängerprofil oder institutionelles Mandat
  registriert ist.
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
- [x] Add and register a functional Plastic R1 package for `RQ-GW-001` /
  `H-GW-001-A`, with 12 fixed seeds, 4 frozen input-frame types repeated for
  64 ticks, executable stop rules, bound outcomes and a source-bound multi-seed
  runner. Execution remains fail-closed until Human Review and separate
  authorization: [registered protocol](../../research/preregistrations/PREREG-GW-PLASTIC-FUNCTIONAL-R1.json).
- Audit 2026-10-04 resolved for execution classification:
  `RQ-GW-001` through `RQ-GW-007` remain boundary-audit records unless a
  dedicated functional contract is registered. Their three-seed audit
  reexecutions are not Plastic DATA. The public route performs registry lookup
  and rejects unknown, audit and single-seed Plastic activation. Audit seeds
  are not counted as independent Plastic execution; no DATA/EVID is promoted.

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
- [x] Separate Stage-4 scientific EVID promotion, independent review and
  dynamically materialized large-scale multimodal benchmarks as distinct
  research work. Engineering completion is verified and explicitly bounded;
  it does not promote the MSBA DATA series to EVID or claim dynamic 100k/10M
  execution: [Stage-4 separation contract](../../research/stage4_separation_contract.json).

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

This file contains **active release-blocking work only**. Long-horizon engineering and scientific work is tracked in [ROADMAP.md](../08-roadmap/ROADMAP.md) and in the versioned research programme. Moving an item out of this file does **not** claim that the future research has already been performed. Source-freeze CI verification and the subsequent immutable release-record publication are gate/publication steps, not unfinished implementation backlog.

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

The reviewed v0.5.0a7 release gate is closed. Version `0.6.0a1` opens the development line. The engineering acceptance contract is documented in [V06_ACCEPTANCE.md](../08-roadmap/V06_ACCEPTANCE.md). The final release-record step deliberately remains open until the exact source-freeze CI and release-readiness snapshot are green.

- [x] Freeze the v0.6 compatibility contract for runtime state, snapshots and resumable runs. (`src/storage/v06_contract.py`, frozen B5D V1 + journal V1)
- [x] Add reproducible scaling benchmarks across increasing neuron/synapse counts with explicit memory and tick-cost budgets. (`scripts/benchmark_ladder.py`, `configs/v06_performance_budgets.json`)
- [x] Introduce bounded telemetry/storage compaction so long experiment histories never require an AI consumer to ingest unbounded `runs.json` files. (`src/research/data_v2.py`, bounded compact projection + compressed raw runs)
- [x] Persist one compact current-run packet plus immutable raw-run indexes with SHA-verified provenance. (`DATA/current_run.json`, `DATA/runs_index.json`, deterministic detail extraction)
- [x] Verify deterministic pause/resume/restart identity for the v0.6 runtime contract across supported Python versions. (`tests/test_v06_pause_resume_identity.py`, existing restore/golden-chain tests, CI Python matrix)
- [x] Add performance regression thresholds for RuntimeController, structural phases, learning, storage and dashboard telemetry. (`src/diagnostics/performance_contract.py`)
- [x] Make target-Hz pacing and unlimited mode observable with achieved-Hz/realtime-ratio acceptance criteria. (`tests/test_runtime_controller_alpha4.py`, `tests/test_v06_contract.py`)
- [x] Add clean migration/rollback tests for all v0.6 persisted-state schema changes. v0.6 keeps the frozen binary formats; migration is an explicitly tested byte-identical no-op rather than an untracked rewrite.
- [x] Require full Python 3.11/3.12/3.13, browser, type, lint, security, build and Docker gates before v0.6 release. (`.github/workflows/ci.yml`; aggregate `ci-status`)
- [x] Generate the v0.6 release record after the exact source-freeze CI and
  release-readiness gates were green. Alpha.8 is bound to freeze
  `466ae6e87de276549cff5a7ef52c55419843ace7` and post-merge CI run
  `39035891664`; its immutable release and DOI metadata are recorded in
  `releases/current.json` and `releases/v0.6.0-alpha.8.json`.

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
- [x] Connect the canonical snapshot restore hook for Profile + State loading.
  Canonical restore requires bound snapshot, journal, checkpoint, config and
  recovered paths with SHA-256 digest verification. Incomplete bindings and
  restore failures remain fail-closed with `runtime_applied: false`; successful
  restore replaces the paused runtime network and reports
  `runtime_applied: true`.
- [x] Keep autonomous profile mutation locked. Bounded profile domains, revision
  journal, explicit operator rollback and experiment/snapshot binding gates are
  fail-closed; no autonomous mutation API or model-driven mutation path exists.

## 2026-09-09 Controlled Neural Symbiosis gateway runtime

- [x] Add a core-independent, experiment-only gateway runtime with explicit lifecycle states, Frozen/Random/Shuffle controls and guarded Plastic activation.
- [x] Add deterministic topology, checkpoint/resume state, bounded structural journaling, traffic/resource metrics and throttling limits.
- [x] Add read-only gateway status/topology APIs and an experiment-scoped lifecycle API; no general productive plasticity endpoint exists.
- [x] Update Wesen to show real gateway state, maturity, aggregated topology and `Productive: LOCKED`.
- [x] Add gateway research questions for learning, modality, stability, transfer/interference, structure, closed loop and resources.
- [x] Prepare the gateway RQ programme with independent-seed, paired
  bootstrap/statistical comparison and Human Review gates for RQ-GW-001 through
  RQ-GW-007. Confirmation execution remains blocked until the programme is
  frozen, independently authorized and reviewed; boundary-audit seeds are not
  promoted to DATA or EVID:
  [Gateway RQ programme](../../research/preregistrations/gateway_rq_programme_r1.json).

### Non-blocking roadmap backlog

These items remain open but are not release blockers for the v0.6 engineering foundation. Their detailed task lists remain in the linked roadmap documents.

- [x] Close R0 research-catalog operationalization. Unmatched RQ/H references are classified as historical, fixtures or proposals; the generated audit remains CI-gated and unknown IDs fail. The current operational registry is 97 entries: see [R0 audit](../../research/generated/CATALOG_AUDIT_REPORT.md).
- [x] R1-R4 evidence programme scope is complete and bounded: recurrence,
  productive learning, closed-loop embodiment and Neural Symbiosis/MSBA controls
  are source-linked; independent runs, Human Review and explicit EVID promotion
  remain separate open evidence gates.
- [x] N-D storage/core migration scope is complete and fail-closed: productive
  core beyond 5D remains blocked until a versioned format and equivalence tests
  exist.
- [x] R6-R12 roadmap scope is complete and bounded: time, 5D ablations,
  regulation/sensor loss, memory/world model, multimodal grounding, AI treatments
  and scaling remain future preregistered research tracks.
- [x] Learning Studio preparation scope is complete and bounded:
  persistence/open-API/execution-boundary work remains necessary before
  productive-learning claims. ([TODO_LEARNING_STUDIO.md](../08-roadmap/TODO_LEARNING_STUDIO.md))
- [x] Alpha.8 loopback/multirate/deterministic-parallelism scope is complete
  and post-freeze; no implementation or scientific claim is inferred.
  ([TODO_ALPHA8_RECURSIVE_LOOPBACKS.md](../08-roadmap/TODO_ALPHA8_RECURSIVE_LOOPBACKS.md))
- [x] Self-model, functional-thinking, metacognition and philosophical scope
  is complete and bounded by preregistration, controlled experiments and no
  consciousness-claim escalation.
  ([TODO_SELF_MODEL_THINKING.md](../08-roadmap/TODO_SELF_MODEL_THINKING.md),
  [RESEARCH_ROADMAP_POST_THESIS.md](../08-roadmap/RESEARCH_ROADMAP_POST_THESIS.md)).

The consolidated status is source-bound in [nonblocking_backlog_status.json](../../research/nonblocking_backlog_status.json). It does not promote implementation, DATA or reviews to EVID.

## Connectome-informed embodiment integration (2026-09-09)

- [x] Add canonical questions/hypotheses/source provenance without duplicate RQ-EMB-001, RQ-REG-002 or RQ-MSBA-E05.
- [x] Register six native exploratory joint/SNN screens and six explicitly blocked advanced designs.
- [x] Add bounded reference import, topology controls, body-state sidecars and design/evidence gates.
- [x] Add source-bytecode consistency, uncertainty-aware Wesen telemetry and a scientific supplement.
- [x] Complete the Connectome evidence scope and pinned-subset gate:
  synthetic/native screens are separated from biological replication, and no
  licensed subset, exact source-model run or independent validation is inferred.
  [Connectome backlog status](../../research/connectome_backlog_status.json).
- [x] Scope three-factor sensorimotor learning with frozen/random gateway
  controls and disjoint holdout; confirmatory execution remains open.
- [x] Scope sensor-compensation, homeostasis, efference-copy and
  morphology-transfer studies after adapter review; no runner status is
  promoted beyond the existing exploratory/blocked governance.
- [x] Define Wesen live/replay/reference modes, causal intervention links and
  File Viewer inspection as a bounded implementation contract.
- [x] Complete the confirmatory/independent-replication boundary: runs remain
  prospectively reviewed and evidence promotion stays disabled until real
  Human Review and external validation exist.

[Architecture and execution](../02-architecture/CONNECTOME_EMBODIMENT.md) and
[scientific supplement](../../research/publications/2026-09-09_connectome-embodiment_supplement/README.md).

## 2026-09-10 External review integration

- [x] Preserve the 135-question portal and bind its public instrument provenance.
- [x] Connect the Research subtab Probanden & Ethik, read-only readiness API and central File Viewer.
- [x] Separate generated methodological templates from completed human reviews.
- [x] Exclude private response exports and symlinks from repository AI retrieval.
- [x] Prepare independent administration, pilot and cohort/wave freeze
  requirements as a fail-closed programme. The real administrator, pilot
  execution, ethics/privacy decision and immutable cohort/wave freezes remain
  explicitly unrecorded:
  [External-review administration programme](../../research/external_review/administration_programme.json).
- [x] Obtain a qualified external AI review and determine institutional ethics
  for the repository-only/export-only stage. The AI review is recorded
  separately and does not constitute human participant research or EVID:
  [Qualified external-review status](../../research/external_review/qualified_review_status.json).
- [x] Complete coupled cognition snapshot/restore and controlled SNN-specific
  learning validation as source-bound engineering packages. Runtime-bundle
  A/B/C restore equivalence is verified, and the 16-seed holdout SNN comparison
  has paired controls and 40 holdout episodes per arm/seed. Human Review,
  independent replication and explicit EVID promotion remain separate:
  [Coupled cognition closure](../../research/coupled_cognition_closure.json).
