# Multi-Scale Homeostatic Recurrence Network (MHRN)

**A research programme on adaptive recurrent spiking neural systems, causal function and reproducible evidence**

*Mehrskaliges homöostatisches Rekurrenznetzwerk – Forschungsprojekt mit offenen, überprüfbaren Fragestellungen*

[![Release CI](https://github.com/Thomas-Heisig/MHRN/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Thomas-Heisig/MHRN/actions/workflows/ci.yml)
[![Develop CI](https://github.com/Thomas-Heisig/MHRN/actions/workflows/ci.yml/badge.svg?branch=develop)](https://github.com/Thomas-Heisig/MHRN/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Thomas-Heisig/MHRN?include_prereleases&label=release)](https://github.com/Thomas-Heisig/MHRN/releases)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![Publication](https://img.shields.io/badge/publication-1.8_WIP-blue.svg)](research/publications/CURRENT.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0002--9589--1872-A6CE39?logo=orcid&logoColor=white)](https://orcid.org/0009-0002-9589-1872)
[![OSF author profile](https://img.shields.io/badge/OSF-author%20profile-2CB9F1?logo=osf&logoColor=white)](https://osf.io/user/p34uq)
[![Hugging Face](https://img.shields.io/badge/Hugging%20Face-ThomasHeisig%2FMHRN-FFD21E)](https://huggingface.co/ThomasHeisig/MHRN)
<!-- zenodo-doi-badge:start -->
[![DOI](https://zenodo.org/badge/1335973891.svg)](https://zenodo.org/badge/latestdoi/1335973891)
<!-- zenodo-doi-badge:end -->

[Scientific state](research/CURRENT_SCIENTIFIC_STATE.md) · [Manuscript](research/publications/CURRENT.md) · [Research programme](research/README.md) · [Independent replication](INDEPENDENT_REPLICATION.md) · [Quick start](#quick-start)

## Version and installation paths

| Scope | Current status |
| --- | --- |
| Latest published software | [v0.6.0-alpha.10](https://github.com/Thomas-Heisig/MHRN/releases/tag/v0.6.0-alpha.10), [version DOI 10.5281/zenodo.25866616](https://doi.org/10.5281/zenodo.25866616), exact source `9411537cb83c67419003620b800a8afca039dc2c`. |
| Current source candidate | **0.7.0-alpha.1**, [release register](releases/current.json); not a published release and no version DOI. |
| Research workspace | Research data, review decisions and local experiments. Local source-bound verification and protocol authorization are distinct from public release approval. |
| Clean distribution | Empty-start software template; no experimental results or private research data. |

For a reproducible installation use the published tag. For development select the appropriate branch explicitly and check its exact commit and gates. A rolling mirror or a green local test is not a new release.

## Why MHRN exists

**Can a recurrent spiking neural system acquire a verifiable function through its own internal adaptation, and can we reliably identify which mechanisms caused that function?**

MHRN is an experimental research framework and an evolving scientific investigation of this question. It combines time-dependent neural dynamics, recurrence, local synaptic plasticity, homeostatic regulation, structural change, persistent state and controlled sensorimotor interfaces. The scientific objective is not to accumulate features or declare an artificial brain complete, but to establish—or refute—specific causal relationships between these mechanisms and observable functions under controlled conditions.

The project also studies the reliability of its own research process. How should source provenance, experiment design, AI-assisted work, negative results, human judgement and independent replication be organised so that a result can legitimately support a bounded scientific claim? This second research axis is developed in the manuscript *Recursive Epistemics / Rekursive Epistemik*.

> **Scientific boundary.** MHRN makes no claim of AGI, consciousness, sentience, biological equivalence, a proven general advantage of five-dimensional organisation, or a functioning autonomously learned logical gate. A software component, a passing test, a registered experimental design or a publication DOI is not in itself evidence for any of these claims.

The [scientific improvement programme](docs/08-roadmap/SCIENTIFIC_IMPROVEMENT.md) prioritizes external replication, portable installation, prior-art assessment and reference calibration. The [initial observation API](docs/03-dashboard/OBSERVATION_API.md) documents a limited read-only subset; neither software tests nor API coverage establish scientific evidence.

## Scientific concept

The primary adaptive system is a recurrent sparse spiking neural network (SNN). Neurons and synapses have explicit dynamic states, events occur in time, and the defined learning rules can alter state or connectivity. Establishing causal ownership of a function requires controlled interventions and a fixed measurement contract, not simply observing changed activity or weights.

The model distinguishes three aspects that are often conflated:

1. **Address space** — currently a five-coordinate representation (`5D`) for candidate geometry and organisation. Five coordinates do not imply five physical spatial dimensions or greater intelligence.
2. **Materialised network** — the actual graph, recurrent connectivity, weights, delays and resource constraints generated from explicitly defined rules.
3. **Dynamic state and learned function** — the realised time-dependent neural activity, adaptation and observable outputs. Any benefit attributed to geometry must survive matched graph, resource and experimental controls.

The architecture therefore allows meaningful ablations: what changes when recurrence, a learning rule, homeostasis, geometry, a gateway or a feedback path is removed, compared with appropriately matched sham, frozen, randomised or alternative controls?

```text
Controlled environment / digital or sensory input
                    |
          Explicit encoder and gateway
                    |
       +------------v-------------------+
       | Adaptive recurrent spiking core |
       | states, weights, delays, events |
       | plasticity and regulation      |
       +------------+-------------------+
                    |
        Fixed output / action decoder
                    |
          Observed outcome and feedback

      External language models / tools / exact digital payloads
                -> separately governed interfaces
```

A gateway controls communication between subsystem boundaries. Passing events through a gateway is not equivalent to learning a function. Likewise, storing a state is not automatically functional memory, and a one-step predictor is not by itself a world model. External language models, retrieval, advisors and peripheral networks may support the system, but their performance must not be attributed to the neural core without a causal isolation experiment.

The technical model and the research questions are described in [Architecture](docs/02-architecture/ARCHITECTURE.md), the [research roadmap](docs/08-roadmap/RESEARCH_ROADMAP.md), and the [current manuscript](research/publications/CURRENT.md).

## Research programme and present scientific questions

On the reviewed 29 December 2026 source snapshot, the project contains **127 canonical research questions**, **9 separately maintained philosophical questions**, **155 registered hypotheses**, and **19 registered claims** (including philosophical claims). Historical design questions and earlier exploratory hypotheses also remain in their explicitly identified sources. These counts describe the research catalogue, not the number of completed experiments or established findings. The human-defined eleven-direction research map remains source-bound and must not be inferred from stages, chapter numbers or convenient summaries; its [registry](research/registry/directions.yaml) explicitly records that distinction.

| Research strand | Examples of the questions being investigated |
| --- | --- |
| Neural dynamics | Under specified conditions, do individual neurons and recurrent networks exhibit reproducible temporal behaviour? |
| Learning and homeostasis | Can local plasticity and regulation produce a causally attributable improvement that survives disjoint tests, appropriate controls and perturbation? |
| Structure and geometry | Does a defined topological or dimensional organisation offer a measurable benefit under matched network and resource constraints? |
| Functional gateways | Can adaptive neural components acquire useful, testable functions and transfer them, independent of external computation or target leakage? |
| Embodiment and integration | Does closed-loop sensorimotor interaction improve specified behaviour relative to open-loop or ablated controls? |
| Memory, prediction and world models | Which mechanisms contribute to retention, generalisation, action-conditioned prediction and decision benefit? |
| Acceleration | Under which frozen conditions are CPU and CUDA implementations semantically equivalent? |
| Scientific method, ethics and philosophy | Can research provenance, causal attribution, responsibility, corrigibility, safe interruption and epistemic criteria be evaluated without overstating selfhood or consciousness? |

These are explanatory groups, not a renumbering or replacement of registered goals. The exact RQ/H/CLAIM definitions, limitations and protocol bindings remain authoritative in the [research registries](research/registry/), [protocol catalogue](research/protocols/), [preregistrations](research/preregistrations/) and [research register](research/publications/2026-09-17_recursive-epistemics_v1.8/RESEARCH_REGISTER.md).

### What has been established, and what remains open?

The evidence below is deliberately stated at the level supported by the relevant artefacts. The current [EVID registry](research/registry/evidence/) contains 19 retained records; repeated historical records describing the same underlying experiments are not 19 independent replications. For limitations and original evidence, read the linked records rather than treating this README as an evidence authority.

| Research outcome | Bounded finding | Explicit limitation |
| --- | --- | --- |
| State restoration and serialization | Historical `EXP-DET-0001` / `EXP-STOR-0001` support tested restart/restore and B5D-roundtrip contracts in repeated legacy EVID records `01–16`. | Two underlying experimental lines; not independent replications or biological evidence. |
| Single-neuron model conformance ([EVID-2026-18](research/registry/evidence/EVID-2026-18.json)) | Internal promotion replication of scoped Izhikevich/LIF model contracts against the external reference, including refractory mapping. | Local transition/threshold/reset scope; the historical negative free-trajectory result remains. Independent authorship replication is outstanding. |
| Topology and propagation ([EVID-2026-19](research/registry/evidence/EVID-2026-19.json)) | Six topology conditions, 64 neurons and 246 edges; internal replication on 20 fresh paired seeds reproduced the bounded propagation and latency result. | No general 5D superiority; null contrasts and activation saturation retained. No learning or scaling claim. |
| Temporal-order classification ([EVID-2026-20](research/registry/evidence/EVID-2026-20.json)) | Six-neuron, two-channel task with a frozen decoder; 20 fresh paired seeds, 120 runs; intact forward/reverse median accuracy 1.0 versus 0.0 for identity-destroyed control. | Perfect-score saturation; simultaneous classification is a separate task-adequacy control. No acquired logic, memory, general temporal reasoning or independent replication. |
| Semantic memory / replay ([historical Stage-6 balance](research/publications/2026-09-15_recursive-epistemics_v1.7/STAGE6_CL001_CL003_BALANCE.md)) | CL-001 showed a mechanism result against its naive baseline; CL-002 and CL-003 did not confirm the preregistered additional semantic-over-matched-raw-replay benefit. CL-003 includes 84 runs, a positive non-random-structure contrast, and a recorded [human interpretation review](research/experiments/EXP-S6-SEM-CL-003/results/results.json.review.json). | CL-003 remains DATA-only (`accepted_as_interpretation`), not accepted EVID. No general rejection of compression or automatic authorisation of a next campaign. |
| 5D-specific advantage, efficiency | Stronger hypotheses remain open. The old 5D test was inadequate for the specific geometry claim; the Stage-1 efficiency preregistration failed its recruitment-matching calibration gate. | The missing evaluation is **not tested**, not a negative result about the stronger hypothesis. A prospective matched design and valid freeze are required. |

The [current scientific state](research/CURRENT_SCIENTIFIC_STATE.md) documents the detailed progression. Its scoped maturity figures (Stage 0: 92.5%; Stage 1: 85%) describe a particular project-internal contract, not intelligence or overall scientific completion. `EVID-2026-17` remains retired under the evidence validity contract; its identifier must not be reused. No new EVID follows from a README revision, software release or successful CI.

### Next falsifiable milestone: a learned neural function

An additional research direction is to test a small learned `AND`/`OR` function on the CPU, followed by a separate `XOR` study if the preceding evaluation warrants it. This is a proposed additional function test—not a replacement for existing RQs and not a newly registered or authorised experiment. Boolean classification by SNNs is established prior art; see, for example, [Bohte, La Poutré & Kok (2000), temporal XOR](https://ir.cwi.nl/pub/4369). The contribution sought here is the causal and reproducible verification of a function in **MHRN's own neural architecture**.

The crucial distinction is between learning a relation and merely returning a target supplied by an encoder, external tool or reward channel. A valid test must freeze the learned state and independent output decoder, disconnect the target and reward channels during evaluation, test every logical input combination on disjoint timing/order conditions, and compare multiple seeds against untrained/frozen, randomised and target-destroyed controls. A hand-coded reference can check task implementation but cannot stand in for the neural output. Failure or an inconclusive outcome is scientifically informative.

The existing [gateway plasticity protocol](research/preregistrations/PREREG-GW-PLASTIC-FUNCTIONAL-R1.json) investigates reward-weighted event acceptance under controlled conditions. It is not a Boolean-output test and its [freeze record](research/preregistrations/PREREG-GW-PLASTIC-FUNCTIONAL-R1.freeze.json) remains separately authoritative. The existing gateway questions, protocols and all other scientific goals are preserved. A new task, independent decoder, proposed criteria and genuine source-bound freeze would be required before this additional study runs.

Only after a scoped CPU function is established should the same frozen learned state be tested as CUDA inference. Canonical CUDA-native learning is a further, separate research and implementation challenge.

## CPU, CUDA and engineering verification

CPU execution, controlled state transitions and selective learning mechanisms are available as research infrastructure. The [29 December 2026 hardware report](docs/canonical/HARDWARE_ACCEPTANCE_2026-12-29.json) separately documents actual physical RTX 3060 verification: Wave-4 D1/D2, a Builder D3c bridge and scoped Frozen Environment FE-3 CPU–CUDA D3c trajectory parity. This is a meaningful engineering result within the tested contract; it is not proof of general neurocomputational equivalence, a learned logical function or a measured speedup.

The [canonical CUDA backend contract](docs/canonical/CUDA_BACKEND.md) explicitly distinguishes D1 exact ordered event parity, D2 continuous-state compatibility within its declared tolerance, and D3 causal environment trajectory scope. The full recurrent/plasticity hardware matrix was not executed in that acceptance. CUDA plasticity is recorded as `NON_CANONICAL_DRAFT` with `ALIGNMENT_PENDING` learning semantics. A physical benchmark or existing kernel cannot establish untested rules, biological equivalence or scientific evidence.

### Engineering and scientific maturity are separate

Two independent progress dimensions are maintained:

- **Engineering maturity:** correct implementation, testing, state restoration, interface and resource contracts, reproducible execution, hardware compatibility.
- **Scientific maturity:** a precise registered claim, adequate prospective design, valid source-bound DATA, human review, well-defined evidence decision and appropriate independent replication.

The 29 December test-baseline artefact [`tests/test_baseline.json`](tests/test_baseline.json) records 2,382 passed, 75 skipped and zero failed tests on its explicitly tested source commit (`48900810c3eff0088768a063d305061ae642d2a8`). It includes host-dependent and opt-in exclusions; it is not a promise that every later commit or physical CUDA configuration was tested. CI badges, [release record](releases/current.json), and [verification contract](docs/05-quality/RESEARCH_INTEGRITY_GATE.md) carry their own scopes. A later source change requires fresh applicable verification, not a manually rewritten green status.

## How a claim becomes evidence

```text
Registered question and hypothesis
     -> adequate preregistration and authorised source freeze
     -> controlled execution on declared seeds and operating envelope
     -> recorded DATA with complete provenance and validity
     -> analysis, negative findings, limitations and human review
     -> explicit EVID decision (never automatic)
     -> constrained claim and independent replication where applicable
```

Exploratory observations, rejected or invalid runs, null and negative findings, previous editions and data artefacts are retained. The scientific question and its acceptance rule may not be changed after inspecting results to make a run appear successful. A software gate is not a scientific experiment freeze, and neither a dashboard projection nor a generated report replaces a primary artefact. The relevant source, configuration, seed and DATA digests must match the declared scope.

- [Research integrity and attribution](research/INTEGRITY_AND_ATTRIBUTION.md)
- [Seed DATA contract](research/specifications/SEED_DATA_CONTRACT.md)
- [Document governance](docs/00-governance/DOCUMENT_GOVERNANCE.md)
- [Independent replication invitation](INDEPENDENT_REPLICATION.md)

AI assistance materially supports coding, research leads, criticism, test design, review suggestions and writing. Its contribution provenance is part of the methodological research programme. **AI output is neither formal authorship nor source/evidence authority.** Thomas Heisig retains scientific and publication responsibility; AI systems do not automatically change canonical neural state, experiment DATA or accepted EVID. Normative safety and philosophical hypotheses remain distinct from empirical measurements and do not become consciousness claims.

## Scientific publication and citation

**Separate editorial review candidate (not the current edition):** [proposed eleven-part reading edition](research/publications/2026-12-29_recursive-epistemics_revision-candidate/README.md), [complete question roadmap](research/publications/2026-12-29_recursive-epistemics_revision-candidate/RESEARCH_ROADMAP.md) and [additional gate protocol proposal](research/publications/2026-12-29_recursive-epistemics_revision-candidate/GATE_PROTOCOL_PROPOSAL.md). These files are a human-reviewable draft only; the official publication pointer and scientific status are unchanged.

**Reader revision (editorial draft, 30 December; contextual update 1 January):** [overview and three reading paths](research/publications/2026-12-30_mhrn-reader-revision/README.md), [complete topic index](research/publications/2026-12-30_mhrn-reader-revision/THEMENREGISTER.md) and [separate dated result update](research/publications/2026-12-30_mhrn-reader-revision/NACHTRAG_2027-01-01.md). Original editions, registered evidence and live publication selection remain unchanged. The V38 archive count is historical, not the current campaign counter.

<!-- publication-current-1.8 -->
The scientific work is documented in *Recursive Epistemics / Rekursive Epistemik*, **Edition 1.8 WIP**. Its eleven-part structure integrates the research genealogy, technical concept, empirical programme, infrastructure, epistemology, authorship, ethics, synthesis and open research. This is a scientific working manuscript, not software version 2.0, a peer-review certificate or an evidence decision.

Publication lineage: 1.8 current WIP → 1.7 predecessor → 1.5 frozen empirical baseline.

- [Current manuscript and edition index](research/publications/CURRENT.md)
- [Scientific balance and original seven synthesis claims](research/publications/2026-09-17_recursive-epistemics_v1.8/SCIENTIFIC_BALANCE.md)
- [Sources and literature](research/publications/2026-09-17_recursive-epistemics_v1.8/REFERENCES.md) · [Complete source inventory](research/publications/2026-09-17_recursive-epistemics_v1.8/SOURCE_INDEX.md)
- [Original and predecessor editions](research/publications/README.md) · [Frozen 1.5](research/publications/FROZEN_V1.5.md) · [Prior research map](research/publications/2026-09-17_recursive-epistemics_v1.8/PRIOR_WORK_MAP.md)
- [Paper offshoots and publication routes](research/paper_offshoots/README.md)

### Research identity and open-science routes

| Research object | Resource and scope |
| --- | --- |
| Source code | [GitHub — Thomas-Heisig/MHRN](https://github.com/Thomas-Heisig/MHRN) — canonical source/history |
| Published software | [v0.6.0-alpha.10](https://github.com/Thomas-Heisig/MHRN/releases/tag/v0.6.0-alpha.10), published scoped source/native-installer pre-release tag `9411537cb83c67419003620b800a8afca039dc2c`; [release record](releases/v0.6.0-alpha.10.json); [historical Alpha.9](releases/v0.6.0-alpha.9.json) and [Alpha.8](releases/v0.6.0-alpha.8.json). Global unrestricted distribution remains blocked. |
| Software archive | [Zenodo v0.6.0-alpha.10](https://zenodo.org/records/25866616), [version DOI 10.5281/zenodo.25866616](https://doi.org/10.5281/zenodo.25866616), [concept DOI 10.5281/zenodo.22860682](https://doi.org/10.5281/zenodo.22860682); previous [Alpha.9](https://doi.org/10.5281/zenodo.25792552), [Alpha.8](https://doi.org/10.5281/zenodo.23437187), [Alpha.7](https://doi.org/10.5281/zenodo.23138847) |
| Scientific manuscript | [Publication citation metadata](research/publications/2026-09-17_recursive-epistemics_v1.8/CITATION.cff); separate publication DOI pending |
| Research data | [Rolling research-data mirror](https://huggingface.co/datasets/ThomasHeisig/MHRN-Research-Data), not an immutable experiment DOI deposit |
| Researcher identity | [Thomas Heisig, ORCID 0009-0002-9589-1872](https://orcid.org/0009-0002-9589-1872) |
| Open science | [OSF author profile](https://osf.io/user/p34uq) (no public MHRN OSF project verified) · [Research network registry](research-network-registry.json) · [Hugging Face source mirror](https://huggingface.co/ThomasHeisig/MHRN) · [Dashboard Space (runtime paused)](https://huggingface.co/spaces/ThomasHeisig/MHRN-Space) |

Cite the software, scientific manuscript and individual frozen dataset as distinct artefacts. Consult [CITATION.cff](CITATION.cff), [open-science information](OPEN_SCIENCE.md) and [third-party attribution](THIRD_PARTY_NOTICES.md) for precise version-bound metadata. The published software DOI, release mechanics and rolling mirrors do not confer scientific evidence or external peer review.

## Quick start

MHRN is open-source research software, not a finished medical, behavioural or general-intelligence product. Python **3.11+** is required. The CPU path is the simplest starting point; optional reference comparisons and physical CUDA tests have additional requirements. Installing the software and interacting with the Playground does not authorise a scientific experiment.

```bash
git clone --branch v0.6.0-alpha.10 https://github.com/Thomas-Heisig/MHRN.git
cd MHRN
python -m venv .venv
```

**Temporary security freeze:** MHRN's full source installation currently accepts only the native Pillow backport `13.0.0+mhrn.cve2026137940.1`. This deliberately blocks ordinary stock-wheel resolution. The verified temporary installation contract is x86-64 Linux / Windows, CPython 3.13 (native compiler and matching headers required); other environments remain unverified and must wait for the independently verified official fixed dependency. See the [security backport contract](scripts/security/pillow_backport/README.md).

Linux x86-64 (matching CPython, C compiler, `patch`, `readelf`):

```bash
source .venv/bin/activate
python -m pip install --upgrade "pip>=26.2"
export BACKPORT="$(mktemp -d)"
python -I scripts/security/pillow_backport/calibrate.py install --output "$BACKPORT"
export PIP_CONSTRAINT="$BACKPORT/pillow-constraint.txt"
python -m pip install -e ".[dev]" pip-audit
python -I scripts/security/pillow_backport/calibrate.py verify --output "$BACKPORT"
```

Windows x64 PowerShell (matching CPython and MSVC C++ build tools):

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade "pip>=26.2"
if ($LASTEXITCODE -ne 0) { throw "Secure pip upgrade failed" }
$env:BACKPORT = Join-Path $env:TEMP ("mhrn-pillow-" + [guid]::NewGuid().ToString())
python -I scripts/security/pillow_backport/calibrate.py install --output $env:BACKPORT
if ($LASTEXITCODE -ne 0) { throw "Frozen Pillow installation failed" }
$env:PIP_CONSTRAINT = Join-Path $env:BACKPORT "pillow-constraint.txt"
python -m pip install -e ".[dev]" pip-audit
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed" }
python -I scripts/security/pillow_backport/calibrate.py verify --output $env:BACKPORT
if ($LASTEXITCODE -ne 0) { throw "Frozen Pillow verification failed" }
.\start.ps1 -DashboardHost 127.0.0.1
```

Direct Python startup on the local operator Dashboard:

```bash
python -m src.main --config configs/poc_alpha5_live.yaml --dashboard-host 127.0.0.1 --dashboard-port 8767
```

Open <http://127.0.0.1:8767/> on the same host if that port is free. The dashboard starts idle; explicit operator control is required to run the simulation. The Windows wrapper's default trusted-LAN binding differs from the loopback example above. **Do not expose the operator, research or file-management dashboard directly to the public Internet.** The configuration may initialise local runtime artefacts and optional local AI components. Read the [dashboard guide](docs/03-dashboard/DASHBOARD.md), [launcher](scripts/mhrn_launcher.py) and [SECURITY.md](SECURITY.md) before networking it or running long workloads.

### Verification and optional dependencies

```bash
python -m pytest -m "not slow"
python -m pytest -m "slow"
python -m mypy src/
python -m pyright
python -m black --check src tests scripts
python -m ruff check src tests scripts
python -m pre_commit run --all-files
```

With the same `PIP_CONSTRAINT` active, for optional Brian2 comparisons use `pip install -e ".[empirical]"` (pinned Brian2 2.10.1). Optional analysis, documentation and browser dependencies are defined in [`pyproject.toml`](pyproject.toml). Physical hardware, external-reference and large-storage tests have specific opt-in and resource prerequisites. Inspect those contracts before running. The CI status reflects applicable tests, not automatic scientific evidence or experimental execution permission.

### Exploratory Playground

The Playground is a deliberately **non-canonical workbench** inside the normal repository. It includes PAN reference learning, switchable event/tick/hybrid execution, persistent in-process state, closed-loop builder, live sandbox and bounded CUDA preflight. Existing Python users can use `from mhrn_playground import Playground`. The selectable CUDA capacity profile is a design target; unimplemented register-native kernels, PTX-native gates and CUDA Dynamic Parallelism are not benchmarked capabilities. Event/tick trajectories are not claimed to be equivalent.

The Playground supports optional long-running strategy-learning exercises with checkpoints, such as the documented [PAN night run](docs/playground/PAN_NIGHT_RUN.md). These are resource-consuming engineering experiments, not automatic scientific DATA or EVID. Useful observations can become `DRAFT_IDEA_NOT_PREREGISTERED` candidates only; any later scientific test requires a new registered and authorised protocol.

See [PAN architecture](docs/playground/PAN_COMPLETE_ARCHITECTURE.md), [Playground documentation](docs/playground/), [research guide](research/README.md) and [canonical acceleration contracts](docs/canonical/README.md).

## Repository and contribution workflow

| Directory | Role |
| --- | --- |
| `src/` | SNN runtime, learning, homeostasis, structural plasticity, storage, embodiment, research machinery and operator interface |
| `configs/` | Runtime and experimental configurations |
| `research/` | Questions, hypotheses, protocols, experiments, DATA/EVID, literature, reviews, manuscript and scientific roadmap |
| `docs/` | Technical and scientific documentation, governance and architecture |
| `tests/`, `scripts/` | Regression tests, verification, governance checks and tooling |
| `releases/` | Version-bound release metadata |

The project follows a release-oriented branch policy: feature/fix/research branches integrate into `develop`; explicit `release/*` branches promote verified states into `main`. Force-pushes and history rewrites of `main` are outside project policy. See [Branching and release policy](docs/00-governance/BRANCHING_AND_RELEASE_POLICY.md), [Contribution guide](CONTRIBUTING.md), [Engineering roadmap](docs/08-roadmap/ROADMAP.md), [Scientific maturity roadmap](docs/08-roadmap/SCIENTIFIC_MATURITY_ROADMAP.md) and [Changelog](CHANGELOG.md). Scientific issues and independent replication attempts—including failures—are welcome via [GitHub Issues](https://github.com/Thomas-Heisig/MHRN/issues) and the [replication invitation](INDEPENDENT_REPLICATION.md).

[Documentation index](docs/README.md) · [Research index](research/README.md) · [Publication catalogue](research/publications/catalog.json) · [Privacy](PRIVACY.md) · [Public imprint](public_imprint.json) · [Project identity](project_identity.json) · [Naming](NAMING.md)

## Deutsche Kurzfassung

MHRN untersucht, ob ein rekurrentes spikendes neuronales Netz durch seine eigenen Lernmechanismen konkrete Funktionen erwerben kann, und wie sich deren Ursache nachvollziehbar prüfen lässt. Bisher sind klar begrenzte Befunde zur Zustandswiederherstellung, Einzelzell-Konformität, Topologie und Zeitordnung registriert. Die Fragen nach lernenden Funktionsgattern, möglichem Vorteil der 5D-Organisation, Gedächtnis, verkörperter Handlung, fortgeschrittener Kognition und vollständiger CUDA-Lernsemantik bleiben offen. Der nächste zusätzliche Funktionsnachweis soll zunächst auf der CPU erfolgen; alle bestehenden Forschungsziele bleiben bestehen. Die Manuskriptlinie *Rekursive Epistemik* untersucht parallel, wie wissenschaftliche Erkenntnis im KI-assistierten Entwicklungs- und Forschungsprozess verlässlich geprüft und begrenzt werden kann.

## License

MHRN software is provided under the [MIT License](LICENSE). External dependencies, quotations, source material and research artefacts retain their documented attribution and applicable rights; see [third-party notices](THIRD_PARTY_NOTICES.md). Cite the exact software version via [CITATION.cff](CITATION.cff) when using the implementation.
