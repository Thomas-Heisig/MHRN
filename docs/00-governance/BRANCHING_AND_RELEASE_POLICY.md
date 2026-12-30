# Branching and Release Policy

**Effective:** 21 September 2026  
**Repository:** `Thomas-Heisig/MHRN`

## Purpose

MHRN uses `main` as a release line, not as a general development branch. This preserves a clean public state for visitors and keeps release commits, source freezes, publication metadata and scientific provenance easy to audit.

## Canonical branch model

```text
feature/*  fix/*  research/*  chore/*
                  ↓
               develop
                  ↓
              release/*
                  ↓
                 main
```

### `develop`

`develop` is the integration branch for ongoing work:

- engineering changes;
- research tooling;
- new experiments and protocols;
- documentation;
- publication drafts;
- frontend/dashboard changes;
- maintenance and cleanup.

Normal Pull Requests target `develop`.

### `release/*`

A `release/*` branch is cut from a green `develop` state when a public release is being prepared.

A release branch may contain only release preparation such as:

- version updates;
- release notes;
- citation and Zenodo metadata;
- final generated publication metadata;
- final compatibility fixes required for the release.

It must not become a parallel development branch.

### `main`

`main` is the public release line.

Only Pull Requests from `release/*` may target `main`.

Direct development on `main`, force pushes, history rewrites and unreviewed automation writes are outside project policy.

## Release readiness contract

A release may merge to `main` only when all applicable conditions are satisfied:

1. full Continuous Integration is green;
2. the aggregate `ci-status` job is green;
3. Release Policy is green;
4. scientific/publication integrity workflows relevant to the changed paths are green;
5. tracked working tree is clean;
6. no unresolved merge markers or generated drift;
7. release metadata is internally consistent;
8. release notes describe the actual source state;
9. DATA/EVID status is not promoted by release mechanics;
10. release tag and source-freeze commit are recorded after publication.

A release or DOI never substitutes for Human Review or independent replication.

## Source-bound verification refresh

`Verification Refresh` runs the actual baseline and determinism generators only
for a successful, completed `Continuous Integration` **push** run on the
current `develop` head in this repository. A pull-request run, fork, cancelled
or failed job, older source, or newer CI attempt cannot authorize a refresh.
Every required CI job, including security and the aggregate `ci-status` job,
must have succeeded; only the declared opt-in `large-storage` job may be skipped.

The refresh checks the same completed CI run both before testing and afterward,
records its run ID, attempt, source SHA and per-job results separately from its
own verification run, and refuses to publish if `develop` advanced. Only the
native verification artifacts and test baseline may be committed, without a
force push. The dashboard rejects historical self-reported refresh status as
current full-CI provenance; the historical proof files are retained. For a
temporary platform-specific backport, the actual installed runtime receipt is
recorded separately; a passed Linux technical CI and scientific verification
remain distinct from global deployment/package approval. The latter remains
not ready while supported installation platforms are unverified.

During the develop-first rollout, the automatic `workflow_run` trigger becomes
active when this workflow definition reaches the default branch. For the first
refresh beforehand, dispatch `Verification Refresh` explicitly on **develop**
with the actual completed successful develop-push `ci_run_id`; a PR check ID or
an earlier source cannot be substituted. A passed verification gate is not an
exception to the release-branch policy or scientific review requirements.

The reusable isolated-experiment workflow accepts only reviewed runner,
verifier and regression-test tuples tied to exact preregistration bytes.
Already persisted DATA is verified without rerunning the archived experiment.
New execution requires the clean current `develop` checkout, an authentic
source-bound CI receipt revalidated against GitHub and an explicitly globally
ready gate before running and again before uploading a new bundle. Workflow
inputs are not interpolated into shell commands. Other preregistrations must be
registered deliberately, rather than executed by arbitrary paths. Experiment
workflows do not overwrite full-CI release provenance with their own run status;
historical DATA and review records remain intact.

## Emergency fixes

A production/release emergency starts from `main` on a branch such as:

```text
fix/hotfix-...
```

The fix is first merged into `develop`. A new `release/*` branch is then cut and follows the normal release gate back to `main`.

This prevents `develop` from silently missing hotfix history.

## Automation policy

Automation may generate artefacts or changes on `develop` or dedicated automation branches.

New automation must not write directly to `main`.

Preferred automation path:

```text
automation branch
       ↓
Pull Request to develop
       ↓
checks
       ↓
merge
```

Release automation may create tags/releases only after the exact source freeze has satisfied the release contract.

## Scientific provenance

MHRN uses source commits and release tags in experiment, publication and evidence provenance. Protecting `main` and release tags is therefore part of research integrity.

Historical experiment DATA, reviews and EVID artefacts are never rewritten merely to make a release cleaner.
