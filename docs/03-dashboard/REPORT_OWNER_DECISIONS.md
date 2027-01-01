# Report-level owner decisions — read-only inbox extension

The existing Review Inbox supplies a separate `report_owner_decisions`
projection. Canonical experiment review counts remain identical. Only bounded
Research-side bundles under `research/reports/human-review-YYYYMMDD/`
and their exact sidecar/packet hashes are read. Unrecognized or altered records
fail closed. Absent bundles produce an explicit unavailable/empty state, as in
the Clean edition. No new polling, account privileges, review action, EVID,
independent review, or scientific run is created by this display.

The display groups events by report packet and orders them by recorded time:
sighting, accepted bounded report interpretation, historical byte-provenance
acknowledgment, and confirmation of an earlier bounded interpretation. Linked
prior sightings remain in history. This verifies the referenced report packet
and recorded sidecar bytes, not external scientific truth, independent
reviewer identity, or a digital signature. No owner decision source message IDs
or private account data are returned through the display API. The actual owner
records remain Research-only; the code and tests contain no copied records.
