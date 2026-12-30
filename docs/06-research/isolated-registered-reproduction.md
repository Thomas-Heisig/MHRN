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

The separate CLI `python -m src.research.engineering_reproduction` implements scoped preflight and a one-protocol CPU-only pilot adapter. Required options: `--campaign <new disposable root> --checkout <root/release detached published tag checkout> --python <root/runtime disposable venv python> --build-dir <root/native-build private native build>`. Default is independently verified preflight only. To run exactly one pilot add `--run-one --confirm-one --protocol <registered functional ID> --historical-manifest <exact tracked research/experiments/.../manifest.json>`. It rechecks real GitHub release and exact source-bound CI/Gates, independently calibrates the actual installed pinned native Pillow, and supervises the fresh external observation with a hard process-tree timeout. Use a fresh campaign; never reuse an old native log or lock. A file named cancel at campaign root requests cancellation. A separate raw native observation manifest is retained alongside a deliberately noncanonical engineering wrapper and per-artifact verified hashes. No current live server may be started or used to bypass these requirements. No permission is inferred from filenames, technical CI alone or operator-provided JSON. Only synthetic guards and child-process fixtures were tested prior to release; the actual one-protocol pilot remains unexecuted and requires review and the genuine release.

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

### Proposed first oddball stress preregistration (not executable through registered adapter)

Register a new synthetic engineering protocol only after actual scoped pilot and
review. Use matched seeds 101/102/103, 1,000 ticks each, identical fixed network
and initial checkpoint in both conditions. Control: constant zero external
stimulus. Treatment: alternate positive/negative bounded input at each tick for
400 ticks (amplitude 80% of the existing documented valid input bound, never
infer a range from observed outcomes), then zero input for 600 ticks. Freeze
bound and actual amplitude after the configuration is validated, before execution.
The primary engineering recovery threshold is a mean absolute difference in
normalized state from matched control of <=0.05 over the final 100 ticks, with
finite state at every tick and no weight/config bound violation. If normalization
or the validated input bound cannot be established, the protocol is blocked.
Report all three seeds separately plus median/worst recovery; no retrospective
threshold tuning. CPU-only limits: one child; <=4 assigned CPU cores on Windows,
<=12 GiB process-tree memory including native limit on Windows, leave 4 GiB
free RAM, 20 GiB disk; 900 seconds hard timeout, cancel file. A missing native
protocol or failed contract is a failed/blocked engineering outcome, never EVID.

Suggested first registered pilot after source/runtime verification:
`deterministic_replica_v1` (RQ-DET-001, native `run_ping_v2`),
256 ticks, registered seeds 101–103. Historical manifest path
`research/experiments/EXP-BATCH-20260914074039-03/manifest.json`, observed
SHA-256 `6763d144c60fc516311fb86648041417b861aceeb50082f5c95b2c21e4218396` on
the earlier candidate; independently confirm actual released source path and
digest before launch. The fixed tag is not selectable through caller arguments.

### Published Alpha.9 release identity (30 December 2026)

The scoped source/native-installer GitHub pre-release is now published as
[v0.6.0-alpha.9](https://github.com/Thomas-Heisig/MHRN/releases/tag/v0.6.0-alpha.9).
The engineering adapter pins the actual immutable release commit
`cd2f242636b85256c2de35467c7a684fa70f7309`, source freeze
`cfa75d5150309a6ddc82463ab3d9275d1241f11e`, and source-tree digest
`b675c18d706e3c19efaa1b75ac9bf8df746dc35d6d0443acae873b2c366f3262`.
It independently checks GitHub Main CI run 52749540271 (14 successes and
only the optional large-storage skip), Develop source CI 52743454679 and
official Verification Refresh run 52745612768 (both jobs successful), plus
recomputed source-bound gates A 22/22, B 24/24 and C 17/17. A moved tag or
substituted proof is rejected. Global unrestricted release readiness remains
`not_ready`; this published scoped source is not scientific authorization.

The Main/refresh receipt checker was exercised against the actual read-only
GitHub API and matched these exact records. No actual engineering reproduction
was started; the dedicated fresh runtime calibration and first supervised
pilot remain separate launch/review steps.
