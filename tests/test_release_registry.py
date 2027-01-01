"""Release registry consistency and historical boundary tests."""

from __future__ import annotations

import json
import tomllib
from pathlib import Path
from typing import Any, cast

ROOT = Path(__file__).resolve().parents[1]


def _release(name: str) -> dict[str, Any]:
    return cast(
        dict[str, Any],
        json.loads((ROOT / "releases" / name).read_text(encoding="utf-8")),
    )


def test_current_release_matches_canonical_published_version() -> None:
    with (ROOT / "pyproject.toml").open("rb") as stream:
        project = tomllib.load(stream)["project"]
    current = _release("current.json")

    assert current["pep440"] == project["version"]
    assert current["status"] in {"release_candidate", "released"}
    assert current.get("release_type") == "pre-release"
    if current["version"] == "0.6.0-alpha.8":
        assert project["version"] == "0.6.0a8"
        assert current.get("target_tag") == "v0.6.0-alpha.8"
        assert current["parent"] == "v0.6.0-alpha.7"
        assert current["as_of"] == "2026-10-17"
        assert current["release_blockers"] == 0
    elif current["version"] == "0.6.0-alpha.9":
        assert project["version"] == "0.6.0a9"
        assert current["version"] == "0.6.0-alpha.9"
        assert current["target_tag"] == "v0.6.0-alpha.9"
        assert current["parent"] == "v0.6.0-alpha.8"
        assert current["as_of"] == "2026-12-30"
        assert current["milestone_status"].startswith("alpha9_scoped_source_release_")
        assert current["release_blockers"] in {0, 1}
        from scripts.security.pillow_backport.check_release_profile import check

        check(ROOT, True)
    elif current["version"] == "0.6.0-alpha.10":
        assert current["version"] == "0.6.0-alpha.10"
        assert project["version"] == "0.6.0a10"
        assert current["target_tag"] == "v0.6.0-alpha.10"
        assert current["parent"] == "v0.6.0-alpha.9"
        assert current["as_of"] == "2027-01-01"
        assert current["status"] == "release_candidate"
        assert current["release_blockers"] == len(current["release_blocker_details"])
        assert current["release_blockers"] > 0
        assert current["source_freeze_commit"] is None
        assert current["tag"] is None and current["commit"] is None
        assert current["publication_state"]["github_release"] == "not_published"
        assert current["publication_state"]["zenodo"] == "not_deposited"
        assert current["publication_state"]["doi"] is None
        assert (
            current["publication_state"]["previous_verified_release"]["doi"]
            == "10.5281/zenodo.25792552"
        )
        assert current["development_state"]["global_release_readiness"] == "not_ready"
        from scripts.security.pillow_backport.check_release_profile import check

        check(ROOT, True)
    else:
        assert current["version"] == "0.7.0-alpha.1"
        assert project["version"] == "0.7.0a1"
        assert current["target_tag"] == "v0.7.0-alpha.1"
        assert current["parent"] == "v0.6.0-alpha.10"
        assert current["status"] == "release_candidate"
        assert current["release_blockers"] == len(current["release_blocker_details"])
        assert current["release_blockers"] > 0
        assert current["gate"] == "pending"
        assert current["publish_requested"] is False
        assert current["source_freeze_commit"] is None
        assert current["tag"] is None and current["commit"] is None
        publication = current["publication_state"]
        assert publication["github_release"] == "not_published"
        assert publication["zenodo"] == "not_deposited"
        assert publication["doi"] is None
        development = current["development_state"]
        assert development["global_release_readiness"] == "not_ready"
        assert development["verified_scoped_gate"] == "pending"
        for key in (
            "source_freeze_commit",
            "tested_tree_digest",
            "verified_develop_ci_run",
            "verification_refresh_run",
            "post_merge_ci_run",
            "tag_commit",
        ):
            assert development[key] is None
        predecessor = development["predecessor_candidate"]
        assert predecessor["commit"] == "14fca5de113b6f1ffdb17ea8017f1d061910b5fe"
        assert predecessor["publication"] == "published_verified"
        assert predecessor["tag_commit"] == "9411537cb83c67419003620b800a8afca039dc2c"
        assert predecessor["doi"] == "10.5281/zenodo.25866616"
        assert predecessor["post_merge_ci_run"] == 53136502448
        assert publication["previous_verified_release"]["tag"] == "v0.6.0-alpha.10"
        assert publication["previous_verified_release"]["doi"] == predecessor["doi"]
        from scripts.security.pillow_backport.check_release_profile import check

        check(ROOT, True)
    assert current["open"]
    assert current["scope"]
    assert any("release-only main" in item for item in current["scope"])
    assert any("repository-health" in item for item in current["scope"])
    assert any("Stage-6 semanticization" in item for item in current["open"])
    assert not any(
        "add registered delayed-information control runs" in item
        for item in current["open"]
    )
    assert "scientific EVID" in current["research_boundary"]
    assert current["scientific_maturity"]["automatic_evidence_promotion"] is False


def test_publication_update_authorization_is_fail_closed() -> None:
    contract = json.loads(
        (ROOT / "research/publication_update_authorization.json").read_text(
            encoding="utf-8"
        )
    )
    assert contract["schema_version"] == 1
    assert contract["automatic_external_notifications"] is False
    routes = contract["routes"]
    for name in ("github", "orcid", "osf", "zenodo", "huggingface"):
        assert routes[name]["authorization"]
    institutional = routes["institutional_recipients"]
    assert institutional["status"] == "NOT_REGISTERED"
    assert institutional["target"] is None
    assert institutional["automatic_write"] is False


def test_zenodo_archive_is_bound_to_latest_published_alpha10() -> None:
    identity = json.loads((ROOT / "project_identity.json").read_text(encoding="utf-8"))
    alpha6 = _release("v0.6.0-alpha.6.json")
    alpha7 = _release("v0.6.0-alpha.7.json")
    alpha8 = _release("v0.6.0-alpha.8.json")
    alpha9 = _release("v0.6.0-alpha.9.json")
    alpha10 = _release("v0.6.0-alpha.10.json")
    current = _release("current.json")

    assert identity["platforms"]["zenodo"] == {
        "integration": "github_release_archive",
        "metadata_file": ".zenodo.json",
        "source_repository": "https://github.com/Thomas-Heisig/MHRN",
        "record_url": "https://zenodo.org/records/25866616",
        "doi": "10.5281/zenodo.25866616",
        "concept_doi": "10.5281/zenodo.22860682",
        "record_version": "0.6.0-alpha.10",
        "status": "published_verified",
        "creator_orcid": "0009-0002-9589-1872",
    }
    assert alpha6["publication_state"]["zenodo"] == "published_verified"
    assert alpha6["publication_state"]["doi"] == "10.5281/zenodo.22860683"
    assert alpha7["publication_state"]["zenodo"] == "published_verified"
    assert alpha7["status"] == "released"
    assert alpha7["publication_state"]["github_release"] == "published"
    assert alpha7["publication_state"]["github_tag"] == "v0.6.0-alpha.7"
    assert alpha7["publication_state"]["doi"] == "10.5281/zenodo.23138847"
    assert (
        alpha7["publication_state"]["source_freeze_commit"]
        == "8a0bb09530751df40da1ffa30f9ee1640c5370a7"
    )
    assert alpha8["publication_state"]["concept_doi"] == "10.5281/zenodo.22860682"
    if current["version"] == alpha8["version"]:
        assert current == alpha8
    assert alpha8["status"] == "released"
    assert alpha8["publication_state"]["github_release"] == "published"
    assert (
        alpha8["tag"] == alpha8["publication_state"]["github_tag"] == "v0.6.0-alpha.8"
    )
    assert alpha8["source_freeze_commit"] == "466ae6e87de276549cff5a7ef52c55419843ace7"
    assert alpha8["publication_state"]["zenodo"] == "published_verified"
    assert alpha8["publication_state"]["doi"] == "10.5281/zenodo.23437187"
    previous = alpha8["publication_state"]["previous_verified_release"]
    assert previous["tag"] == "v0.6.0-alpha.7"
    assert previous["doi"] == "10.5281/zenodo.23138847"
    if current["version"] == alpha9["version"]:
        assert current == alpha9
    assert alpha9["status"] == "released"
    assert alpha9["tag"] == "v0.6.0-alpha.9"
    assert alpha9["publication_state"]["github_tag"] == alpha9["tag"]
    assert alpha9["publication_state"]["github_release"] == "published"
    assert alpha9["publication_state"]["zenodo"] == "published_verified"
    assert alpha9["publication_state"]["doi"] == "10.5281/zenodo.25792552"
    assert alpha9["publication_state"]["concept_doi"] == ("10.5281/zenodo.22860682")
    assert alpha9["publication_state"]["previous_verified_release"]["doi"] == (
        alpha8["publication_state"]["doi"]
    )
    assert alpha10["status"] == "released"
    assert alpha10["tag"] == "v0.6.0-alpha.10"
    assert alpha10["commit"] == "9411537cb83c67419003620b800a8afca039dc2c"
    assert alpha10["source_freeze_commit"] == "17c3dea2ee28c5c620a272dcb45f2d4e8eddd3ab"
    assert alpha10["development_state"]["verified_develop_ci_run"] == 53131142138
    assert alpha10["development_state"]["verification_refresh_run"] == 53133531393
    assert alpha10["development_state"]["post_merge_ci_run"] == 53136502448
    assert alpha10["development_state"]["global_release_readiness"] == "not_ready"
    assert alpha10["release_distribution"]["global_release_authorized"] is False
    assert alpha10["publication_state"]["doi"] == "10.5281/zenodo.25866616"
    assert alpha10["publication_state"]["github_published_at"] == "2027-01-01T12:29:23Z"
    assert (
        alpha10["publication_state"]["previous_verified_release"]["doi"]
        == alpha9["publication_state"]["doi"]
    )
    assert (
        alpha10["publication_state"]["zenodo_archive"][
            "independent_archive_byte_comparison"
        ]
        is False
    )
    assert (
        alpha10["publication_state"]["zenodo_archive"]["provider_reported_md5"]
        == "af5a390b0b35c7001ae976437405b361"
    )
    assert alpha10["publication_state"]["zenodo_archive"]["bytes"] == 71112035


def test_alpha9_release_keeps_scoped_source_and_global_readiness_distinct() -> None:
    release = _release("v0.6.0-alpha.9.json")
    development = release["development_state"]
    publication = release["publication_state"]
    assert release["source_freeze_commit"] == (
        "cfa75d5150309a6ddc82463ab3d9275d1241f11e"
    )
    assert release["commit"] == "cd2f242636b85256c2de35467c7a684fa70f7309"
    assert development["source_freeze_commit"] == release["source_freeze_commit"]
    assert development["tag_commit"] == publication["tag_commit"] == release["commit"]
    assert development["tested_tree_digest"] == (
        "b675c18d706e3c19efaa1b75ac9bf8df746dc35d6d0443acae873b2c366f3262"
    )
    assert development["verified_develop_ci_run"] == 52743454679
    assert development["verification_refresh_run"] == 52745612768
    assert development["post_merge_ci_run"] == 52749540271
    assert publication["github_published_at"] == "2026-12-30T12:36:06Z"
    assert publication["datacite_url"] == (
        "https://api.datacite.org/dois/10.5281/zenodo.25792552"
    )
    assert publication["orcid"] == "0009-0002-9589-1872"
    assert publication["creator_name"] == "Heisig, Thomas"
    assert publication["zenodo_archive"]["provider_reported_md5"] == (
        "8102eaa8d235e11bf2a7a6944fec966b"
    )
    assert publication["zenodo_archive"]["independent_archive_byte_comparison"] is False
    assert development["global_release_readiness"] == "not_ready"
    assert release["release_distribution"]["global_release_authorized"] is False
    assert release["release_distribution"]["public_package_upload"] is False
    assert release["scientific_state"]["automatic_evidence_promotion"] is False
    assert (
        release["scientific_state"]["independent_replication"]
        == "requested_not_complete"
    )


def test_alpha8_source_freeze_release_readiness_record_is_historical_and_green() -> (
    None
):
    release = _release("v0.6.0-alpha.8.json")

    assert release["gate"] == "passed"
    assert release["release_blockers"] == 0
    assert release["status"] == "released"
    assert release["source_freeze_commit"] == (
        "466ae6e87de276549cff5a7ef52c55419843ace7"
    )
    development = release["development_state"]
    assert development["source_freeze_commit"] == release["source_freeze_commit"]
    assert development["post_merge_ci_run"] == 39035891664
    assert development["engineering"] == "released_from_exact_green_source_freeze"
    assert release["publication_state"]["github_release"] == "published"
    assert release["publication_state"]["github_tag"] == "v0.6.0-alpha.8"
    assert release["publication_state"]["zenodo"] == "published_verified"
    assert release["publication_state"]["doi"] == "10.5281/zenodo.23437187"


def test_alpha6_release_preserves_verified_historical_boundary() -> None:
    release = _release("v0.5.0-alpha.6.json")

    assert release["status"] == "released"
    assert release["tag"] == "v0.5.0-alpha.6"
    assert release["source_freeze"] == ("3025e681a5f46bfd8dc2e5dbb8e1474fa5132cd1")
    assert release["evidence_commit"] == ("70a4ee253a5fc30716d0ffe0058f146a1ad59cde")
    assert release["closure_commit"] == ("8fac75da723b4b9d28383dd4ec49497771f4572f")
    assert release["baseline"] == {
        "python": "3.13.14",
        "passed": 489,
        "failed": 0,
        "skipped": 5,
        "collection_errors": 0,
        "command": "python -m pytest tests/ -q --tb=short",
        "artifact": "tests/test_baseline.json",
    }
    assert [run["run"] for run in release["continuous_integration"]] == [
        145,
        147,
        148,
    ]
    assert release["gate_summary"]["scientific_gate"] == "passed"
    assert release["gate_summary"]["release_readiness"] == "ready"
