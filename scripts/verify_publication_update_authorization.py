"""Fail-closed verification of publication and identity update authorization."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "research/publication_update_authorization.json"


def verify() -> dict[str, object]:
    raw = json.loads(CONTRACT.read_text(encoding="utf-8"))
    if raw.get("schema_version") != 1:
        raise ValueError("unsupported publication update authorization schema")
    if raw.get("owner") != "publication_governance":
        raise ValueError("invalid publication update authorization owner")
    if raw.get("automatic_external_notifications") is not False:
        raise ValueError("automatic external notifications must remain disabled")

    routes = raw.get("routes")
    if not isinstance(routes, dict):
        raise ValueError("routes must be an object")

    required = {
        "github",
        "orcid",
        "osf",
        "zenodo",
        "huggingface",
        "institutional_recipients",
    }
    if set(routes) != required:
        raise ValueError("publication update route set is incomplete")

    for name in ("github", "orcid", "osf", "zenodo", "huggingface"):
        route = routes[name]
        if not isinstance(route, dict):
            raise ValueError(f"{name} route must be an object")
        if not route.get("authorization"):
            raise ValueError(f"{name} route has no authorization")

    institutional = routes["institutional_recipients"]
    if (
        institutional.get("status") != "NOT_REGISTERED"
        or institutional.get("automatic_write") is not False
        or institutional.get("target") is not None
    ):
        raise ValueError("institutional recipient route must remain fail-closed")

    project = json.loads((ROOT / "project_identity.json").read_text(encoding="utf-8"))
    identity = json.loads((ROOT / "public_imprint.json").read_text(encoding="utf-8"))
    if (
        project["authorship"]["primary_author"]["orcid_uri"]
        != "https://orcid.org/0009-0002-9589-1872"
    ):
        raise ValueError("project ORCID identity mismatch")
    osf = project["platforms"]["osf"]
    if (
        osf["author_profile_url"] != "https://osf.io/user/p34uq"
        or osf["resource_type"] != "author_profile"
        or osf["project_url"] is not None
        or routes["osf"]["target"] != osf["author_profile_url"]
        or routes["osf"]["resource_type"] != "author_profile"
        or routes["osf"]["automatic_write"] is not False
    ):
        raise ValueError("OSF author profile identity mismatch")
    if identity["project"]["orcid"] != "https://orcid.org/0009-0002-9589-1872":
        raise ValueError("imprint ORCID identity mismatch")
    if (
        identity["project"]["osf"] != osf["author_profile_url"]
        or identity["project"]["osf_resource_type"] != "author_profile"
    ):
        raise ValueError("imprint OSF author profile identity mismatch")

    return {
        "status": "CONFIGURED_WITH_EXTERNAL_ENDPOINTS_OPEN",
        "automatic_external_notifications": False,
        "institutional_recipients": "NOT_REGISTERED",
        "verified_routes": ["github", "orcid", "osf", "zenodo", "huggingface"],
        "claim_boundary": raw["claim_boundary"],
    }


if __name__ == "__main__":
    print(json.dumps(verify(), sort_keys=True, ensure_ascii=False))
