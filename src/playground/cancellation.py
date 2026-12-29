"""Cooperative cancellation and progress reporting for bounded Playground runs."""

from __future__ import annotations

import threading


class RunCancelled(RuntimeError):
    """Raised when an exploratory run observes its cancellation request."""


class CancellationToken:
    """Thread-safe cooperative cancellation signal."""

    def __init__(self) -> None:
        self._cancelled = threading.Event()

    def cancel(self) -> None:
        self._cancelled.set()

    @property
    def is_cancelled(self) -> bool:
        return self._cancelled.is_set()

    def raise_if_cancelled(self) -> None:
        if self.is_cancelled:
            raise RunCancelled("Playground run cancelled")
