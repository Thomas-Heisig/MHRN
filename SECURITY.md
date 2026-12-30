# Security Policy

## Project status

MHRN is an experimental research and engineering project. The current
development line is `0.6.x`; it is not presented as a hardened internet-facing
service.

Security fixes are prioritized for the current development line. Historical
pre-0.5 versions are not actively maintained.

| Version line | Status |
| --- | --- |
| 0.6.x | Current development line |
| < 0.6 | Not actively supported |

## Reporting a vulnerability

Please do **not** publish exploit details in a normal public issue.

Preferred reporting path:

1. Open the repository's **Security** section on GitHub.
2. Use private vulnerability reporting / a private security advisory if the
   repository has it enabled.
3. If private reporting is unavailable, contact the maintainer privately using
   an established project contact channel before public disclosure.

Repository security page:

https://github.com/Thomas-Heisig/MHRN/security

Please include:

- affected version or commit;
- clear description;
- reproduction steps or proof of concept where safe;
- likely impact;
- suggested mitigation if known.

No fixed response-time SLA is promised in this experimental development phase.

## Current security assumptions

- The direct Python entry point is loopback-only by default. The Windows
  wrappers intentionally bind to `0.0.0.0` for trusted-LAN access; this does
  not provide authentication or authorization.
- Allow inbound TCP port `8765` only on the intended private network profile.
- Never expose the dashboard directly to an untrusted network or the public
  Internet without an authentication and authorization layer.
- Configuration files are trusted operator inputs; parsing code should still
  validate types and bounds.
- Dashboard write endpoints must use explicit typed commands and must not expose
  arbitrary shell execution.
- Structural auto-approval is off by default.
- Neuron pruning is off by default.
- Structural mutations should pass through the coordinator/plasticity/manipulator
  boundaries.
- Dependencies should be installed in an isolated virtual environment.

## Dependency updates

For the duration of the upstream security incident, the exact native Pillow backport is pinned in the authoritative project metadata and requirements, and automatic Pillow dependency updates are disabled. The standard resolver cannot silently install stock Pillow. Use the verified, isolated installer in the [Pillow backport contract](scripts/security/pillow_backport/README.md) and retain the generated `PIP_CONSTRAINT` for subsequent installs. Do not waive the published CVE or enable unsupported platforms. Remove the freeze only after the official fixed release and its installation channels have been independently verified.

Review dependency changes before merging them.


## Repository integrity

The canonical `main` branch and published release tags are part of MHRN's
scientific provenance. They must not be force-pushed, rewritten, or deleted as
part of normal development.

The intended protected workflow is:

```text
branch -> pull request -> required CI -> merge -> main
```

Direct pushes to `main` are deprecated. Release tags matching `v*` are
intended to be immutable after publication.

The repository protection baseline and required GitHub settings are documented
in [docs/05-quality/GITHUB_REPOSITORY_SECURITY.md](docs/05-quality/GITHUB_REPOSITORY_SECURITY.md).
