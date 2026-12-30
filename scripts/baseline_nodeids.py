"""Pytest plugin for the explicit source-bound verification command only.

Annotate JUnit with actual collected node identities and unexpected passes.
Normal pytest runs need no plugin and cannot publish a verification receipt.
"""

from __future__ import annotations

from collections.abc import Generator
from typing import Any

import pytest


def pytest_configure(config: pytest.Config) -> None:
    options = ("ignore", "ignore_glob", "deselect", "markexpr", "keyword", "lf")
    if config.args != ["tests/"] or any(
        config.getoption(name, None) for name in options
    ):
        raise pytest.UsageError(
            "Verification requires the complete unfiltered tests/ tree"
        )


def pytest_deselected(items: list[pytest.Item]) -> None:
    if items:
        raise pytest.UsageError("Verification cannot deselect collected test nodes")


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        item.user_properties.append(("mhrn_node_id", item.nodeid))


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(
    item: pytest.Item, call: pytest.CallInfo[Any]
) -> Generator[None, Any, None]:
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.passed and hasattr(report, "wasxfail"):
        item.user_properties.append(("mhrn_unexpected_pass", "true"))
