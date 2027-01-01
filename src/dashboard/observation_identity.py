"""Ephemeral UI observation identity for native dashboard telemetry.

This is not a simulation seed, state digest, run ID, or evidence. The opaque
identifier is assigned to an actual native controller/network pair and changes
when that pair changes or a verified restore invalidates the observation.
"""

from __future__ import annotations

from dataclasses import dataclass
from threading import Lock
from uuid import uuid4
from weakref import ReferenceType, ref


@dataclass(frozen=True, slots=True)
class _Identity:
    controller: ReferenceType[object]
    network: ReferenceType[object]
    token: str


_lock = Lock()
_identities: dict[int, _Identity] = {}
_missing = object()


def native_observation_generation(
    controller: object | None, network: object | None
) -> str | None:
    """Return the actual native pair's UI identity; unknown for other sources."""
    if controller is None or network is None:
        return None
    # An injected backend may own state independently of the native object.
    # Its generation cannot be inferred from that object, so fail closed.
    if getattr(controller, "backend", _missing) is not None:
        return None
    if getattr(controller, "network", _missing) is not network:
        return None
    try:
        controller_ref = ref(controller)
        network_ref = ref(network)
    except TypeError:
        return None
    with _lock:
        if getattr(controller, "network", _missing) is not network:
            return None
        expired = [
            key
            for key, entry in _identities.items()
            if entry.controller() is None or entry.network() is None
        ]
        for key in expired:
            del _identities[key]
        key = id(controller)
        entry = _identities.get(key)
        if (
            entry is not None
            and entry.controller() is controller
            and entry.network() is network
        ):
            return entry.token
        # OS entropy only; never consume the simulation's deterministic RNG.
        token = uuid4().hex
        _identities[key] = _Identity(controller_ref, network_ref, token)
        return token


def invalidate_observation_generation(controller: object) -> None:
    """Invalidate a known runtime replacement boundary before attaching state."""
    with _lock:
        key = id(controller)
        entry = _identities.get(key)
        if entry is not None and entry.controller() is controller:
            del _identities[key]
