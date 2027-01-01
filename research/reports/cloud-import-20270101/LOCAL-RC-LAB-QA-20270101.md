# Local candidate verification: combined MHRN Labor (2027-01-01)

Exact draft PR #344 head `4013937ab2041003e71e54b5bf25fd22300558f2`; tree `01804b456bee1dfe64883bf129563a3114f4d527`; clean detached worktree `F:\MHRN-local-rcqa-20270101`, active MHRN head `b29020a7bbb47a0debb3812cd59c00a281464194` unchanged. No deployment, source merge, scientific protocol activation or new independent experiment.

## Real browser engineering test

Playwright `1.63.0` and installed Chromium 1255 on Thomas-PC, fixture HTTP ports 4174/4175, disposable temporary output, `tests/browser/model-lab.spec.js`, 1/1 passed (3.4 s test, 9.4 s entire run, exit 0). The test verifies both registered and model views, accessible tab/keyboard behavior, disabled unavailable reference, explicit practice actions, native-result display via a mocked API, 390 px responsive grid and reversible palette. This tests UI contract, not model learning.

## Frozen-reference worker engineering replay

Candidate worker returns unavailable when the pinned artifacts are absent. Copied in this isolated worktree only the pinned local model.json, source-lock.json and exact 861 locked source files; checked SHA-256 at origin and copied destination; no upload or alteration of original. Original model SHA `e6c20753fae5f3f14f43d8c6ce5516f79b246faedaf8badd7914a7e3585b79bb`, lock SHA `cb5814f9b5073660f3f2334fd94101b32f35b0613d8b3d774f51f75b412493b9`; frozen source `cd2f242636b85256c2de35467c7a684fa70f7309`, weights SHA `cbd320327c7c9fc8aabc95d041445f96e0e6112aff0b19093cd5c3a046d8dcfc`. Original raw V84 seed840001/12 SHA independently matched recorded provenance. Reconstructed four output-neuron identities from the four archived complete controls, verified all 24 preexisting reference cues (4 complete and 20 previously heldout) by the candidate worker in fresh isolated subprocesses. Output class, exclusive native output and six-tick output spike sequence were **exact 24/24**; original and copied model SHA unchanged. Worker status immutable, scientific_evidence false. Nothing is counted as a new independent measurement, scientific DATA or EVID.

## Disposition

Exact candidate passes real local browser and frozen-reference engineering checks. Combined release CI, additional Playground fixes, polling regression, simulator extensions and final scope review remain required. Normal local server remains on prior clean head and model remains independently running; no user-session checkpoint reset.
