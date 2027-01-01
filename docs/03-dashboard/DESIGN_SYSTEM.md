# MHRN dashboard design system and capability architecture

## Scope and compatibility

This is a presentation-only development candidate. The seven capability groups are Lagebild, Simulation & Lernen, Körper & Umwelt, Forschung, Prüfung & Grenzen, Werkstatt and Betrieb & Bestand. There is no artificial workflow numbering. All 77 canonical route IDs, owner/action/argument tuples, deep links and 31 legacy aliases are preserved; the existing DOM tab buttons remain an internal compatibility transport, never a competing navigation. `cockpit-navigation.js` is the single presentation taxonomy for the sidebar, context links and quick navigation. The command palette, recent routes and favorites persist. No API payload, authorization, experimental source or scientific result is altered.

## Single semantic CSS foundation

`frontend/styles/mhrn.css` contains the shared semantic tokens, focus, reduced motion, navigation and reusable components. Existing feature-specific styles remain compatibility layers; deleting or inlining them without regression coverage would lose behavior. A later migration can replace legacy declarations incrementally. The existing paper/night-paper themes and user preferences remain valid; new users start in the night-paper theme. Font stacks are local/system fonts; no external font tracking. Contrast mode and reduced motion are respected.

### Status axes

- `live`: successful current read; not an assertion of availability, authorization or evidence.
- `stale`: observed result needs a fresh read.
- `unknown`: missing/unavailable source or unknown classification.
- `not-evid`: exploratory, not DATA/EVID; the workshop has a visibly dashed purple boundary and an explicit text label.
- `negative`: explicitly documented negative result; never infer from a missing metric.
- `gate-pass`: source-bound engineering gate/CI passed. Never infer scientific success or publishing authority.

`x-evidence-badge` renders only the supplied status and source; invalid/missing values fail to unknown. `capability-status.js` consumes the existing source-bound gate event and reads the sensor/gateway/cognition status only when the corresponding area is visible. The exact HEAD and tested commit are separate, release readiness is never described as a published release. The timestamp is the observed backend receipt time. User-visible availability counts are derived from real records. All these reads are GET; the model-practice shortcut changes a view, not a model or training state.

### Shared component contract

| Component | Purpose |
| --- | --- |
| `x-evidence-badge`, `.evidence-badge` | explicit classification and source |
| `.section-card` | readable reusable container |
| `.stat-tile` | metric and descriptive label |
| `.protocol-row` | protocol record |
| `.experiment-card` | experiment record |
| `.provenance-bar` | data origin, current and tested commit |
| `.sandbox-frame` | exploratory boundary |
| `.empty-state` | unavailable / reason / next action |
| `.mhrn-tabs` | accessible tab group |
| `.data-table` | consistent table tokens |
| `.command-palette` | searchable interface |
| `.gate-chip` | engineering gate state |
| `.commit-pin` | source identifier, not release assertion |
| `.mode-toggle` | explicit mode control |
| `.confirm-danger` | destructive-action visual boundary; not authorization |

The component classes are design primitives, not new operational controls. Migrate views incrementally; preserve all action guards, read/write semantics, and existing scientific review contracts. Prefer data-backed rendering; do not hardcode a green state, scientific finding, current commit, or active sensor.

## Verification

The existing route-coverage tests must assert a one-to-one mapping for all 77 routes. New tests cover the seven capability groups, the bounded local read status/card, explicit workshop boundary, design tokens and retained model-practice shortcut. Full browser regression and source verification remain required before deployment. No scientific measurements are executed by dashboard refactoring.

## Workspace visual architecture

The shared shell now uses a modern full-width, responsive research workspace:
vector navigation icons, a consistent surface hierarchy and local sans-serif
fonts. The cockpit provides a schematic illustration explicitly distinguished
from measurement data, six clickable working paths, four observation cards,
actual catalogue coverage (not evidence), a sample-only live chart and a clear
empty state. The API link is a read-only discovery contract. Modules retain all
canonical route identifiers and actions; modern shell styles apply centrally.
The existing Beginner, high-contrast, accessible controls, and reversible
Labor palette remain separate choices. Do not remove historical route targets
or replace actual measurements with illustrative activity.
