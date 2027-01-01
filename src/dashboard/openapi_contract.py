"""Curated read-only API discovery. Existing dispatch and access rules apply."""

from src.version import BRAIN5D_VERSION_DISPLAY

from .models import JSONValue

OBSERVATIONS = (
    ("/healthz", "getHealth", "Service health", "System"),
    ("/api/status", "getStatus", "Current runtime observation", "Runtime"),
    ("/api/state", "getState", "Alias of current runtime observation", "Runtime"),
    ("/api/components", "getComponents", "Component inventory", "Runtime"),
    ("/api/integration/status", "getIntegration", "Integration status", "Runtime"),
    ("/api/gate/status", "getGates", "Source-bound gate and CI status", "Verification"),
    ("/api/releases", "getReleases", "Release history", "Verification"),
    ("/api/releases/current", "getCurrentRelease", "Current release", "Verification"),
    ("/api/research", "getResearch", "Research catalogue metadata", "Research"),
    (
        "/api/experiment/workflow/catalog",
        "getWorkflowCatalog",
        "Operational workflow catalogue",
        "Research",
    ),
    (
        "/api/publication/research-networks",
        "getResearchNetworks",
        "Public research network links",
        "Research",
    ),
    ("/api/embodiment/sensors", "getSensors", "Sensor inventory", "Embodiment"),
    ("/api/embodiment/gateways", "getGateways", "Gateway inventory", "Embodiment"),
    ("/api/cognition/status", "getCognition", "Cognition status", "Embodiment"),
)


def build_openapi_contract() -> dict[str, JSONValue]:
    """Describe only reviewed observation routes; do not infer permissions."""
    paths: dict[str, JSONValue] = {}
    for path, operation, summary, tag in OBSERVATIONS:
        paths[path] = {
            "get": {
                "operationId": operation,
                "summary": summary,
                "tags": [tag],
                "responses": {
                    "200": {
                        "description": (
                            "Observation payload. Availability or status does not "
                            "prove a scientific claim."
                        ),
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "additionalProperties": True,
                                }
                            }
                        },
                    },
                    "default": {"description": "Existing server error response"},
                },
            }
        }
    return {
        "openapi": "3.1.0",
        "info": {
            "title": "MHRN Dashboard Observation API",
            "version": BRAIN5D_VERSION_DISPLAY,
            "description": (
                "Initial curated read-only subset, not the full operator API. "
                "Response fields may evolve. Existing access controls apply."
            ),
        },
        "servers": [{"url": "/"}],
        "x-mhrn-coverage": "curated-read-only-subset",
        "x-mhrn-documented-operation-count": len(OBSERVATIONS),
        "paths": paths,
    }
