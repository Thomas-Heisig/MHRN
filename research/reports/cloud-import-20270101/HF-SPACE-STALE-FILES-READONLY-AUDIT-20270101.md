# Hugging Face Space mirror: read-only stale-file audit (2027-01-01)

Canonical repository checked: Thomas-Heisig/MHRN at b29020a7bbb47a0debb3812cd59c00a281464194 (Develop). Actual public Space metadata from https://huggingface.co/api/spaces/ThomasHeisig/MHRN-Space and /tree/main, read-only at approximately 11:03 CET. Mirror head b6dc6fc2a0120cacd913c212f94f624805b2e44b, public, enabled metadata; 64 top-level entries. All six previously identified paths are absent from canonical Git HEAD and remain present at the pinned Space revision. The following metadata is sufficient for an inventory; file contents were not fetched or inspected.

| Relative path | Bytes | Git blob OID |
|---|---:|---|
| `.lla-embeddings.json` | 64 | `4f9b5fd7eb7cbf1d9b576a82011b8acb632458da` |
| `.lla-index.json` | 3 | `0967ef424bce6791893e9a57bb952f80fd536e93` |
| `.lla-profile.json` | 210 | `8b29eeb854ddd7495fca656b3d777369f6a4de09` |
| `.publication-integration-result.json` | 11481 | `dcee9fab242dd98f14449f2d1b5381079cf9236b` |
| `huggin.ps1` | 5041 | `bfb47ffecec7952c092854f7e4bc63abeeee39bf` |
| `noop` | 0 | `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` |

## Proposed cleanup procedure (not executed)
1. Freeze the exact latest release source and the actual Space head; compute planned mirror file paths from tracked Git paths, applying the existing exclusion policy, skipping symlinks/LFS pointers, and retaining intentional generated README.md and MIRROR_MANIFEST.json. The mirror must not be blindly made byte-identical to source because its README is intentionally rewritten.
2. Inventory paths, object identities, sizes and visibility only; classify remote-only entries as intentional, unknown, or candidate stale. The six paths above are candidates, not an instruction to delete them. No broad wildcard or remote `delete_patterns` may be introduced during release sync.
3. For each candidate re-check latest head, original creation/provenance, runtime reference, credentials/privacy exposure and whether history/backup retention suffices. If content access is necessary, inspect only after authorized review; retain secure restoration copy and record its hash. The current public metadata does not establish whether contents are safe or no longer useful.
4. Review the exact allowlist with the owner before any remote delete or hiding action. Only approved exact relative paths with unchanged head/blob and verified backup are eligible; abort on drift. Recheck Space startup, README and manifest and actual mirror hashes. Do not remove history, disable Space, change visibility, or re-upload without separate decision.

No deletion, contents retrieval, token read, upload, visibility change, or workflow dispatch performed. The metadata audit and proposed procedure are complete; provenance, backup, owner allowlist approval and actual cleanup remain open. This is a publication-maintenance task, no scientific DATA/EVID.
