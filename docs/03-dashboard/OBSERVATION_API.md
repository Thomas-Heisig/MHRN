# Initial observation API

Open http://127.0.0.1:<dashboard-port>/openapi.json or /api/openapi.json
on the running dashboard. OpenAPI 3.1 describes fourteen existing GET
observation operations: health, runtime, integration, gates, releases,
research catalogue and embodiment/cognition inventory. This is a curated
read-only subset, not the complete operator API. Evolving response objects
are open schemas until field contracts are validated. Documentation grants
no access or ability to execute experiments or mutate state.

The JSON can be imported in an offline OpenAPI viewer/client generator.
No third-party service or CDN is required. Keep the existing access boundary.
Discoverability does not establish authentication, portability, scientific
correctness, release readiness or evidence.

Next: validate per-operation response and query schemas using fixtures,
review authorization and error semantics before documenting mutations, and
compare discovery coverage against actual routing.
