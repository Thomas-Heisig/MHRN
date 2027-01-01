# Clean edition: source-derived empty installation (candidate)

One maintained implementation, two derived distributions. Research continues to
preserve every existing experiment, result, evidence record and review. A Clean
edition has exactly the released implementation and research definitions, but
not the maintained installation's private instance state or inherited science
conclusions. Never create it by deleting files in the Research edition.

## Build and verification design

1. Confirm the final immutable source commit, reviewed release scope, and exact
   native runtime profile. Work on a separate machine/checkout. Run
   `python scripts/export_clean_template.py --repo /path/to/source --commit FULL_SHA --inventory --manifest /private/review.json`.
   Every candidate entry starts unapproved. The inventory reads Git blobs, not
   the working checkout. Excluded directories cannot be selected.
2. Review **each** retained blob for actual personal or protected content,
   inherited conclusions/datasets, credential strings, unsafe fixture data and
   authorization receipts. Explicitly approve only source, safe configuration,
   protocol/preregistration definitions, schemas, general manuals, bibliographic
   sources and fixtures. Retain all mandatory implementation and protocol
   files; if these mix definitions and findings, split them upstream before
   approving an export. An inventory is NOT a review or a publish approval.
   Add a verifiable release-review reference; `reviewed=true` is an explicit
   reviewer assertion, not cryptographic proof. A changed commit/blob requires
   new review. The source Research README is replaced by a neutral Clean README.
3. Run `python scripts/export_clean_template.py --repo /path/to/source --commit FULL_SHA --manifest /private/review.json --output /new/empty/edition`.
   Output must be a new directory outside the source checkout. Every approved
   byte is verified by SHA-256 against its immutable Git blob before the output
   exists. Scientific registry definitions are retained but claims/hypotheses
   become untested, active RQs open, answers null, evidence empty. Superseded
   governance definitions remain superseded. No historical run data, evidence
   identifiers, release gate/results, approvals, or Git history are inherited.
   The 11-stage scientific timeline preserves its stage order and scoring rubric
   but every score is null and displayed as “nicht bewertet”; no historical
   positive/negative result or evidence links are shown. The Research edition
   retains its original numeric render and data.
   Clean-only preregistration transformations retain design and prospective rules,
   reset inherited execution authority to false, strip historical authorization
   scopes and predecessor result fields; separate old freeze/attestation receipts
   are excluded. Fresh local freeze/authorization is required.
   Unknown registry schemas fail closed. Release identity is derived from the
   reviewed source metadata and current package version; only the bounded
   Pillow distribution policy is retained, no passed gate receipt.
4. Use the existing native security installer/guard and an exact supported
   builder/runtime profile to build and verify Pillow. Do not copy bare wheel
   files into the template or relax the ABI/libc, package pin, upstream license
   or security checks. The upstream official wheel payload and license remain
   byte-checked by the existing build/installer. Its local runtime receipt is
   generated on the target, not inherited from the author. Run the existing
   structural release-profile check; the scoped native profile is **not**
   global release authority.
5. On each supported platform, install into a new environment, start idle on
   loopback, verify page/API and empty experiment/review/model/archive records,
   new experiment preparation, new sandbox practice capability without writing
   scientific evidence, no inherited credentials or authorization, and honest
   unknown gate/CI status. Stop the disposable instance, inspect generated
   files, and hash every distribution file. The scientific batch gate must
   remain blocked until that installation has its own exact source freeze,
   permitted isolated output, fresh required verification and explicit
   authorization. No automatic experiments or access to the maintained
   installation. Publish the exact Clean artifact only after those checks.
6. Keep the release association (source commit, version, file hashes, platform
   and native-installer verification) outside scientific DATA/EVID. The
   template completion marker is written last; a failed write is an incomplete
   new directory, never a successful release. Do not redistribute an incomplete
   directory. The inventory and private review manifest are operator records,
   not publicly shipped.

## Existing dependencies and outstanding release requirements

- The existing Research edition mixes conclusions into registry YAML, generated
  reports, release metadata, and scientific publications. The source tree has
  mixed preregistration execution logs, run authorizations, old freeze/calibration attestations, and workflow aggregate histories; these are hard
  excluded. The docs/protocols selected for Clean need actual content review,
  not blanket path approval. New owner experiment data is excluded regardless
  of when merged. No scientific evidence or source freezes are rewritten in
  the maintained repository.
- Current protocol and registry catalogue preparation can be exercised without
  running experiments. The canonical batch control explicitly requires its own
  clean repository, global gate/CI, exact external frozen input and approved
  isolated root. Empty source distribution alone does not satisfy those
  conditions. The source must retain gate code rather than forging approvals.
- The known profile presently pins
  `Pillow==13.0.0+mhrn.cve2026137940.1` for explicitly limited Linux x86-64 and
  Windows AMD64 CPython 3.13 native builds. If scope or dependency versions
  change, update this export transformer through review, not unconditional
  fallback. Fresh native startup must be demonstrated on the final release.
- The Clean completion marker is a file/provenance record, not a signature, a
  security scanner, an assertion that manually reviewed content is infallible,
  a successful installation receipt, or permission to release. CI automation
  must bind the release to the externally approved review and the actual
  disposable installation smoke, and publish Research and Clean together only
  once both independently satisfy their respective gates.
