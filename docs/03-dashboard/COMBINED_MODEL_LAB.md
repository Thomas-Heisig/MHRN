# Combined research and model laboratory (candidate)

The laboratory is one navigation entry with two visibly distinct work paths.
**Registered experiments** retain the existing question, hypothesis, plan,
execution, series/history, results and human-review/evidence workflow. **Model
practice** is an explicit, local interactive native CPU sandbox with a separate
model, no live controller mutation, and no scientific promotion. The free
Experimentierlabor/Playground (PAN, Izhikevich, Open/Closed Loop, feedback,
CUDA diagnostics, sessions and catalog) remains available through its own route.

## Model practice

- 192 input neurons, four output neurons, 768 bounded synapses, an editable
  sparse input mask, teacher class and learning controls (on/off/sham).
- A bootstrapped practice starts from 0.05 weights. One to 24 expressly
  requested presentations per action, maximum 128 per session. The probe
  performs native steps without teacher, reward or learning. Stille and multiple
  distinct spiking outputs explicitly abstain; no argmax, fake animation or
  external classifier. Actual six-tick output traces and reward update receipts.
- Four concurrent in-memory sessions, 30-minute idle expiry, serialized local
  actions; minimum 4 GiB available memory, no action while a dashboard experiment
  session is active. Save explicitly writes a new source/config/weight-digest
  checked practice checkpoint in ignored local `artifacts/local-model-lab-practice`.
  Up to 16 files, never silently overwritten/deleted; load accepts only listed
  names, no user path or network endpoint. Reset affects only the practice.
- The installed owner V84 reference is optional and **read-only**. Its original
  local model and source-lock digests are pinned; all listed frozen source files
  are verified before inference in a separate isolated Python process. The
  response contains only metadata/cues/spikes, not the weights. If any artifact
  or source is missing or differs, it remains explicitly unavailable; practice
  still works separately. The older `127.0.0.1:52441` local standalone laboratory
  remains linked rather than overwritten or silently imported; it can teach/reset
  its own working copy under its original safeguards. No reference weights,
  checkpoints, or results are included in Git. Neither a successful engineering
  fixture nor interactive practice is registered DATA or EVID.

## Design assessment and improvements

The standalone model's dark teal palette and information hierarchy work well:
actual statistics first, left input matrix/right controls, native output trace
below. Preserve its strong model affordances rather than transplant every card
into research, files, ethics, system control or scientific publications. The
combined workspace adopts its palette (`#0e151a`, `#17232b`, `#34444d`,
`#7ce6c6`, `#eef5f3`, `#a9b9bd`, `#ffd28a`), responsive surfaces, stat cards,
color+text state, and visible amber keyboard focus. Mobile input grid has
larger touch targets and text-based mask entry. No motion is required for
understanding; reduced-motion preferences are respected.

The existing registered lab had missing tab-panel links and arrow-key support,
fixed minimum columns causing clipped navigation, and undefined paper/rule
aliases in its night palette. These are corrected without changing the existing
workflow. A mode switch disallows progress callbacks from opening the other
path. No data fetching/teaching occurs until model view is explicitly selected,
and no POST occurs merely by entering it. The original theme remains the default.
The model view offers a temporary, reversible whole-application token preview,
not a global layout replacement. Reload restores the previous appearance; direct
links, legacy routes and settings are untouched.

Next step before choosing a whole-application default: review each cockpit route
against the token preview at 390/768/1280px, both themes, keyboard-only, reduced
motion and high contrast; prioritize consistent page titles/section grouping,
readable chart legends, explicit empty/error/offline states, and a guided minimal
mode that progressively reveals the existing full controls. Avoid destructive
redesign of graphs, tables, publication layout and scientific workflows. Never
animate fictional data: display only measured runtime numbers and traces.

## Verification

See `tests/test_dashboard_model_lab.py` for isolated HTTP/engineering fixtures
and `tests/browser/model-lab.spec.js` for browser UI assertions with explicitly
mocked model API. Actual frozen reference replay and desktop/tablet/browser
visual review belong to the owner's local candidate installation, not cloud
scientific experiments. This candidate does not change scientific protocols,
claim new empirical evidence or require a new active deployment.

## Prospective V85 model validation (not executed/registered by this change)

The local draft `PROPOSED-V85-NATIVE-ASSOCIATIVE-MODEL-20270101.md` remains a
prospective design, not an accepted protocol or evidence. The intended study
uses new seeds 850001–850012 with independent, matched controls, fixed
0/25/50/75% input overlap, a disjoint holdout and verified checkpoint reload.
Judge the unique native output versus abstention (silent/multiple) without
teacher or reward at evaluation. Exact run budgets, seeds, conditions, scoring,
acceptance and provenance must be frozen and independently reviewed before any
scientific execution on the owner's PC. Interactive model practice cannot
register this plan, change it or create EVID automatically.
