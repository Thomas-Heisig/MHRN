# Open Science & Research Network Integration

This file is the public routing map for MHRN research visibility. GitHub is the canonical software and research source: `develop` is the active integration line and `main` is the release-only public freeze line. External services are mirrors, registries, archives, review layers or discovery indexes; they must not silently change canonical DATA/EVID status.

## Status vocabulary

- **ACTIVE** — public MHRN identity or canonical route already exists and is represented in the repository.
- **CONFIGURED** — repository metadata is ready, but an external account action or public verification is still required.
- **HARVEST TARGET** — no manual duplicate deposit is normally required; discovery should follow DOI/ORCID metadata.
- **SUBMISSION TARGET** — use when a manuscript/reproducibility package is mature enough and platform scope is appropriate.
- **OPTIONAL DISCOVERY** — useful for reach, but not a source of scientific authority.

## Identity, archive, discovery and publication routes

| Service | Role | MHRN status | Required next action |
| --- | --- | --- | --- |
| GitHub | canonical code, protocols, experiment artefacts and version history | **ACTIVE** | integrate on `develop`; publish only green release freezes to `main` |
| Hugging Face MHRN | rolling source/model-card mirror | **ACTIVE** — workflow 52749540273 uploaded; public card verified | source files gated; do not treat gated file head as independently checked |
| Hugging Face MHRN-Space | rolling Docker dashboard/research UI mirror | **ACTIVE mirror, PAUSED runtime** — signed source head [b6dc6fc](https://huggingface.co/spaces/ThomasHeisig/MHRN-Space/commit/b6dc6fc2a0120cacd913c212f94f624805b2e44b) | no running demo or runtime verification; review stale retained files separately |
| Hugging Face MHRN-Research-Data | rolling research-tree discovery mirror | **ACTIVE** — signed head [2361a65](https://huggingface.co/datasets/ThomasHeisig/MHRN-Research-Data/commit/2361a65a213735f8efb7e65f5b73aebef7928572) | manifest matches published source commit; raw experiment DATA and immutable DOI deposits remain separate |
| ORCID | author identity and cross-service identity anchor | **ACTIVE author profile** — [0009-0002-9589-1872](https://orcid.org/0009-0002-9589-1872), verified concept DOI work | verify DOI auto-update permissions separately |
| OSF | author profile; potential future registrations/preregistrations | **ACTIVE author profile** — `https://osf.io/user/p34uq`; no public MHRN project verified | a separate project or registration must be established and verified before citing it as a protocol freeze |
| Zenodo | immutable software/data/preprint deposits and DOI minting | **ACTIVE** — latest verified Alpha.10 software archive [10.5281/zenodo.25866616](https://doi.org/10.5281/zenodo.25866616) | create separate DOI deposits for release-quality experiment datasets and suitable preprints; keep each record linked to its exact source/data freeze |
| DataCite | DOI metadata network | **ACTIVE** — verified [Alpha.10 record](https://api.datacite.org/dois/10.5281/zenodo.25866616), concept and previous versions | correct author and ORCID; verify future DOI metadata separately |
| OpenAIRE Research Graph | research-object aggregation and linking | **ACTIVE (Alpha.8 only)** — [verified exact DOI result](https://explore.openaire.eu/search/result?pid=10.5281%2Fzenodo.23437187) | Alpha.9 and other records pending independent verification; no invented funding |
| OpenAlex | scholarly graph / DOI and author discovery | **HARVEST TARGET** — [concept work located](https://openalex.org/W7213773565), unrelated namesake assigned | correction request submitted; verify correct ORCID assignment before claiming author |
| Semantic Scholar | paper and author discovery | **OPTIONAL DISCOVERY** — no eligible owned MHRN record found | claim/merge only exact owned results when indexed |
| Google Scholar | scholarly search and citation discovery | **OPTIONAL DISCOVERY** — no eligible owned paper identified | verify indexing and profile eligibility; no unrelated namesake claim |
| Software Heritage | source-code preservation | **ARCHIVAL TARGET** — [Alpha.6 snapshot verified](https://archive.softwareheritage.org/browse/directory/7b614351f5d4b29bcb990d563328881d27ac0385/) | latest release/current GitHub origin pending verification |
| arXiv | disciplinary preprints | **SUBMISSION TARGET** | submit mature papers when category/scope and endorsement requirements are satisfied |
| bioRxiv | life-science preprints | **SUBMISSION TARGET if scope fits** — broad current WIP is not primarily life-science research | defer until genuinely biologically grounded original model paper |
| NeuroLibre | executable reproducible neuroscience preprints | **HIGH-PRIORITY SUBMISSION TARGET** | prepare a dedicated NRP-compatible repository/package, public data archive and reproducible runtime |
| PCI / Peer Community In | open recommendation/peer-review layer for preprints | **SUBMISSION TARGET where a matching PCI exists** | submit an appropriate preprint to the relevant PCI and keep recommendation status separate from MHRN EVID |
| HAL | open scholarly repository / long-term dissemination | **OPTIONAL DEPOSIT TARGET** — independent-researcher eligibility unresolved | clarify actual affiliation/account requirements before appropriate deposit |
| ResearchGate | researcher-facing discovery/social dissemination | **OPTIONAL DISCOVERY** — eligibility unresolved | institution/department required; no invented affiliation or namesake claim |
| INCF Neurostars | researcher community/profile | **ACTIVE** — [verified author profile](https://neurostars.org/u/thomasheisig/summary) | no posts, review or replication claim |
| WorkflowHub | FAIR reproducible-workflow discovery | **CONFIGURED** — profile completion pending holiday downtime | check 4 January 2027, use pinned workflow package only |
| JOSS | research software review | **SUBMISSION TARGET** — future suitability only | separate formal software review from scientific evidence; no submission yet |
| institutional/conference proceedings | formal scientific dissemination | **SUBMISSION TARGET** | submit papers/posters where scope fits; list affiliation truthfully as independent researcher when applicable |
| specialist workshops/posters | direct community discovery | **OUTREACH TARGET** | prioritize SNN, neuromorphic, computational-neuroscience and reproducibility venues |
| direct researcher contact | targeted scientific communication | **OUTREACH TARGET** | contact authors whose work is directly used, linking one concrete result/protocol rather than a generic project pitch |

## Repository metadata surfaces

- `CITATION.cff`: GitHub citation and software-author metadata.
- `.zenodo.json`: Zenodo release-deposit metadata. Because both files exist, Zenodo's GitHub integration uses `.zenodo.json` for release metadata.
- `codemeta.json`: machine-readable software discovery metadata.
- `research-network-registry.json`: machine-readable visibility/status registry.
- `pyproject.toml`: package identity and project URLs.
- `INDEPENDENT_REPLICATION.md`: public replication invitation.
- `HF_MODEL_README.md`: generated Hugging Face source/model-card landing page.
- `HF_DATASET_README.md`: generated rolling research-data mirror landing page.
- `.github/workflows/sync-huggingface.yml`: self-provisioning Hugging Face publication fan-out from release-only `main`.
- `.github/ISSUE_TEMPLATE/independent_replication.md`: structured intake for replication reports.

## Publication object model

Do not make one GitHub software release masquerade as multiple scientific object types.

### Software releases

A normal MHRN software release represents a software version. When the Zenodo-GitHub connection is enabled for this repository, eligible GitHub releases can be archived as immutable software records with DOI/version metadata and downstream source preservation.

### Experiment datasets

An experiment dataset should be deposited as a **separate dataset/research object** when a DOI is required for that experiment. Its metadata should identify:

- experiment ID;
- RQ and hypothesis;
- preregistration;
- source-freeze commit;
- canonical DATA commit;
- software release/commit used;
- raw/processed data included;
- analysis code;
- claim boundary;
- Human Review / EVID / independent-replication status.

Do not tag every experiment as a new software version solely to obtain a DOI. That conflates software versioning with dataset identity.

### Preprints

Mature papers may be deposited as preprints and linked bidirectionally to their code/data DOI records. Working manuscripts must remain labelled as working manuscripts until intentionally released.

### Reproducible executable papers

For NeuroLibre, prepare a separate publication-ready reproducibility package with notebooks/MyST content, public data, a reproducible Binder-compatible runtime, bibliography and author metadata. NeuroLibre technical screening verifies the reproducibility package; it must not be recorded internally as scientific peer review unless a separate scientific review process actually occurred.

### External recommendation / review

PCI-style recommendations, journal peer review, conference review and independent replication are distinct events. Record each separately. None should be collapsed into a generic `reviewed=true` flag.

## Current replication targets

See [INDEPENDENT_REPLICATION.md](INDEPENDENT_REPLICATION.md) for the current open call covering:

- `EXP-S1-TEMP-ORDER-V2-20260919`
- `EXP-REC-002-CLEAN-R2-20260919`
- `EXP-SNN004-STDP-ASYM-R2-20260919`

## External visibility workflow

For each release-quality scientific object:

1. freeze code/protocol/data and verify green CI;
2. publish the correct object type (software, dataset, preprint, reproducibility package);
3. mint or record DOI;
4. include ORCID and bidirectional related identifiers;
5. verify propagation to DataCite/OpenAIRE/OpenAlex;
6. claim/merge Semantic Scholar and Google Scholar records after indexing;
7. preserve code in Software Heritage;
8. submit mature manuscript to arXiv/bioRxiv/HAL as scope allows;
9. submit central reproducibility paper to NeuroLibre when package requirements are met;
10. submit to a matching PCI or formal venue for external review/recommendation;
11. distribute the independent-replication call directly to relevant researchers and specialist communities;
12. record external responses, replications, reviews and contradictions without changing historical DATA.

## Account-side actions that cannot be encoded in Git

Repository metadata prepares the records, but these require the account owner or an external submission system:

- verify the Zenodo-ORCID account link and authorize DOI auto-updates where desired;
- publish separate Zenodo deposits/DOIs for release-quality experiment datasets and suitable preprints;
- create/finalize OSF registrations;
- authorize ORCID update permissions;
- verify/claim OpenAIRE, OpenAlex, Semantic Scholar, Google Scholar, HAL or ResearchGate records where user action is offered;
- satisfy arXiv account/category/endorsement requirements and submit a manuscript;
- submit to bioRxiv where within scope;
- submit a NeuroLibre reproducibility package and complete technical screening;
- submit to a relevant PCI or conference/journal;
- send direct researcher outreach.

No repository file should claim these actions are complete until the public record can be verified.

## Verification after publication

For every new DOI/preprint/external review:

1. confirm title, authors and ORCID;
2. confirm resource type;
3. confirm GitHub/source-freeze/data links;
4. add DOI/external identifier back to canonical metadata;
5. verify discovery in relevant scholarly graphs;
6. merge duplicate author-paper records when possible;
7. record review/recommendation/replication status as its own provenance object;
8. never infer Human Review, EVID or independent replication from indexing, downloads or citations alone.


## Active external work tracking

The complete checked and unchecked operational checklist from [issue #168](https://github.com/Thomas-Heisig/MHRN/issues/168), including profiles, archive/discovery statuses, replication leads and 2027 workshop deadlines, is maintained in [the canonical TODO](docs/08-roadmap/TODO.md#open-science-and-research-visibility--issue-168-migration-2026-12-30). A checked profile or evaluation is not any form of scientific completion. Alpha.10 is the latest scoped software release; 0.7.0-alpha.1 remains a release candidate without a version DOI; no manuscript or dataset DOI, peer review or independent replication is implied.
