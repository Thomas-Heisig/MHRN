"""Complete canonical route -> seven-area presentation mapping."""

import json
import re
from pathlib import Path

STATIC = Path("src/dashboard/static/frontend")


def test_every_existing_route_gets_one_cockpit_home() -> None:
    source = (STATIC / "workspace-router.js").read_text(encoding="utf-8")
    taxonomy = (STATIC / "cockpit-navigation.js").read_text(encoding="utf-8")
    raw = taxonomy.split("Object.freeze(", 1)[1].split(");", 1)[0]
    groups = json.loads(raw)
    routes = []
    area = ""
    for line in source.splitlines():
        match = re.match(r"^  ([a-z]+): \{$", line)
        if match:
            area = match.group(1)
        match = re.match(r'^\s*\["([a-z0-9-]+)", "[^"]+", "[^"]+"', line)
        if match:
            routes.append(f"{area}/{match.group(1)}")
    mapped = [key for group in groups for _, keys in group["sections"] for key in keys]
    assert len(groups) == 7
    assert len(routes) == len(set(routes)) == len(mapped) == len(set(mapped)) == 77
    assert set(mapped) == set(routes)
    assert all(
        group["default"] in sum((section[1] for section in group["sections"]), [])
        for group in groups
    )


def test_cockpit_is_read_only_and_ci_is_source_bound() -> None:
    overview = (STATIC / "cockpit-overview.js").read_text(encoding="utf-8")
    assert '"/api/experiment/workflow/catalog"' in overview
    assert '"/api/research/reviews"' in overview
    assert '"/api/releases/current"' in overview
    assert 'method: "POST"' not in overview
    assert "ci?.head_sha===current" in overview
    assert "manifest_scan_complete" in overview
    assert "progress" in overview and "EVID-Verweis ≠ bestätigte Evidenz" in overview
