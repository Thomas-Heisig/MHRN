# Registered experiment reproduction and separate engineering stress campaign

## Scope and permissions

The registered dashboard batch is a **globally verified workflow**, not a runtime
controller. The registered catalog contains 97 operational protocols over 95
research questions; 32 additional RQs have no registered binding on this exact candidate, and four registered bindings are separately blocked by actual governance (CONN-001; EMB-003/007/008). The catalog calculates these counts rather than assuming a static total. Three distinct RQ-GW-001 bindings are retained. The selection
must use protocol IDs, never a generic tick job as a proxy for an unimplemented
experiment. Conceptual audits and boundary audits are not native SNN evidence.
A completed execution is not evidence; negative valid results remain results,
whereas failed/invalid observations remain diagnostic records only.

The guarded batch requires an explicitly provisioned independent research
workspace outside the clean source checkout (operator sets MHRN_ISOLATED_RESEARCH_ROOT to its exact path), exact commit and actual global
scientific+CI authorization, byte-identical frozen registry, preregistration,
ethics, protocol, archive metadata and learning configuration. It never uses the
live controller. It accepts at most eight unique registered IDs per request,
2.5 million declared tick-seed work-units, exact registered seed and tick
defaults, and checks the 15 minute **between-child** budget; this is not a
hard in-child cutoff. Run one campaign; split the full registry into groups.
A strictly bounded external supervisor remains required for hard time or memory
limits. The batch cannot enable unvalidated cognition/connectome adapters or
override ethics locks. An unvalidated protocol is blocked, not replaced.
The source-freeze implementation currently returns global_release_authorized
false for technical CI. Do not patch this to true or use a scoped dependency
receipt as global scientific authorization.

## Scoped engineering-only reproduction after an actual release

The owner separately approved a bounded platform/runtime release and engineering
reproduction. This does not authorize canonical scientific DATA/EVID or a
complete scientific release. Execution must occur only after a real released
tag and commit are confirmed from the Git remote and checked locally. A
noncanonical isolated worker must independently verify all of the following
before permitting an engineering launch:

1. Exact clean released source checkout: detached tag commit equals the checked
   Git release commit, source/tree digests and trusted CI receipt match. A local
   orchestration candidate that is not part of that tag is NOT that release.
2. Actual platform and interpreter, native Pillow binary wheel hash, installed
   package content and matching build/runtime receipt; recompute file hashes
   rather than trusting caller-supplied status. Validate the authenticated
   release receipt and exact CI run, plus Gate A/B/C results and exact freeze.
   The existing scoped receipt does not establish cross-platform/global status.
3. Dedicated, clean input/config/preregistration snapshot of that commit, external
   output-only project directory, no access to the live controller or real-world
   devices; immutable original archive paths and checksums read only. One
   externally supervised child at a time; limited CPU/GPU/memory/disk/time.
4. An explicit operator-confirmed engineering campaign report that identifies
   release tag/commit/runtime receipt, scope ENGINEERING_REPRODUCTION_NOT_EVIDENCE,
   fresh IDs and source manifest path/hash (when rerunning). Every artifact must
   be in a separate noncanonical tree; never write to canonical research DATA,
   registry, archive, review or EVID records. Retain the registered design mode
   as metadata, but never misclassify the reproduction as canonical evidence.
5. The separate engineering worker must enforce the same registered defaults,
   ethics locks and native adapter guards. Unregistered stress protocols are
   explicitly proposed synthetic engineering protocols until preregistered,
   and cannot be passed to the existing native batch as an arbitrary callback.

This document is a design/launch checklist. The scoped engineering worker and
independent runtime receipt verification are **not implemented** by the global
batch patch. No current live server may be started or used to bypass these
requirements. No permission is inferred from filenames, technical CI alone or
operator-provided JSON.

## Inventory and repeat plan

* Use the read-only CLI `python -m src.research.reproduction_inventory --research-root <frozen research path>` (stdout JSON, never writes originals). Freeze a read-only inventory of every historical manifest by original relative
  path and SHA256, embedded ID, protocol, status, validity and linked data
  digests. The candidate inventory observed 421 tracked manifests, 419 unique
  embedded IDs, 305 metadata-only archived items, 154 tracked review JSON files
  and no posthoc evaluation JSON. Treat duplicate IDs as separate paths. Preserve
  11 failed, 1 invalid, 1 template and two completed-but-invalid records without
  correcting their history. Historical mode/seed/design differences are not
  silently overwritten.
* First rerun native registered protocol IDs in catalog order using frozen
  registered conditions, default ticks and exact seed lists. Check eligibility
  before execution; retain blocked items and explain why. Prepare separate
  lineage records from each previous unique path/digest, not a bulk overwrite.
  Only retry old failed workflow children when the preregistered defaults match.
  A historical deviation is a separately reviewed engineering plan, not an
  automatic retry.
* Registered runtime-only, legacy suites and historical workflows that have no
  current native protocol remain a separate mapping queue. Resolve each to a
  real current registered design or document a missing adapter; never substitute
  runtime ticks. Distinguish all 97 registered protocols from all 421 historical
  artifacts.
* Review each fresh manifest validity/status, source/config/runtime digest,
  preregistration contract, exact seeds/ticks, artifact completeness and DATA
  digest, then separately review effect sizes/confidence/controls and compare
  original outcome without editing its archive. Automated post-hoc interpretation
  is explicitly not EVID or human signoff. Review only verified complete runs;
  failed/invalid attempts receive diagnostic review, not scientific claims.

## Separate synthetic stress protocols (proposal, not authorized by registry)

All use documented fixed seeds (start with 101, 102, 103), baseline/control, exact
software/hardware, configurations and limits. Use synthetic data exclusively, no
physical actuators or real sensors, no external communications. Before each
run fix thresholds and stopping rules in a separate engineering preregistration;
if an existing supported API is unavailable, classify as blocked not implemented.

| Experiment | Recorded outcome and predeclared failure |
| --- | --- |
| Malformed inputs | Empty, duplicate, negative and out-of-range seeds; NaN/Inf or wrong dimensions; reject before any simulation and retain failed/invalid manifest; no evidence or canonical write. |
| Checkpoint and order | 1,000 ticks (checkpoint 500), compare uninterrupted vs restored within same backend; exact canonical digest and event order when determinism contract demands it; log first mismatching tick. Cross-backend numerical tolerance must be set separately before execution, never inferred after. |
| Resource saturation | Increment sparse/dense networks 128, 512, 2,048, 8,192 neurons, not one million; record time, RSS, VRAM and scale. Abort cleanly at cap; no automatic retry after OOM. |
| Extreme-but-valid stimulation | Zero, constant, impulse, alternating bounded high-noise and saturating within configured legal range. Monitor finite state, bounded weights/rates, return-to-baseline under predeclared recovery tolerance, compare no-stimulus control. |
| Interrupt/restore | Synthetic worker exit, checkpoint corruption, missing artifact and mismatched digest on disposable copies; fail closed, no EVID, original hashes unchanged. |
| New feedback direction | PAN/Izhikevich/Openloop versus closed-loop in an isolated synthetic simulated world. Matched initial conditions, latency/jitter/dropouts, step/noise perturbation, compare error/recovery/finite trajectories. No physical devices, no causal or consciousness claim from engineering screen. |
| Archival integrity | Tamper one copy; reject checksum and preserve original hash. Review readiness remains false. |

Host limits are preliminary conservative caps for the known Windows 32GB/12GB GPU
workstation and must be reconfirmed at launch: one worker, 4 CPU threads, 12 GiB
RSS, leave >=4 GiB available RAM, 8 GiB VRAM maximum, GPU <85 C, >=20 GiB output
disk space, max 15 minutes wall duration per child. A detached supervisor must
observe process tree and GPU state, stop only its own worker, retain partial files
and write an explicit failed/invalid termination record. Never kill the primary
dashboard or change physical runtime controls. No scale authorization inferred
from these caps.
