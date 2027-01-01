# Hugging Face Space mirror cleanup review (2027-01-01)

**Status: read-only metadata audit; no deletion authorization.** Canonical Git tree at `b29020a7bbb47a0debb3812cd59c00a281464194` and public Space tree at `b6dc6fc2a0120cacd913c212f94f624805b2e44b` were compared using [Space metadata](https://huggingface.co/api/spaces/ThomasHeisig/MHRN-Space) and [tree metadata](https://huggingface.co/api/spaces/ThomasHeisig/MHRN-Space/tree/main). The Space had 64 root entries; these six specific root files exist remotely but are untracked at the checked canonical revision. Only names, sizes and object IDs were read; no file content or credentials were accessed.

| Relative path | Bytes | Blob OID |
|---|---:|---|
| `.lla-embeddings.json` | 64 | `4f9b5fd7eb7cbf1d9b576a82011b8acb632458da` |
| `.lla-index.json` | 3 | `0967ef424bce6791893e9a57bb952f80fd536e93` |
| `.lla-profile.json` | 210 | `8b29eeb854ddd7495fca656b3d777369f6a4de09` |
| `.publication-integration-result.json` | 11481 | `dcee9fab242dd98f14449f2d1b5381079cf9236b` |
| `huggin.ps1` | 5041 | `bfb47ffecec7952c092854f7e4bc63abeeee39bf` |
| `noop` | 0 | `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` |

## Explicit per-path review before cleanup

1. Pin the latest source and destination commits and generate a tracked-path manifest with the current mirror exclusions, symlinks/LFS rules and deliberately generated `README.md` and `MIRROR_MANIFEST.json`. Mirrors are not expected to be byte-identical to source.
2. Inventory remote-only paths (metadata first); classify as intentional, unknown or candidate stale. The paths in the table are only candidates. No wildcard deletion or automatic pruning in the sync workflow.
3. Check provenance, references from Space startup/runtime, privacy exposure and restore availability for each candidate. Inspect only necessary contents under appropriate authorization; retain secure restoration copies and verify hashes. Public metadata alone cannot prove that the contents are disposable or safe.
4. Review the exact allowlist with the owner, including current destination commit, relative path, blob OID and restoration hash. Only an explicitly approved unchanged path is eligible for a separately authorized cleanup; abort on drift. Recheck runtime, README, manifest and actual mirror hashes afterward. No visibility change, historical deletion, credential change or upload without separate scope.

No remote cleanup, download of the six file contents or mirror upload was performed. The metadata audit and proposed procedure are complete; provenance, backup, owner allowlist approval and any actual cleanup stay open. This is publication maintenance, not scientific DATA/EVID.
