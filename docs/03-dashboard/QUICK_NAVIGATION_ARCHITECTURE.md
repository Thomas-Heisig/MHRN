# Task-oriented navigation and component status (engineering candidate)

Audited source: cumulative Alpha.10 code candidate `d043e95ba0a6ee04dd9b8601a07223fad94cc10d`.
This is a non-destructive presentation layer; it neither changes control authority nor evaluates scientific evidence.
The canonical router (`frontend/workspace-router.js`), shared seven capability groups (`frontend/cockpit-navigation.js`), 77 route IDs across 11 technical areas, all legacy aliases, and all operator functions remain unchanged. The optional **Arbeitsbereiche / Workspaces** topbar dialog works in expert and beginner modes. The previous command palette (`dashboard-experience.js`, Ctrl+K) still searches real registered routes and already-loaded registry questions, and remains separately available. The new route-only quick finder searches actual route labels, IDs, original sections, known search terms, and task group, without new requests; every result uses the existing `selectRoute(area, route)` only.

## Seven capability groups: complete route inventory

Both sidebar and quick finder consume the same presentation taxonomy. The 77 route IDs, deep links, owners, actions and arguments are retained. The labels specify capabilities, not a workflow sequence.

### Lagebild (2)

`dashboard/overview`, `old/overview`.

### Simulation & Lernen (14)

`old/science-network`, `old/science-dynamics`, `old/science-inspect`, `old/dashboard-vitals`, `old/science-cellmodel`, `old/science-snn`, `old/science-recurrent`, `old/wesen-neuron`, `old/wesen-snn`, `old/wesen-recurrent`, `old/dashboard-structure`, `control/structural`, `old/control-snn`, `old/control-recurrent`.

### Körper & Umwelt (10)

`wesen/overview`, `old/wesen-live`, `old/wesen-anatomy`, `old/wesen-clock`, `old/wesen-connections`, `old/wesen-pipeline`, `old/wesen-symbiosis`, `old/wesen-gateways`, `old/wesen-self`, `old/wesen-cognition`.

### Forschung (12)

`science/overview`, `old/science-registry`, `science/experiments`, `old/control-experiments`, `science/observatory`, `old/science-data`, `release/publication`, `publication/overview`, `publication/reader`, `publication/paper`, `publication/openscience`, `publication/imprint`.

### Prüfung & Grenzen (9)

`review/overview`, `review/inbox`, `review/ai`, `review/method`, `review/external`, `review/portal`, `release/overview`, `release/gate`, `release/science`.

### Werkstatt (8)

`playground/overview`, `playground/builder`, `playground/catalog`, `playground/pan`, `playground/cuda`, `playground/pan-live`, `playground/run`, `playground/sessions`.

### Betrieb & Bestand (22)

`control/overview`, `control/console`, `old/control-runtime`, `dashboard/sysinfo`, `old/dashboard-organs`, `old/dashboard-snapshot`, `old/dashboard-memory`, `old/wesen-profile`, `settings/overview`, `settings/appearance`, `settings/ai`, `settings/integrations`, `settings/boundaries`, `settings/network`, `settings/parameters`, `files/overview`, `files/browse`, `release/releases`, `release/preview`, `release/timeline`, `release/development`, `release/documents`.

### Existing aliases and access

Canonical hash `#mhrn/<area>/<route>` is unchanged; reload/back/forward still use the router. `old/*` denotes existing technical view IDs, not removed functionality. The legacy dashboard-experience workspace aliases remain `overview → dashboard/overview`, `network → old/science-network`, `control → control/overview`, `research → science/overview`, `gate → release/overview`, `settings → settings/overview`, and `embodiment → wesen/overview`. These are preserved, not reimplemented. `playground/*` remains a separate noncanonical functional laboratory; `science/experiments` is the canonical research lab. Existing `owner`, `action` and `argument` route metadata still drives actual view and control rendering; no new authorities, routes, or redirects are introduced.

The beginner tutorial replaces the overview only, and expert stays default. Both can now access all registered routes through the same optional dialog. The original seven group menus remain reachable in expert mode. Native modal focus, Escape and normal Tab/Enter remain available; global workspace keyboard shortcuts are suppressed while operating this modal. Favorite and recent lists remember only known canonical route keys, cap recent at 12 and validate stored IDs; no identities, content, query history, external communication or synchronization. No runtime control is invoked by navigation.

## Status: existing providers only

| Source already observed by status bar | Exact field | Meaning | Presentation guard |
| --- | --- | --- | --- |
| `/api/gate/status` | `scientific_gate.live_runtime[]` (`key`, `name`, `live_status`, `message`) | backend-reported availability/config state | `active`, `disabled`, `unavailable`, `error` are separate from verification |
| `/api/integration/status` | `items[]` (`name`, `status`, `source`, `message`) | actual backend integration checks incl. controller, storage, research and tests | explicit checks and messages only; never infer scientific outcomes |
| `/api/gate/status` | `scientific_gate.gate_{a,b,c}.items[]` | criterion's `status`, optional `live_status`, `maturity`, source/message | implementation status is unknown when no separate field exists; gate-provided maturity is quoted independently, never inferred from live status |
| `/api/gate/status` | `ci_status`, `source_freeze`, `scientific_gate.overall`, `release_readiness.overall` | source-bound CI/HEAD status, scientific criterion roll-up and release verdict | uses existing `ciPresentation`; no independent current-HEAD claim |
| `/api/status`, `/api/experiment/mode` | existing `mhrn:global-status` runtime/operating mode | already shown in footer, cockpit and beginner hub | no duplicate polling or substitution in this dialog |
| Research catalog and review resources | existing Science/Review pages | DATA, EVID, human review and actual scientific interpretation | link to those routes instead of inventing evidence or maturity scores |

Gate freshness uses `gateObservedAt` from the existing shared receipt; integration freshness uses first observation of each new response object (the existing status bar repeats a cached object between actual reads). These are receipt ages, not biological sample timestamps. Failed/missing/untrusted payloads clear the displayed rows; older than 30s is stale. A single presentation-only expiration timeout while the status dialog is visible clears aged readings even if delivery stops; it performs no requests. No new polling, fetches, runtime mutations, guessed percentages or claims about non-reported fields. Source and messages are plain text. The status view links recognized runtime and integration components directly to valid existing routes, and Gate criteria to their existing verification/research routes; unmapped components remain read-only. Evidence judgment remains in the research and review views. This is not a new verification or deployment gate.

## Safe follow-up (do not block Alpha.10)

1. Review the grouping with actual operators, decide whether to promote the optional five-task view into default navigation in a later release. Preserve current expert/sidebar architecture, keyboard mappings, legacy deep links and all specialist controls for now.
2. Add an explicitly source-bound component capability catalog with stable IDs across integration, runtime, gate and lab. Only then consider per-component joined status, report incomplete fields as unknown, and record stable implementation facts separately. Today provider IDs differ and must not be joined heuristically.
3. Link actual experiment/evidence provenance to individual components only where an explicit registered mapping exists; DATA, hypotheses, EVID and approvals remain separate. No aggregate percentages or green progress invented from registrations.
4. Extend saved workspace customization, route ordering, optional panels and accessibility only as opt-in presentation; no hidden request or execution, and maintain old links. Responsive UI inherits the existing light, dark, contrast and Labor teal tokens.

No production deployment, scientific run or evidence promotion is performed by this change.

## Research networks & Git (optional follow-up)

The third Workspaces tab opens the public research network registry on demand.
It requests only the fixed same-origin GET `/api/publication/research-networks`
and projects descriptive public fields from `research-network-registry.json`.
No path selection, credentials, token names, external API polling, account login,
push, merge, issue writes, release, or communications are available. Registry
status is explicitly historical/descriptive, not an external session or a live
connection. Unknown, paused, missing and merely configured entries are not
presented as connected. The Zenodo concept DOI and verified version DOIs remain
separate. Prepared manuscript and rolling data mirror without immutable DOI
are not called publications with DOI. Every registered network is represented;
only recorded HTTPS links on explicitly allowed hosts are rendered, and GitHub
links are limited to the canonical repository and owner profile.

The Git panel supplies direct links to repository, branches, pull requests,
issues, Actions and releases; a local release link uses the existing router.
The local source SHA and exact-HEAD CI status are taken only from the existing
source-bound live gate receipt, expiring after 30 seconds; published external
registry SHA is not used as a substitute. Missing packaged public registry
metadata or failed reads remain visibly unavailable, with manual re-read.
No external account privileges are inferred or requested. Scientific evidence
and independent review remain separate from network indexing and publication.
