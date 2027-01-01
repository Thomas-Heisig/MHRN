# Dashboard polling: bounded visible telemetry (candidate)

Root browser trace for the integrated candidate showed 99 request starts in
about ten seconds, about 50 unfinished, and a pending active Playground job
GET. Many came from hidden status, gate, embodiment, IO and projection views.
This engineering candidate addresses client-side request pressure without
changing the actual job, backend, scientific contract, result renderer or test
timeouts.

- Identical **pending** same-origin JSON telemetry GETs share one request and
  return independently readable response clones. No completed response is
  reused as a cache. Authorization, nonstandard headers, AbortSignal, different
  query strings, cross-origin requests, mutations, file/download requests and
  active job GET/cancel/start bypass sharing. Request errors remain real errors.
- At most three scheduled telemetry GETs can be active, with at most two
  supplementary requests, reserving one slot for essential status/health/mode and error notifications.
  Active job polling and explicit actions use the native fetch lane (unchanged,
  no new timeout). The bounded lane stays occupied until the response body
  arrives, not merely until headers arrive.
- The existing shared interval governor now avoids overlapping asynchronous
  callbacks and delayed callbacks after cancellation; it still staggers polling
  and throttles document-hidden background activity.
- View-owned automatic callbacks check the actual rendered element and its
  ancestors rather than only the element's own `hidden` property. They refresh
  upon route entry, and do not fetch while hidden: projection/heatmap, snapshot,
  IO, populations, raster, histogram, inspector, gateway, runtime IO, system,
  structural, documents, learning, and legacy Wesen/Embodiment views. Explicit
  actions and existing links remain unchanged. Live and snapshot heatmaps no
  longer poll in competition when only one source is selected.
- Global live status and experiment mode still update; the state store reports
  fast status independently of slow supplement loading. Gate/integration
  telemetry remains live but is sampled on a 15-second cadence, except the
  visible Beginner gate summary requests a three-second maximum age via the
  same coalesced gate owner (never a second hidden request). Failed gate
  reads clear green immediately and carry their own actual observation time.
  Research/embodiment detail polling is enabled for relevant routes and refreshes
  on entry. The shared IO-flow poll remains enabled for the visible global footer,
  the Beginner live-flow diagram or the expert IO view; all three consume one
  real stream, not three competing hidden requests. Last received values remain
  real observed data, never invented.

## Verification

`node --test tests/js/polling-governor.test.mjs` exercises cloned response bodies,
no stale cache, bounded/priority scheduling, job/POST bypass, distinct queries,
AbortSignal/auth/cross-origin exclusion, retries, hidden/overlapping callbacks, immediate route-entry refresh, and global heartbeat preservation.
`tests/browser/polling-governor.spec.js` checks real route visibility, suppressed
hidden telemetry while working in the Playground, job-status GET bypass and
resumption when the network view opens. The pre-existing Playground browser
suite should be rerun unmodified on the user's isolated PC candidate; no
scientific experiments or claims are produced by these engineering fixtures.
