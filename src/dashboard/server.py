"""Dependency-free local HTTP server for the MHRN operator dashboard.

The dashboard server is intentionally lightweight and uses only Python's
standard HTTP server infrastructure.

Architecture
------------
The DashboardServer instance owns all runtime-facing dependencies:

- DashboardStateStore
- SnapshotHeatmapSource
- OperatorBridge
- DocumentationSource

The request handler never relies on module-global runtime state. In
particular, the OperatorBridge is obtained exclusively through the active
DashboardServer instance.

This is important because the dashboard, controller and MHRN runtime
must operate inside one coherent application process.

API requests are strictly separated from SPA/static-file routing:
unknown ``/api/...`` paths always return JSON errors and can never fall
through to ``index.html``.

Mutation is possible only through explicit operator endpoints.
"""

from __future__ import annotations

import argparse
import base64
import datetime
import ipaddress
import json
import math
import os
import secrets
import signal
import socket
import subprocess
import threading
import time
from collections.abc import Mapping
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Iterable, Protocol, cast
from urllib.parse import parse_qs, quote, unquote, urlencode, urlparse
from urllib.request import Request, urlopen

from src.config.loader import ConfigDict
from src.core.spatial_index import unpack_coords
from src.embodiment import (
    ConnectionManager,
    GatewayCondition,
    GatewayGuardError,
    GatewayRuntime,
    GatewayState,
    NeuralSymbiosisCatalog,
    SensorActivationService,
    specialized_area_contract,
)
from src.learning import (
    LearningDataPartition,
    LearningObjective,
    LearningPlanOrigin,
    LearningPreparationService,
    LearningSourceRef,
)
from src.profiles import (
    ProfileCompatibilityError,
    ProfileError,
    ProfileNotFoundError,
    ProfileService,
)
from src.research.protocol_registry import OPERATIONAL_RUNNERS, protocol_by_id
from src.research_assistant import (
    AIRRPipeline,
    AnalysisBackend,
    ChatBackend,
    ResearchChat,
    chat_backend_from_text_backend,
    write_artifact_review,
    write_human_review,
)
from src.research_assistant.local_fallback_backend import (
    LocalFallbackBackend,
    create_local_fallback_backend,
)
from src.research_assistant.ollama_backend import OllamaBackend

from .control_http import handle_control_get, handle_control_post
from .control_service import DashboardControlService
from .current_release_projection import project_current_release
from .development_timeline import build_development_timeline
from .docs_source import DocumentationSource, create_docs_source
from .embedding_jobs import EmbeddingJobError, list_embedding_jobs, run_embedding_job
from .experiment_archive import ExperimentArchiveError, ExperimentArchiveService
from .experiment_evaluation import (
    ExperimentEvaluationError,
    read_experiment_evaluation,
    write_experiment_evaluation,
)
from .experiment_organizer import ExperimentOrganizerService
from .experiment_resources import ExperimentResourceMonitor
from .experiment_workflow import (
    ExperimentWorkflowService,
    write_experiment_summary,
)
from .external_review import build_external_review_status
from .file_manager import register_file_manager_routes
from .gate_status import GateStatusBuilder
from .heatmap_source import SnapshotHeatmapSource, create_heatmap_source
from .integration_status import IntegrationStatusBuilder
from .live_projection import (
    ActivityWindowAccumulator,
    compute_io_flow,
    compute_population_data,
    compute_rate_histogram,
    compute_spike_raster,
)
from .model_lab_api import ModelLabService
from .models import (
    ExperimentSession,
    JSONScalar,
    JSONValue,
    ParameterChangeRecord,
    ParameterSchema,
    PendingParameterChange,
)
from .network_design_api import PREFIX as NETWORK_DESIGN_PREFIX
from .network_design_api import get_design, post_design
from .network_inspector import NetworkInspector
from .observation_identity import (
    invalidate_observation_generation,
    native_observation_generation,
)
from .openapi_contract import build_openapi_contract
from .operator_bridge import OperatorBridge
from .playground_api import (
    PlaygroundBusyError,
    PlaygroundRateLimitError,
    get_playground,
    post_playground,
)
from .release_timeline import build_release_timeline
from .research_source import ResearchSource, create_research_source
from .review_inbox import build_review_inbox
from .scientific_metrics import build_scientific_metrics
from .state import DashboardStateStore
from .structural_api import StructuralCommandResult

# ============================================================================
# Paths and limits
# ============================================================================

_STATIC_ROOT = Path(__file__).with_name("static")
_DEFAULT_DOCS_ROOT = Path(__file__).resolve().parents[2] / "docs"
_DEFAULT_RESEARCH_ROOT = Path(__file__).resolve().parents[2] / "research"

_MAX_BODY_SIZE = 64 * 1024
_MAX_HISTORY_LIMIT = 1000

_ALLOWED_STATIC_EXTENSIONS = {
    ".html",
    ".json",
    ".css",
    ".js",
    ".svg",
    ".ico",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
}


# ============================================================================
# Exceptions
# ============================================================================


class DashboardError(Exception):
    """Base class for dashboard request errors."""


class InvalidRequestError(DashboardError):
    """Raised when an HTTP request cannot be validated."""


class BridgeNotConfiguredError(DashboardError):
    """Raised when an operator command requires an unavailable bridge."""


class RequestBodyTooLargeError(DashboardError):
    """Raised when an incoming JSON request exceeds the configured limit."""


class UnsupportedMediaTypeError(DashboardError):
    """Raised when a JSON endpoint receives an unsupported content type."""


class _RuntimeIOCapable(Protocol):
    """Optional operator I/O capability without widening RuntimeNetworkLike."""

    def is_input_cell(self, neuron_id: int) -> bool: ...

    def inject_current(self, neuron_id: int, current: float) -> None: ...


# ============================================================================
# HTTP server
# ============================================================================


class DashboardServer(ThreadingHTTPServer):
    """Threaded MHRN dashboard HTTP server.

    All dependencies used by request handlers are stored on this server
    instance. No mutable module-global runtime state is used.
    """

    allow_reuse_address = True
    daemon_threads = True
    # A browser opens bursts of parallel ES-module and asset connections.
    # The stdlib's older backlog of five rejects some on Windows.
    request_queue_size = 64

    def __init__(
        self,
        address: tuple[str, int],
        state: DashboardStateStore,
        heatmaps: SnapshotHeatmapSource | None,
        structural_bridge: OperatorBridge | None = None,
        docs_source: DocumentationSource | None = None,
        research_source: ResearchSource | None = None,
        connection_manager: ConnectionManager | None = None,
        gateway_state_path: Path | None = None,
        profiles_root: Path | None = None,
        experience: Any | None = None,
    ) -> None:
        super().__init__(address, DashboardRequestHandler)

        self.dashboard_state = state
        self.model_lab = ModelLabService()
        self.experiment_resources = ExperimentResourceMonitor()
        self.heatmap_source = heatmaps
        self.structural_bridge = structural_bridge
        self.docs_source = docs_source
        self.research_source = research_source
        self.research_ai_backend: AnalysisBackend | None = None
        self.research_chat_backend: ChatBackend | None = None
        self.research_chat_context_chars = 24_000
        self.research_chat_web_search_enabled = False
        self.research_chat_system_prompt = ""
        self.research_chat_handoff_prompt = ""
        self.research_chat_vision_enabled = False
        self.research_chat_tools_enabled = False
        self.research_chat_config_path: Path | None = None
        self.experience = experience
        self.research_chat_oauth_state: str | None = None
        self.research_chat_oauth_token: str | None = None
        self.research_chat_ollama_backend: OllamaBackend | None = None
        self.research_chat_ollama_fallback_backend: OllamaBackend | None = None
        self.research_chat_fallback_backend: LocalFallbackBackend | None = None
        self.research_chat_settings: dict[str, JSONValue] = {
            "provider": "unconfigured",
            "model": None,
            "endpoint": None,
            "temperature": 0.0,
            "top_p": 0.9,
            "max_tokens": 2048,
            "max_context_chars": 24_000,
            "read_only": True,
            "vision_enabled": False,
            "tools_enabled": False,
            "system_prompt": "",
            "handoff_prompt": "",
        }
        self.connection_manager = connection_manager or ConnectionManager()
        self.sensor_activation = SensorActivationService(self.connection_manager)
        self.gateway_state_path = gateway_state_path
        self.gateway_runtime = (
            GatewayRuntime.load(gateway_state_path)
            if gateway_state_path is not None
            else GatewayRuntime()
        )
        self.profile_service = ProfileService(profiles_root or Path("profiles"))
        self.embodiment_pipeline_config: dict[str, bool] = {
            "sensor": False,
            "encoder": False,
            "snn": False,
            "decoder": False,
            "actuator": False,
            "feedback": False,
        }
        self.embodiment_pipeline_lock = threading.Lock()


# ============================================================================
# Request handler
# ============================================================================


class DashboardRequestHandler(BaseHTTPRequestHandler):
    """HTTP request handler for MHRN dashboard and operator APIs."""

    from src.version import BRAIN5D_VERSION_DISPLAY

    server_version = f"Brain5DDashboard/{BRAIN5D_VERSION_DISPLAY}"

    @property
    def dashboard_server(self) -> DashboardServer:
        """Return the concrete MHRN dashboard server."""
        return cast(DashboardServer, self.server)

    # ========================================================================
    # Bridge access
    # ========================================================================

    def _require_bridge(self) -> OperatorBridge:
        """Return the active OperatorBridge or raise a service error."""
        bridge = self.dashboard_server.structural_bridge

        if bridge is None:
            raise BridgeNotConfiguredError(
                "Structural operator bridge is not configured."
            )

        return bridge

    def _model_lab_local_only(self) -> bool:
        """Reject non-loopback, DNS-rebinding and cross-origin model requests."""
        try:
            if not ipaddress.ip_address(self.client_address[0]).is_loopback:
                return False
            host = self.headers.get("Host", "")
            target = urlparse(f"http://{host}")
            if (
                target.hostname not in {"localhost", "127.0.0.1", "::1"}
                or target.port != self.dashboard_server.server_address[1]
                or target.path
                or target.params
                or target.query
                or target.fragment
                or target.username is not None
            ):
                return False
            origin = self.headers.get("Origin")
            if origin is not None and origin != f"http://{host}":
                return False
            return self.headers.get("Sec-Fetch-Site", "same-origin") in {
                "same-origin",
                "none",
            }
        except ValueError:
            return False

    def _observed_status_payload(self) -> dict[str, JSONValue]:
        """Bind only source-stamped snapshots to the current native generation."""
        server = self.dashboard_server
        snapshot = server.dashboard_state.snapshot()
        payload = snapshot.to_json()
        runtime = dict(snapshot.runtime)
        bridge = server.structural_bridge
        controller = getattr(bridge, "controller", None)
        network = getattr(controller, "network", None)
        current = native_observation_generation(controller, network)
        published = runtime.get("observation_generation")
        # The snapshot producer must stamp its own actual source network. A
        # controller-side token by itself cannot validate an older publication.
        matched = current is not None and current == published
        state = getattr(controller, "state", None) if matched else None
        # Invalidate if replacement occurred while reading the controller state.
        if matched and native_observation_generation(controller, network) != current:
            matched = False
        runtime["observation_generation"] = current if matched else None
        runtime["observation_controller_state"] = (
            str(getattr(state, "value", state))
            if matched and state is not None
            else None
        )
        payload["runtime"] = runtime
        return payload

    # ========================================================================
    # GET
    # ========================================================================

    def do_GET(self) -> None:
        server = self.dashboard_server
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        try:
            # ----------------------------------------------------------------
            # Playground API — non-canonical, non-evidential
            # ----------------------------------------------------------------

            if path in {"/openapi.json", "/api/openapi.json"}:
                self._send_json(build_openapi_contract())
                return

            if path.startswith(NETWORK_DESIGN_PREFIX):
                if not self._model_lab_local_only():
                    self._send_json(
                        {"error": "Network design is local-only"}, HTTPStatus.FORBIDDEN
                    )
                    return
                design_get = (
                    get_design(path.removeprefix(NETWORK_DESIGN_PREFIX))
                    if not query
                    else None
                )
                if design_get is None:
                    self._send_api_not_found(path)
                else:
                    self._send_json(cast(Mapping[str, JSONValue], design_get))
                return

            if path.startswith("/api/model-lab/"):
                if not self._model_lab_local_only():
                    self._send_json(
                        {"error": "Model lab is local-only"}, HTTPStatus.FORBIDDEN
                    )
                elif path == "/api/model-lab/status" and not query:
                    self._send_json(
                        cast(Mapping[str, JSONValue], server.model_lab.status())
                    )
                else:
                    self._send_api_not_found(path)
                return

            if path.startswith("/api/playground/"):
                payload = get_playground(path, query)
                if payload is None:
                    self._send_api_not_found(path)
                else:
                    self._send_json(cast(Mapping[str, JSONValue], payload))
                return

            # ----------------------------------------------------------------
            # Debug / diagnostics
            # ----------------------------------------------------------------

            if path == "/api/debug/bridge":
                bridge = server.structural_bridge

                self._send_json(
                    {
                        "bridge_exists": bridge is not None,
                        "bridge_type": (
                            f"{type(bridge).__module__}.{type(bridge).__qualname__}"
                            if bridge is not None
                            else None
                        ),
                        "server_id": id(server),
                        "controller_exists": (
                            bridge is not None
                            and getattr(bridge, "controller", None) is not None
                        ),
                    }
                )
                return

            # ----------------------------------------------------------------
            # Control API
            # ----------------------------------------------------------------

            if path == "/api/control":
                bridge = self._require_bridge()

                # Transitional adapter boundary:
                #
                # DashboardControlService currently declares a concrete
                # RuntimeController type while OperatorBridge exposes its own
                # controller contract. The controller architecture should be
                # unified separately. Runtime behavior is intentionally not
                # altered here.
                service = DashboardControlService(cast(Any, bridge.controller))

                handle_control_get(self, service)
                return

            # ----------------------------------------------------------------
            # Dashboard state
            # ----------------------------------------------------------------

            if path in {"/api/status", "/api/state"}:
                self._send_json(self._observed_status_payload())
                return

            if path == "/api/config":
                snapshot = server.dashboard_state.snapshot()
                self._send_json({"runtime": snapshot.runtime})
                return

            if path == "/api/runtime/io":
                self._send_runtime_io()
                return

            # ----------------------------------------------------------------
            # Operator Workbench: components, parameters, health
            # ----------------------------------------------------------------

            if path == "/api/components":
                self._send_components()
                return

            if path.startswith("/api/components/"):
                self._send_component(path[len("/api/components/") :])
                return

            if path == "/api/parameters":
                self._send_parameters()
                return

            if path.startswith("/api/parameters/"):
                remainder = path[len("/api/parameters/") :]
                if remainder == "pending":
                    self._send_pending_parameters()
                    return
                self._send_parameter(remainder)
                return

            if path == "/api/health":
                self._send_health()
                return

            if path == "/api/experiment/mode":
                self._send_experiment_mode()
                return

            if path == "/api/experiment/sessions":
                self._send_experiment_sessions()
                return

            if path == "/api/experiment/resources":
                self._send_json(
                    cast(dict[str, JSONValue], server.experiment_resources.status())
                )
                return

            if path == "/api/experiment/workflow/catalog":
                self._send_experiment_workflow_catalog()
                return

            if path == "/api/embodiment/state":
                self._send_embodiment_state()
                return

            if path == "/api/cognition/state":
                self._send_cognition_state()
                return

            if path == "/api/cognition/status":
                self._send_cognition_status()
                return

            if path == "/api/cognition/memory":
                self._send_cognition_memory()
                return

            if path == "/api/cognition/memory/episodes":
                limit = self._query_int(query, "limit", default=32, maximum=128)
                self._send_cognition_episodes(limit)
                return

            if path == "/api/cognition/predictions":
                limit = self._query_int(query, "limit", default=32, maximum=128)
                self._send_cognition_predictions(limit)
                return

            if path == "/api/cognition/world-model":
                self._send_cognition_world_model()
                return

            if path == "/api/cognition/behavior-profile":
                self._send_cognition_behavior_profile()
                return

            if path == "/api/embodiment/metrics":
                self._send_embodiment_metrics()
                return

            if path == "/api/embodiment/history":
                limit = self._query_int(query, "limit", default=100, maximum=1000)
                self._send_embodiment_history(limit)
                return

            if path == "/api/embodiment/connections":
                self._send_embodiment_connections()
                return

            if path == "/api/embodiment/sensors":
                self._send_sensor_collection()
                return

            if path.startswith("/api/embodiment/sensors/"):
                self._send_sensor_detail(path)
                return

            if path == "/api/embodiment/pipeline":
                self._send_embodiment_pipeline()
                return

            if path == "/api/embodiment/neural-symbiosis":
                self._send_neural_symbiosis()
                return

            if path == "/api/embodiment/gateways":
                self._send_gateway_collection()
                return

            if path.startswith("/api/embodiment/gateways/"):
                self._send_gateway_detail(path)
                return

            if path == "/api/embodiment/gateway-experiments":
                self._send_gateway_experiments()
                return

            if path == "/api/profiles":
                self._send_json(
                    cast(dict[str, JSONValue], server.profile_service.list_profiles())
                )
                return

            if path == "/api/profiles/current":
                current = server.profile_service.current()
                self._send_json(
                    {"profile": cast(JSONValue, current), "active": current is not None}
                )
                return

            if path.endswith("/export") and path.startswith("/api/profiles/"):
                profile_id = unquote(path[len("/api/profiles/") : -len("/export")])
                content = server.profile_service.export_zip(profile_id)
                self._send_bytes(
                    content, "application/zip", f"{profile_id}.mhrn-profile.zip"
                )
                return

            if path.endswith("/history") and path.startswith("/api/profiles/"):
                profile_id = unquote(path[len("/api/profiles/") : -len("/history")])
                self._send_json(
                    cast(
                        dict[str, JSONValue], server.profile_service.history(profile_id)
                    )
                )
                return

            if path.endswith("/snapshots") and path.startswith("/api/profiles/"):
                profile_id = unquote(path[len("/api/profiles/") : -len("/snapshots")])
                profile = server.profile_service.get(profile_id)
                binding = profile.get("snapshot_binding")
                self._send_json(
                    {
                        "profile_id": profile_id,
                        "snapshots": [cast(JSONValue, binding)] if binding else [],
                    }
                )
                return

            if path.startswith("/api/profiles/"):
                profile_id = unquote(path[len("/api/profiles/") :])
                self._send_json(
                    cast(dict[str, JSONValue], server.profile_service.get(profile_id))
                )
                return

            # ----------------------------------------------------------------
            # Heatmaps / snapshots
            # ----------------------------------------------------------------

            if path == "/api/heatmap":
                self._serve_heatmap(query)
                return

            if path == "/api/live/projection":
                self._serve_live_projection(query)
                return

            if path == "/api/live/io-flow":
                self._serve_live_io_flow()
                return

            if path == "/api/live/population":
                self._serve_live_population()
                return

            if path == "/api/live/histogram":
                self._serve_live_histogram(query)
                return

            if path == "/api/live/raster":
                self._serve_live_raster()
                return

            if path == "/api/science/metrics":
                self._serve_scientific_metrics()
                return

            if path == "/api/snapshots":
                self._serve_snapshots()
                return

            if path == "/api/snapshot-info":
                self._serve_snapshot_info()
                return

            # ----------------------------------------------------------------
            # Documentation
            # ----------------------------------------------------------------

            if path == "/api/docs":
                self._serve_docs(query)
                return

            if path == "/api/docs/tree":
                self._serve_docs_tree()
                return

            if path == "/api/docs/statistics":
                self._serve_docs_statistics()
                return

            if path == "/api/docs/search":
                self._serve_docs_search(query)
                return

            if path.startswith("/api/docs-files/"):
                self._serve_doc_file(path, query)
                return

            # ----------------------------------------------------------------
            # Research API (B5D-SEF)
            # ----------------------------------------------------------------

            if path == "/api/research":
                self._serve_research_summary()
                return
            if path == "/api/learning/preparation":
                self._list_learning_preparations()
                return

            if path == "/api/research/documents":
                self._serve_research_documents()
                return

            if path == "/api/research/reports":
                self._serve_research_reports()
                return

            if path == "/api/research/external-review":
                source = self._require_research_source()
                self._send_json(build_external_review_status(source.root().parent))
                return

            if path == "/api/research/reviews":
                source = self._require_research_source()
                self._send_json(build_review_inbox(source.root()))
                return

            if path == "/api/research/ai-reports":
                self._serve_ai_reports(query)
                return

            if path == "/api/research/chat/settings":
                self._send_json(self.dashboard_server.research_chat_settings)
                return
            if path == "/api/research/chat/health":
                self._research_chat_health()
                return
            if path == "/api/research/chat/providers":
                self._research_chat_providers()
                return
            if path == "/api/research/chat/oauth/start":
                self._research_chat_oauth_start()
                return
            if path == "/api/research/chat/oauth/callback":
                self._research_chat_oauth_callback(query)
                return

            if path.startswith("/api/research/ai-reports/"):
                self._serve_ai_report(path)
                return

            if path == "/api/research/experiments":
                self._serve_research_experiments()
                return

            if path == "/api/research/experiments/archive":
                self._serve_archived_experiments()
                return
            if path.startswith("/api/research/experiments/") and path.endswith(
                "/evaluation"
            ):
                self._serve_experiment_evaluation(path)
                return
            if path == "/api/research/experiment-series":
                self._serve_experiment_series()
                return
            if path == "/api/research/analysis-jobs":
                self._serve_analysis_jobs()
                return

            if path.startswith("/api/research-files/"):
                self._serve_research_file(path)
                return

            # ----------------------------------------------------------------
            # Unified File Manager (Research + Docs combined)
            # ----------------------------------------------------------------

            if register_file_manager_routes(
                self,
                path,
                query,
                self.dashboard_server.research_source,
                self.dashboard_server.docs_source,
            ):
                return

            # ----------------------------------------------------------------
            # Structural API
            # ----------------------------------------------------------------

            if path.startswith("/api/structural/"):
                self._serve_structural_get(path, query)
                return

            # ----------------------------------------------------------------
            # Network Inspector (real 5D coordinates, Phase 8/9)
            # ----------------------------------------------------------------

            if path.startswith("/api/network/"):
                self._serve_network_get(path, query)
                return

            # ----------------------------------------------------------------
            # Integration Status (real backend data, Phase 14)
            # ----------------------------------------------------------------

            if path == "/api/settings/network":
                self._serve_network_settings()
                return

            if path == "/api/integration/status":
                self._serve_integration_status()
                return

            # ----------------------------------------------------------------
            # Alpha.5 Release Gate Status (dynamic, evidence-based)
            # ----------------------------------------------------------------

            if path == "/api/gate/status":
                self._serve_gate_status()
                return

            # ----------------------------------------------------------------
            # Release history (immutable release records + current development)
            # ----------------------------------------------------------------

            if path == "/api/releases":
                self._serve_releases()
                return

            if path == "/api/releases/timeline":
                self._serve_release_timeline()
                return

            if path == "/api/release/development-timeline":
                self._serve_development_timeline()
                return

            if path == "/api/releases/current":
                self._serve_release_current()
                return

            # ----------------------------------------------------------------
            # Current scientific publication
            # ----------------------------------------------------------------

            if path == "/api/publication/current":
                requested_language = query.get("lang", ["en"])[0]
                self._serve_current_publication(requested_language)
                return

            if path == "/api/publication/research-networks" and not query:
                self._serve_public_research_networks()
                return

            if path == "/api/publication/imprint":
                self._serve_publication_imprint()
                return

            # ----------------------------------------------------------------
            # Runtime Errors (dedicated endpoint, Phase 5)
            # ----------------------------------------------------------------

            if path == "/api/errors":
                bridge = server.structural_bridge
                if bridge is None:
                    self._send_json({"available": False, "count": None, "events": []})
                    return
                limit = self._query_int(query, "limit", default=100, maximum=1000)
                errors = bridge.runtime_errors()
                if limit > 0 and limit < len(errors):
                    errors = errors[-limit:]
                self._send_json(
                    {
                        "available": True,
                        "count": len(errors),
                        "events": cast(list[JSONValue], errors),
                    }
                )
                return

            # ----------------------------------------------------------------
            # Health
            # ----------------------------------------------------------------

            if path == "/healthz":
                self._send_json(
                    {
                        "status": "ok",
                        "version": self.server_version,
                        "bridge_configured": (server.structural_bridge is not None),
                    }
                )
                return

            # ----------------------------------------------------------------
            # IMPORTANT:
            # API paths must NEVER fall through into SPA/static routing.
            # ----------------------------------------------------------------

            if path.startswith("/api/"):
                self._send_api_not_found(path)
                return

            # ----------------------------------------------------------------
            # Static / SPA
            # ----------------------------------------------------------------

            self._serve_static(path)

        except Exception as exc:
            self._handle_exception(exc)

    # ========================================================================
    # POST
    # ========================================================================

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        try:
            # ----------------------------------------------------------------
            # Playground API — non-canonical, non-evidential
            # ----------------------------------------------------------------

            if path.startswith(NETWORK_DESIGN_PREFIX):
                if not self._model_lab_local_only():
                    self._send_json(
                        {"error": "Network design is local-only"}, HTTPStatus.FORBIDDEN
                    )
                    return
                if parsed.query:
                    self._send_api_not_found(path)
                    return
                operation = path.removeprefix(NETWORK_DESIGN_PREFIX)
                if (
                    operation
                    in {"gate/trace", "recurrent/trace", "native-hidden/trace"}
                    and self.dashboard_server.dashboard_state.snapshot().experiment_state.active_session
                    is not None
                ):
                    self._send_json(
                        {"error": "Active experiment session; trace paused"},
                        HTTPStatus.CONFLICT,
                    )
                    return
                body_design = self._read_json_object()
                try:
                    design_post = post_design(operation, body_design)
                except (KeyError, TypeError, ValueError, OverflowError) as exc:
                    self._send_json(
                        {"error": str(exc), "scientific_evidence": False},
                        HTTPStatus.BAD_REQUEST,
                    )
                    return
                if design_post is None:
                    self._send_api_not_found(path)
                else:
                    self._send_json(cast(Mapping[str, JSONValue], design_post))
                return

            if path.startswith("/api/model-lab/"):
                if not self._model_lab_local_only():
                    self._discard_rejected_model_lab_body()
                    self._send_json(
                        {"error": "Model lab is local-only"}, HTTPStatus.FORBIDDEN
                    )
                    return
                if parsed.query or path.removeprefix("/api/model-lab/") not in {
                    "practice/new",
                    "practice/train",
                    "practice/predict",
                    "practice/close",
                    "practice/save",
                    "practice/load",
                    "practice/reset",
                    "reference/predict",
                }:
                    self._discard_rejected_model_lab_body()
                    self._send_api_not_found(path)
                    return
                if int(self.headers.get("Content-Length", "0")) > 8192:
                    self._discard_rejected_model_lab_body()
                    self._send_json(
                        {"error": "Model lab request too large"},
                        HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
                    )
                    return
                if (
                    path != "/api/model-lab/practice/close"
                    and self.dashboard_server.dashboard_state.snapshot().experiment_state.active_session
                    is not None
                ):
                    self._discard_rejected_model_lab_body()
                    self._send_json(
                        {"error": "Active experiment session; pause model practice"},
                        HTTPStatus.CONFLICT,
                    )
                    return
                body = self._read_json_object()
                model_lab_result = self.dashboard_server.model_lab.post(
                    path.removeprefix("/api/model-lab/"), body
                )
                self._send_json(cast(Mapping[str, JSONValue], model_lab_result))
                return

            if path.startswith("/api/playground/"):
                body = self._read_json_object()
                try:
                    payload = post_playground(path, body)
                except Exception as exc:
                    run_evidence = getattr(exc, "run_evidence", None)
                    if not isinstance(run_evidence, Mapping):
                        raise
                    status_code = getattr(
                        exc, "run_http_status", HTTPStatus.INTERNAL_SERVER_ERROR
                    )
                    self._send_json(
                        {
                            "error": str(exc),
                            "run_evidence": cast(JSONValue, run_evidence),
                        },
                        HTTPStatus(cast(int, status_code)),
                    )
                    return
                if payload is None:
                    self._send_api_not_found(path)
                else:
                    self._send_json(cast(Mapping[str, JSONValue], payload))
                return

            # ----------------------------------------------------------------
            # Control API
            # ----------------------------------------------------------------

            if path == "/api/control":
                bridge = self._require_bridge()

                service = DashboardControlService(cast(Any, bridge.controller))

                handle_control_post(self, service)
                return

            # ----------------------------------------------------------------
            # Structural / runtime operator commands
            # ----------------------------------------------------------------

            if path == "/api/runtime/io/inject":
                bridge = self._require_bridge()
                body = self._read_json_object()
                self._send_runtime_io_injection(bridge, body)
                return

            if path.startswith("/api/structural/") or path.startswith("/api/runtime/"):
                bridge = self._require_bridge()
                body = self._read_json_object()

                result = self._dispatch_structural_post(
                    bridge,
                    path,
                    body,
                )

                if result is None:
                    self._send_api_not_found(path)
                    return

                self._send_command_result(result)
                return

            if path.startswith("/api/experiments/") and "/gateway/" in path:
                body = self._read_json_object()
                self._gateway_action(path, body)
                return

            if path == "/api/profiles/import":
                body = self._read_json_object()
                encoded = body.get("archive_base64")
                if not isinstance(encoded, str):
                    raise InvalidRequestError("archive_base64 is required")
                try:
                    archive = base64.b64decode(encoded, validate=True)
                except ValueError as exc:
                    raise InvalidRequestError("archive_base64 is invalid") from exc
                profile_id = body.get("profile_id")
                profile_imported = self.dashboard_server.profile_service.import_zip(
                    archive,
                    profile_id=profile_id if isinstance(profile_id, str) else None,
                )
                self._send_json(
                    cast(
                        dict[str, JSONValue], {"ok": True, "profile": profile_imported}
                    )
                )
                return

            if path == "/api/profiles":
                body = self._read_json_object()
                source = body.pop("source", None)
                if source == "current_runtime":
                    body["runtime"] = dict(
                        self.dashboard_server.dashboard_state.snapshot().runtime
                    )
                    body["provenance"] = {
                        "source": "current_runtime",
                        "history": [],
                        "autonomous_profile_mutation": {
                            "enabled": False,
                            "status": "locked",
                        },
                    }
                requested_profile_id = body.get("profile_id")
                requested_name = body.get("name")
                profile_created = self.dashboard_server.profile_service.create(
                    body,
                    profile_id=(
                        requested_profile_id
                        if isinstance(requested_profile_id, str)
                        else None
                    ),
                    name=requested_name if isinstance(requested_name, str) else None,
                )
                self._send_json(
                    cast(
                        dict[str, JSONValue], {"ok": True, "profile": profile_created}
                    ),
                    HTTPStatus.CREATED,
                )
                return

            if path.startswith("/api/profiles/"):
                remainder = path[len("/api/profiles/") :]
                parts = [unquote(part) for part in remainder.split("/") if part]
                if not parts:
                    self._send_api_not_found(path)
                    return
                profile_id = parts[0]
                body = self._read_json_object()
                profile_service = self.dashboard_server.profile_service
                if len(parts) == 2 and parts[1] == "load":
                    profile_result: dict[str, Any] = profile_service.load(
                        profile_id, with_state=body.get("with_state") is True
                    )
                    self._apply_profile_runtime(profile_result)
                elif len(parts) == 2 and parts[1] == "save-state":
                    snapshot_value = body.get("snapshot_path", "artifacts/latest.b5d")
                    if not isinstance(snapshot_value, str):
                        raise InvalidRequestError("snapshot_path must be a string")
                    restore_artifacts: dict[str, object] | None = None
                    restore_fields = (
                        "journal_path",
                        "checkpoint_path",
                        "config_path",
                        "recovered_path",
                        "structural_journal_path",
                        "create_homeostasis_engine",
                        "create_learning_engine",
                    )
                    if any(field in body for field in restore_fields):
                        restore_artifacts = {
                            field: body[field]
                            for field in restore_fields
                            if field in body
                        }
                    profile_result = {
                        "profile": profile_service.save_state(
                            profile_id,
                            Path(snapshot_value),
                            restore_artifacts=restore_artifacts,
                        )
                    }
                elif len(parts) == 2 and parts[1] == "clone":
                    clone_name = body.get("name")
                    clone_profile_id = body.get("profile_id")
                    profile_result = profile_service.clone(
                        profile_id,
                        name=clone_name if isinstance(clone_name, str) else None,
                        profile_id_new=(
                            clone_profile_id
                            if isinstance(clone_profile_id, str)
                            else None
                        ),
                    )
                elif len(parts) == 2 and parts[1] == "archive":
                    profile_result = {"profile": profile_service.archive(profile_id)}
                elif len(parts) == 2 and parts[1] == "rollback":
                    revision = body.get("revision")
                    if (
                        isinstance(revision, bool)
                        or not isinstance(revision, int)
                        or revision < 1
                    ):
                        raise InvalidRequestError("rollback revision must be positive")
                    profile_result = {
                        "profile": profile_service.rollback(profile_id, revision)
                    }
                else:
                    self._send_api_not_found(path)
                    return
                self._send_json(
                    cast(dict[str, JSONValue], {"ok": True, **profile_result})
                )
                return

            # ----------------------------------------------------------------
            # Parameter pending changes
            # ----------------------------------------------------------------

            body = self._read_json_object()

            if path == "/api/parameters/pending/apply":
                self._apply_pending_parameters(body)
                return

            if path == "/api/parameters/pending/save-profile":
                self._apply_pending_parameters(body, save_profile=True)
                return

            if path == "/api/parameters/pending/cancel":
                self._cancel_pending_parameters(body)
                return

            if path == "/api/embodiment/pipeline":
                self._set_embodiment_pipeline(body)
                return

            if path.startswith("/api/embodiment/sensors/"):
                self._set_sensor_state(path, body)
                return

            if path == "/api/cognition/memory/controls":
                self._set_cognition_memory_controls(body)
                return

            if path.startswith("/api/parameters/") and path.endswith("/pending"):
                name = unquote(path[len("/api/parameters/") : -len("/pending")])
                self._set_pending_parameter(name, body)
                return

            # ----------------------------------------------------------------
            # Experiment mode
            # ----------------------------------------------------------------

            if path == "/api/experiment/mode":
                self._set_experiment_mode(body)
                return

            if path == "/api/experiment/session/start":
                self._start_experiment_session(body)
                return

            if path == "/api/experiment/session/stop":
                self._stop_experiment_session(body)
                return

            if path == "/api/experiment/note":
                self._add_experiment_note(body)
                return

            if path == "/api/experiment/workflow/run":
                self._run_experiment_workflow(body)
                return

            if path == "/api/experiment/workflow/batch":
                self._run_experiment_batch(body)
                return

            if path == "/api/research/experiments/archive":
                self._archive_experiment(body)
                return
            if path == "/api/research/experiments/evaluation":
                self._write_experiment_evaluation(body)
                return
            if path == "/api/research/analysis-jobs":
                self._run_analysis_job(body)
                return

            if path == "/api/research/ai-reports/generate":
                self._generate_ai_report(body)
                return

            if path == "/api/research/reviews":
                self._write_artifact_review(body)
                return

            if path == "/api/research/chat":
                self._research_chat(body)
                return

            if path == "/api/learning/run":
                self._run_learning_workflow(body)
                return

            if path == "/api/learning/preparation":
                self._learning_preparation(body)
                return

            if path == "/api/research/chat/settings":
                self._update_research_chat_settings(body)
                return

            if path.startswith("/api/research/ai-reports/") and path.endswith(
                "/review"
            ):
                self._write_ai_review(path, body)
                return

            # ----------------------------------------------------------------
            # Unknown API
            # ----------------------------------------------------------------

            if path.startswith("/api/"):
                self._send_api_not_found(path)
                return

            self._send_json(
                {
                    "error": f"POST is not supported for path: {path}",
                },
                HTTPStatus.METHOD_NOT_ALLOWED,
            )

        except Exception as exc:
            self._handle_exception(exc)

    # ========================================================================
    # PUT
    # ========================================================================

    def do_PUT(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        try:
            # ----------------------------------------------------------------
            # Unified File Manager save endpoint
            # ----------------------------------------------------------------
            if register_file_manager_routes(
                self,
                path,
                query,
                self.dashboard_server.research_source,
                self.dashboard_server.docs_source,
            ):
                return

            if path == "/api/structural/config":
                bridge = self._require_bridge()
                body = self._read_json_object()

                result = bridge.update_structural_config(**body)

                self._send_command_result(result)
                return

            if path.startswith("/api/profiles/"):
                remainder = path[len("/api/profiles/") :]
                if not remainder or "/" in remainder:
                    self._send_api_not_found(path)
                    return
                profile_id = remainder
                body = self._read_json_object()
                reason = body.pop("reason", "profile_update")
                profile_updated = self.dashboard_server.profile_service.update(
                    unquote(profile_id), body, reason=str(reason)
                )
                self._send_json(
                    cast(dict[str, JSONValue], {"ok": True, "profile": profile_updated})
                )
                return

            if path.startswith("/api/"):
                self._send_api_not_found(path)
                return

            self._send_json(
                {
                    "error": f"PUT is not supported for path: {path}",
                },
                HTTPStatus.METHOD_NOT_ALLOWED,
            )

        except Exception as exc:
            self._handle_exception(exc)

    # ========================================================================
    # DELETE
    # ========================================================================

    def do_DELETE(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        # Structural history is deliberately append-only.
        # The dashboard must not silently erase audit history.
        if path == "/api/structural/history":
            self._send_json(
                {
                    "ok": False,
                    "error": (
                        "Structural history is append-only and cannot be "
                        "cleared through the dashboard."
                    ),
                },
                HTTPStatus.METHOD_NOT_ALLOWED,
            )
            return

        if path.startswith("/api/profiles/"):
            profile_id = unquote(path[len("/api/profiles/") :])
            try:
                result = self.dashboard_server.profile_service.delete(profile_id)
                self._send_json(cast(dict[str, JSONValue], {"ok": True, **result}))
            except Exception as exc:
                self._handle_exception(exc)
            return

        if path.startswith("/api/"):
            self._send_api_not_found(path)
            return

        self._send_json(
            {
                "error": f"DELETE is not supported for path: {path}",
            },
            HTTPStatus.METHOD_NOT_ALLOWED,
        )

    # ========================================================================
    # HTTP logging
    # ========================================================================

    def log_message(self, format: str, *args: object) -> None:  # noqa: ARG001
        """Suppress BaseHTTPRequestHandler's default stderr logging.

        Runtime/dashboard logging is handled by MHRN itself.
        """
        return

    # ========================================================================
    # Structural GET
    # ========================================================================

    def _serve_structural_get(
        self,
        path: str,
        query: dict[str, list[str]],
    ) -> None:
        bridge = self._require_bridge()

        if path == "/api/structural/status":
            payload = bridge.structural_status()

        elif path == "/api/structural/proposals":
            proposals = bridge.structural_proposals()

            payload = {
                "proposals": cast(
                    list[JSONValue],
                    proposals,
                )
            }

        elif path == "/api/structural/history":
            limit = self._query_int(
                query,
                "limit",
                default=100,
                maximum=_MAX_HISTORY_LIMIT,
            )

            history = bridge.structural_history(limit)

            payload = {
                "history": cast(
                    list[JSONValue],
                    history,
                )
            }

        elif path == "/api/structural/heatmap":
            kind = query.get(
                "kind",
                ["total_structural_activity"],
            )[0]

            payload = bridge.structural_heatmap(kind)

        elif path == "/api/structural/config":
            payload = bridge.structural_config()

        elif path == "/api/structural/errors":
            payload = {
                "errors": cast(
                    list[JSONValue],
                    bridge.runtime_errors(),
                )
            }

        elif path == "/api/structural/live-loop":
            payload = self._read_structural_live_loop_artifact()

        else:
            self._send_api_not_found(path)
            return

        self._send_json(payload)

    # ========================================================================
    # Structural live loop artifact reader
    # ========================================================================

    def _read_structural_live_loop_artifact(self) -> dict[str, Any]:
        """Read the structural live loop verification artifact.

        Returns a dict with the artifact content, or a minimal error payload
        if the artifact is missing or unparseable.
        """
        artifact_path = (
            _DEFAULT_RESEARCH_ROOT.parent
            / "research"
            / "generated"
            / "verification"
            / "structural_live_loop.json"
        )
        if not artifact_path.exists():
            return {
                "available": False,
                "status": "missing",
                "proofs": {},
                "message": "Artifact not found",
            }
        try:
            data = json.loads(artifact_path.read_text(encoding="utf-8"))
        except Exception as exc:
            return {
                "available": False,
                "status": "unparseable",
                "proofs": {},
                "message": str(exc),
            }

        proofs = data.get("proofs", {})
        if not isinstance(proofs, dict):
            proofs = {}

        return {
            "available": True,
            "status": data.get("status", "unknown"),
            "proofs": proofs,
            "tested_tree_digest": data.get("tested_tree_digest"),
            "message": data.get("message", ""),
        }

    # ========================================================================
    # Network Inspector (real 5D coordinates, Phase 8/9)
    # ========================================================================

    def _experience_configuration(self) -> dict[str, JSONValue]:
        """Explain disabled/not-attached states from the running config only.

        The dashboard never enables an adapter or memory while reading status.
        An absent configuration must remain unknown, not be treated as disabled.
        """
        bridge = self.dashboard_server.structural_bridge
        config: object = getattr(bridge, "config_dict", None)
        raw: object = (
            cast(Mapping[str, object], config).get("experience")
            if isinstance(config, Mapping)
            else None
        )
        profile = cast(Mapping[str, object], raw) if isinstance(raw, Mapping) else None
        enabled = profile.get("enabled", False) if profile is not None else None
        memory = profile.get("memory", {}) if profile is not None else None
        memory_enabled = (
            cast(Mapping[str, object], memory).get("enabled", False)
            if isinstance(memory, Mapping)
            else None
        )
        return {
            "experience_config_enabled": enabled if isinstance(enabled, bool) else None,
            "memory_config_enabled": (
                memory_enabled if isinstance(memory_enabled, bool) else None
            ),
            "experience_attached": self.dashboard_server.experience is not None,
        }

    def _cognition_unavailable(self) -> dict[str, JSONValue]:
        config = self._experience_configuration()
        reason = (
            "experience_disabled_by_config"
            if config["experience_config_enabled"] is False
            else (
                "experience_not_attached"
                if not config["experience_attached"]
                else (
                    "memory_disabled_by_config"
                    if config["memory_config_enabled"] is False
                    else "memory_not_attached"
                )
            )
        )
        return {
            "available": False,
            "status": "unavailable",
            "reason": reason,
            "configuration": config,
            "scientific_status": "engineering_screen_only",
        }

    def _embodiment_payload(self) -> dict[str, JSONValue]:
        snapshot = self.dashboard_server.dashboard_state.snapshot()
        embodiment = snapshot.embodiment
        metrics = embodiment.to_json()
        controller_state = None
        dt = snapshot.parameters.get("simulation.dt_ms")
        if self.dashboard_server.structural_bridge is not None:
            controller = self.dashboard_server.structural_bridge.controller
            runtime = controller.telemetry
            current = native_observation_generation(
                controller, getattr(controller, "network", None)
            )
            if current is not None and current == snapshot.runtime.get(
                "observation_generation"
            ):
                controller_state = str(
                    getattr(controller.state, "value", controller.state)
                )
            metrics["runtime_clock"] = cast(
                JSONValue,
                {
                    "target_hz": runtime.target_hz,
                    "achieved_hz": runtime.ticks_per_second,
                    "simulation_speed_ratio": runtime.simulation_speed_ratio,
                    "dt_ms": dt.value if dt is not None else None,
                    "tick_latency_ms": runtime.tick_latency_ms,
                    "jitter_ms": runtime.jitter_ms,
                    "compute_saturation": runtime.compute_saturation,
                    "runtime_mode": runtime.runtime_mode,
                    "tick_profile": runtime.tick_profile,
                    "max_possible_hz": runtime.max_possible_hz,
                },
            )
        environment_kind = embodiment.environment_kind
        configured = environment_kind != "unconfigured"
        configuration = self._experience_configuration()
        experience = self.dashboard_server.experience
        last_step = getattr(experience, "last_step", None)
        reason = (
            "environment_observed"
            if configured
            else (
                "experience_disabled_by_config"
                if configuration["experience_config_enabled"] is False
                else (
                    "experience_not_attached"
                    if not configuration["experience_attached"]
                    else "awaiting_embodiment_snapshot"
                )
            )
        )
        return {
            "available": configured,
            "configured": configured,
            "tick": snapshot.system.tick,
            "loop_status": (
                "unconfigured"
                if not configured
                else (
                    "configured_awaiting_cycle"
                    if experience is not None and last_step is None
                    else (
                        "cycle_observed"
                        if last_step is not None
                        else "configured_snapshot"
                    )
                )
            ),
            "configuration": configuration,
            "reason": reason,
            "latest_completed_cycle_tick": (
                None if last_step is None else last_step.tick
            ),
            "loop": [
                {
                    "id": "environment",
                    "label": "Environment",
                    "status": environment_kind,
                },
                {
                    "id": "sensor",
                    "label": "Sensor",
                    "status": (
                        "active" if embodiment.active_sensors > 0 else "unavailable"
                    ),
                },
                {
                    "id": "encoder",
                    "label": "Encoder",
                    "status": (
                        "not_reported"
                        if experience is None
                        else (
                            "cycle_observed"
                            if last_step is not None
                            else "configured_awaiting_cycle"
                        )
                    ),
                },
                {
                    "id": "snn",
                    "label": "SNN",
                    "status": controller_state or "unavailable",
                },
                {
                    "id": "decoder",
                    "label": "Decoder",
                    "status": (
                        "not_reported"
                        if experience is None
                        else (
                            "cycle_observed"
                            if last_step is not None
                            else "configured_awaiting_cycle"
                        )
                    ),
                },
                {
                    "id": "actuator",
                    "label": "Actuator",
                    "status": (
                        "active" if embodiment.active_actuators > 0 else "unavailable"
                    ),
                },
            ],
            "metrics": metrics,
            "details": {
                "sensor_values": None,
                "actuator_values": None,
                "environment_state": metrics.get("last_observation_state"),
                "observation_tick": metrics.get("last_observation_tick"),
                "observation_terminated": metrics.get("last_observation_terminated"),
                "observation_truncated": metrics.get("last_observation_truncated"),
                "message": (
                    "Environment observation is published; sensor and actuator "
                    "self-feedback values are not published by the current adapters."
                    if metrics.get("last_observation_state") is not None
                    else (
                        "The running configuration explicitly disables experience.enabled. Select a separate controlled profile before starting; no host hardware is activated automatically."
                        if reason == "experience_disabled_by_config"
                        else "No environment observation is published by the current embodiment runtime. Check the attached ExperienceEngine and the selected profile."
                    )
                ),
            },
        }

    def _send_embodiment_state(self) -> None:
        """Serve the current closed-loop embodiment contract."""
        self._send_json(self._embodiment_payload())

    def _send_cognition_state(self) -> None:
        """Serve bounded memory/profile status without exposing mutation paths."""
        experience = self.dashboard_server.experience
        cognition = None if experience is None else getattr(experience, "memory", None)
        profile = (
            None
            if experience is None
            else getattr(experience, "behavior_profile", None)
        )
        if cognition is None and profile is None:
            self._send_json(
                {
                    **self._cognition_unavailable(),
                    "influences_behavior": False,
                    "world_model_influences_actions": False,
                }
            )
            return
        memory_state: dict[str, JSONValue] | None = None
        if cognition is not None:
            store = cognition.store
            memory_state = {
                "enabled": bool(cognition.enabled),
                "controls": cast(dict[str, JSONValue], store.controls()),
                "episode_count": len(store.episodes),
                "working_count": len(store.working),
                "prediction_count": len(store.predictions),
                "latest_prediction": (
                    None
                    if not store.read_enabled or not store.predictions
                    else cast(JSONValue, store.predictions[-1].to_dict())
                ),
                "source": "ExperienceEngine",
            }
        self._send_json(
            {
                "available": True,
                "status": (
                    "active"
                    if cognition is not None and cognition.enabled
                    else "observing"
                ),
                "memory": memory_state,
                "behavior_profile": (
                    None if profile is None else cast(JSONValue, profile.state_dict())
                ),
                "influences_behavior": profile is not None,
                "world_model_influences_actions": False,
                "scientific_status": "engineering_screen_only",
            }
        )

    def _cognition_components(self) -> tuple[Any, Any]:
        experience = self.dashboard_server.experience
        if experience is None:
            return None, None
        return getattr(experience, "memory", None), getattr(
            experience, "behavior_profile", None
        )

    def _send_cognition_status(self) -> None:
        """Serve the canonical cognition summary used by the Wesen surface."""
        cognition, profile = self._cognition_components()
        if cognition is None and profile is None:
            self._send_json(self._cognition_unavailable())
            return
        memory = None
        if cognition is not None:
            store = cognition.store
            memory = {
                "enabled": bool(cognition.enabled),
                "controls": cast(dict[str, JSONValue], store.controls()),
                "episode_count": len(store.episodes),
                "working_count": len(store.working),
                "prediction_count": len(store.predictions),
                "retention_ticks": store.retention_ticks,
                "last_write_tick": (
                    store.episodes[-1].tick if store.episodes else None
                ),
                "run_id": store.run_id,
            }
        self._send_json(
            {
                "available": True,
                "status": (
                    "active"
                    if cognition is not None and cognition.enabled
                    else "observing"
                ),
                "memory": memory,
                "behavior_profile": (
                    None if profile is None else cast(JSONValue, profile.state_dict())
                ),
                "scientific_status": "engineering_screen_only",
            }
        )

    def _send_cognition_memory(self) -> None:
        """Serve memory configuration and bounded counters only."""
        cognition, _ = self._cognition_components()
        if cognition is None:
            self._send_json(self._cognition_unavailable())
            return
        store = cognition.store
        self._send_json(
            {
                "available": True,
                "status": "active" if cognition.enabled else "disabled",
                "controls": cast(dict[str, JSONValue], store.controls()),
                "episode_count": len(store.episodes),
                "working_count": len(store.working),
                "prediction_count": len(store.predictions),
                "episode_capacity": store.episode_capacity,
                "working_capacity": store.working_capacity,
                "prediction_capacity": store.prediction_capacity,
                "retention_ticks": store.retention_ticks,
                "last_write_tick": store.episodes[-1].tick if store.episodes else None,
                "integrity_digest": store.state_dict()["integrity_digest"],
                "source": "ExperienceEngine.MemoryStore",
                "run_id": store.run_id,
            }
        )

    def _send_cognition_episodes(self, limit: int) -> None:
        """Serve recalled episodes without bypassing the read control."""
        cognition, _ = self._cognition_components()
        if cognition is None:
            self._send_json({**self._cognition_unavailable(), "episodes": []})
            return
        records = cognition.store.recall(limit=limit)
        self._send_json(
            {
                "available": True,
                "read_enabled": cognition.store.read_enabled,
                "episodes": [cast(JSONValue, record.to_dict()) for record in records],
            }
        )

    def _send_cognition_predictions(self, limit: int) -> None:
        """Serve bounded prediction records when memory read is enabled."""
        cognition, _ = self._cognition_components()
        if cognition is None:
            self._send_json({**self._cognition_unavailable(), "predictions": []})
            return
        records = (
            ()
            if not cognition.store.read_enabled
            else tuple(cognition.store.predictions[-limit:])
        )
        self._send_json(
            {
                "available": True,
                "read_enabled": cognition.store.read_enabled,
                "predictions": [
                    cast(
                        JSONValue,
                        {
                            **record.to_dict(),
                            "error_components": cognition.world_model.error_components(
                                record.predicted_state, record.actual_state
                            ),
                        },
                    )
                    for record in records
                ],
            }
        )

    def _send_cognition_world_model(self) -> None:
        """Serve the bounded observation-only model and its scientific boundary."""
        cognition, _ = self._cognition_components()
        if cognition is None:
            self._send_json(self._cognition_unavailable())
            return
        self._send_json(
            {
                "available": cognition.store.read_enabled,
                "status": "observation_only",
                "prediction_enabled": cognition.prediction_enabled,
                "learning_enabled": cognition.learning_enabled,
                "model": (
                    cast(JSONValue, cognition.world_model.state_dict())
                    if cognition.store.read_enabled
                    else None
                ),
                "condition": "PERSISTENCE_REFERENCE_OR_ADAPTIVE_TRANSITION",
                "reason": (
                    "memory_read_disabled" if not cognition.store.read_enabled else None
                ),
                "scientific_status": "experimental_bounded_predictor",
                "causal_understanding_claim": False,
            }
        )

    def _send_cognition_behavior_profile(self) -> None:
        """Serve operational disposition state without psychological claims."""
        _, profile = self._cognition_components()
        if profile is None:
            self._send_json({"available": False, "status": "unavailable"})
            return
        self._send_json(
            {
                "available": True,
                "status": "operational_experimental",
                "profile": cast(JSONValue, profile.state_dict()),
                "scientific_boundary": "operational disposition; no psychological personality claim",
            }
        )

    def _set_cognition_memory_controls(self, body: dict[str, object]) -> None:
        """Apply only explicit read/write controls; content injection is impossible."""
        cognition, _ = self._cognition_components()
        if cognition is None:
            raise InvalidRequestError("memory subsystem is unavailable")
        read_enabled = body.get("read_enabled")
        write_enabled = body.get("write_enabled")
        if not isinstance(read_enabled, bool) or not isinstance(write_enabled, bool):
            raise InvalidRequestError(
                "read_enabled and write_enabled must be boolean values"
            )
        cognition.store.set_controls(
            read_enabled=read_enabled, write_enabled=write_enabled
        )
        self._send_json(
            {
                "ok": True,
                "memory": {
                    "controls": cast(dict[str, JSONValue], cognition.store.controls()),
                    "run_id": cognition.store.run_id,
                },
            }
        )

    def _send_embodiment_metrics(self) -> None:
        """Serve only measured embodiment metrics from the latest snapshot."""
        payload = self._embodiment_payload()
        self._send_json(
            {
                "available": payload["available"],
                "tick": payload["tick"],
                "metrics": payload["metrics"],
            }
        )

    def _send_embodiment_history(self, limit: int) -> None:
        """Serve measured embodiment history without synthesizing samples."""
        history: list[JSONValue] = []
        seen: set[tuple[int, str, int, float, str]] = set()
        for snapshot in self.dashboard_server.dashboard_state.get_history(limit):
            metrics = snapshot.embodiment
            key = (
                snapshot.system.tick,
                metrics.environment_kind,
                metrics.episode,
                metrics.episode_reward,
                metrics.last_action,
            )
            if key in seen:
                continue
            seen.add(key)
            history.append(
                {
                    "tick": snapshot.system.tick,
                    "metrics": metrics.to_json(),
                }
            )
        configured = any(
            snapshot.embodiment.environment_kind != "unconfigured"
            for snapshot in self.dashboard_server.dashboard_state.get_history(limit)
        )
        self._send_json(
            {
                "available": configured and bool(history),
                "count": len(history),
                "history": history,
            }
        )

    def _apply_profile_runtime(self, result: dict[str, Any]) -> None:
        """Apply only the RuntimeController settings with an explicit boundary."""
        if result.get("mode") == "profile_with_state":
            profile_value = result.get("profile")
            profile = (
                cast(dict[str, Any], profile_value)
                if isinstance(profile_value, dict)
                else {}
            )
            binding = profile.get("snapshot_binding")
            binding_map = (
                cast(dict[str, Any], binding) if isinstance(binding, dict) else {}
            )
            if binding_map.get("kind") != "canonical_restore":
                result["runtime_applied"] = False
                result["runtime_application"] = (
                    "snapshot restore is unavailable: canonical restore artifacts are not bound"
                )
                return
            bridge = self.dashboard_server.structural_bridge
            controller = (
                getattr(bridge, "controller", None) if bridge is not None else None
            )
            if controller is None or not callable(getattr(controller, "pause", None)):
                result["runtime_applied"] = False
                result["runtime_application"] = "runtime controller unavailable"
                return
            try:
                for name in (
                    "snapshot_path",
                    "journal_path",
                    "checkpoint_path",
                    "config_path",
                    "recovered_path",
                    "structural_journal_path",
                ):
                    value = binding_map.get(name)
                    if value is None:
                        continue
                    if name == "recovered_path":
                        continue
                    path = Path(str(value))
                    digest = binding_map.get(f"{name}_digest")
                    if not path.is_file():
                        raise ValueError(f"{name} does not exist")
                    import hashlib

                    actual = hashlib.sha256(path.read_bytes()).hexdigest()
                    if not isinstance(digest, str) or actual != digest:
                        raise ValueError(f"{name} digest mismatch")
                snapshot_path = Path(str(binding_map["snapshot_path"]))
                journal_path = Path(str(binding_map["journal_path"]))
                checkpoint_path = Path(str(binding_map["checkpoint_path"]))
                config_path = Path(str(binding_map["config_path"]))
                recovered_path = Path(str(binding_map["recovered_path"]))
                structural_value = binding_map.get("structural_journal_path")
                structural_path = (
                    Path(str(structural_value))
                    if structural_value is not None
                    else None
                )
                config = json.loads(config_path.read_text(encoding="utf-8"))
                if not isinstance(config, dict):
                    raise ValueError("restore config must be a JSON object")
                from src.storage.core_restore import restore_full

                controller.pause()
                restored = restore_full(
                    snapshot_path=snapshot_path,
                    journal_path=journal_path,
                    checkpoint_path=checkpoint_path,
                    config=cast(ConfigDict, config),
                    recovered_path=recovered_path,
                    structural_journal_path=structural_path,
                    create_homeostasis_engine=(
                        binding_map.get("create_homeostasis_engine") is True
                    ),
                    create_learning_engine=(
                        binding_map.get("create_learning_engine") is True
                    ),
                )
                invalidate_observation_generation(controller)
                controller.network = restored.network
                if hasattr(controller, "homeostasis"):
                    controller.homeostasis = restored.homeostasis_engine
                if bridge is not None:
                    live_projection = getattr(bridge, "live_projection", None)
                    if live_projection is not None:
                        live_projection.network = restored.network
                result["runtime_applied"] = True
                result["runtime_application"] = (
                    "canonical snapshot restore completed and runtime network replaced"
                )
                return
            except Exception as exc:
                result["runtime_applied"] = False
                result["runtime_application"] = (
                    f"canonical snapshot restore failed closed: {type(exc).__name__}: {exc}"
                )
                return
        bridge = self.dashboard_server.structural_bridge
        controller = getattr(bridge, "controller", None) if bridge is not None else None
        if controller is None or not callable(getattr(controller, "configure", None)):
            result["runtime_applied"] = False
            result["runtime_application"] = "runtime controller unavailable"
            return
        profile_value = result.get("profile")
        profile = (
            cast(dict[str, Any], profile_value)
            if isinstance(profile_value, dict)
            else {}
        )
        runtime_value = profile.get("runtime", {})
        runtime_config = (
            cast(dict[str, Any], runtime_value)
            if isinstance(runtime_value, dict)
            else {}
        )
        options: dict[str, Any] = {
            key: runtime_config[key]
            for key in ("loop_size", "delay_ms", "target_hz")
            if key in runtime_config
        }
        controller.pause()
        controller.configure(**options)
        result["runtime_applied"] = True
        result["runtime_application"] = "RuntimeController paused and configured"

    def _send_embodiment_connections(self) -> None:
        """Serve discovered and configured body connections without activating them."""
        self._send_json(
            self.dashboard_server.connection_manager.to_json(background_refresh=True)
        )

    def _send_sensor_collection(self) -> None:
        """Serve only registered sensor descriptors and recent lifecycle audit."""
        service = self.dashboard_server.sensor_activation
        self._send_json(
            {
                "count": len(service.sensors()),
                "sensors": [item.to_json() for item in service.sensors()],
                "audit": [
                    cast(JSONValue, item.to_json()) for item in service.audit[-32:]
                ],
            }
        )

    def _send_sensor_detail(self, path: str) -> None:
        connection_id = unquote(path[len("/api/embodiment/sensors/") :])
        sensor = self.dashboard_server.sensor_activation.get(connection_id)
        if sensor is None:
            self._send_json({"error": "Sensor not found."}, HTTPStatus.NOT_FOUND)
            return
        self._send_json(
            {
                "sensor": sensor.to_json(),
                "audit": [
                    cast(JSONValue, item.to_json())
                    for item in self.dashboard_server.sensor_activation.audit
                    if item.connection_id == connection_id
                ][-32:],
            }
        )

    def _set_sensor_state(self, path: str, body: dict[str, object]) -> None:
        parts = [unquote(part) for part in path.split("/") if part]
        if len(parts) != 5 or parts[:3] != ["api", "embodiment", "sensors"]:
            self._send_api_not_found(path)
            return
        action = parts[4]
        if action not in {"enable", "disable"}:
            self._send_api_not_found(path)
            return
        tick_value = body.get("tick", 0)
        source_value = body.get("operator_source", "dashboard")
        if (
            not isinstance(tick_value, int)
            or isinstance(tick_value, bool)
            or not isinstance(source_value, str)
        ):
            raise InvalidRequestError(
                "tick must be an integer and operator_source a string"
            )
        try:
            sensor, audit = self.dashboard_server.sensor_activation.set_enabled(
                parts[3],
                action == "enable",
                tick=tick_value,
                operator_source=source_value,
            )
        except KeyError:
            self._send_json({"error": "Sensor not found."}, HTTPStatus.NOT_FOUND)
            return
        status = HTTPStatus.OK if audit.result == "accepted" else HTTPStatus.CONFLICT
        self._send_json(
            {
                "ok": audit.result == "accepted",
                "sensor": sensor.to_json(),
                "audit": cast(JSONValue, audit.to_json()),
            },
            status,
        )

    def _send_neural_symbiosis(self) -> None:
        """Serve catalog, Stage-4 areas and separately governed gateway runtime."""
        catalog = NeuralSymbiosisCatalog().to_json([])
        gateway = self.dashboard_server.gateway_runtime.status()
        specialized = specialized_area_contract()
        self._send_json(
            {
                "name": "Neural Symbiosis",
                "status": "implemented_experimental",
                "maturity_level": self._gateway_maturity(gateway),
                "catalog": catalog,
                "specialized_areas": specialized,
                "gateway": gateway,
                "productive_gateway": {
                    "available": False,
                    "reason": "experimental_validation_incomplete",
                },
                "scientific_boundary": {
                    "stage4_engineering_contract": "implemented",
                    "dynamic_100k_10m_execution_verified": False,
                    "automatic_evidence_promotion": False,
                    "productive_activation_enabled": False,
                },
            }
        )

    @staticmethod
    def _gateway_maturity(gateway: Mapping[str, JSONValue]) -> int:
        state = str(gateway.get("state", GatewayState.DISABLED.value))
        if state == GatewayState.ACTIVE_PLASTIC.value:
            return 4
        if state in {
            GatewayState.ACTIVE_FROZEN.value,
            GatewayState.ACTIVE_RANDOM.value,
            GatewayState.ACTIVE_SHUFFLE.value,
        }:
            return 3
        if state == GatewayState.EXPERIMENT_READY.value:
            return 2
        if state == GatewayState.REGISTERED.value:
            return 1
        return 0

    def _send_gateway_collection(self) -> None:
        gateway = self.dashboard_server.gateway_runtime.status()
        self._send_json({"gateways": [gateway], "count": 1})

    def _send_gateway_detail(self, path: str) -> None:
        gateway_id = unquote(path[len("/api/embodiment/gateways/") :])
        gateway = self.dashboard_server.gateway_runtime.status()
        if gateway_id != gateway.get("gateway_id"):
            self._send_json({"error": "Gateway not found."}, HTTPStatus.NOT_FOUND)
            return
        self._send_json(gateway)

    def _send_gateway_experiments(self) -> None:
        gateway = self.dashboard_server.gateway_runtime.status()
        experiment_id = gateway.get("experiment_id")
        experiments: list[JSONValue] = []
        if experiment_id:
            experiments.append(
                {
                    "experiment_id": experiment_id,
                    "condition": gateway.get("condition"),
                    "state": gateway.get("state"),
                    "preregistration_required": True,
                    "evidentiary": False,
                }
            )
        self._send_json({"experiments": experiments, "count": len(experiments)})

    def _write_gateway_report(
        self, experiment_id: str, body: Mapping[str, object]
    ) -> dict[str, JSONValue]:
        """Persist a bounded gateway report without promoting it to evidence."""
        source = self._require_research_source()
        if (
            not experiment_id
            or Path(experiment_id).name != experiment_id
            or "/" in experiment_id
            or "\\" in experiment_id
            or experiment_id in {".", ".."}
        ):
            raise InvalidRequestError("invalid gateway experiment id")

        gateway = self.dashboard_server.gateway_runtime.status()
        if gateway.get("experiment_id") != experiment_id:
            raise InvalidRequestError(
                "gateway report requires the currently activated experiment"
            )
        preregistration_value = body.get("preregistration")
        preregistration: JSONValue = (
            cast(JSONValue, dict(cast(Mapping[str, object], preregistration_value)))
            if isinstance(preregistration_value, Mapping)
            else None
        )
        generated_at = (
            datetime.datetime.now(datetime.UTC).replace(microsecond=0).isoformat()
        )
        experiment_dir = source.root() / "experiments" / experiment_id
        report_dir = experiment_dir / "reports"
        data_dir = experiment_dir / "DATA"
        report_dir.mkdir(parents=True, exist_ok=True)
        data_dir.mkdir(parents=True, exist_ok=True)

        report_payload: dict[str, JSONValue] = {
            "report_type": "gateway_experiment",
            "experiment_id": experiment_id,
            "generated_at": generated_at,
            "gateway": cast(JSONValue, gateway),
            "preregistration": preregistration,
            "scientific_evidence": False,
            "human_review_required": True,
            "scientific_boundary": {
                "experiment_only": True,
                "canonical_core_mutation": False,
                "gateway_activity_is_not_learning_evidence": True,
                "ai_interpretation_is_non_evidentiary": True,
            },
        }
        json_path = report_dir / "GATEWAY-REPORT.json"
        markdown_path = report_dir / "GATEWAY-REPORT.md"
        state_path = data_dir / "gateway_state.json"
        json_path.write_text(
            json.dumps(report_payload, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        state_path.write_text(
            json.dumps(gateway, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        topology = gateway.get("topology")
        metrics = gateway.get("metrics")
        markdown = "\n".join(
            [
                f"# {experiment_id}: Gateway-Experimentbericht",
                "",
                "Dieser Bericht dokumentiert die technische Gateway-Aktivierung. Er ist ein DATA-/Interpretationsartefakt und kein Nachweis, dass der kanonische SNN-Core gelernt hat.",
                "",
                "## Status",
                "",
                f"- Erzeugt: `{generated_at}`",
                f"- Zustand: `{gateway.get('state', 'unknown')}`",
                f"- Bedingung: `{gateway.get('condition', 'unknown')}`",
                f"- Seed: `{gateway.get('seed', 'unknown')}`",
                f"- Gateway: `{gateway.get('gateway_id', 'unknown')}`",
                "- Produktives Gateway: `GESPERRT`",
                "- Wissenschaftliche Evidenz: `NEIN`",
                "",
                "## Technische Beobachtung",
                "",
                f"- Topologie: `{json.dumps(topology, sort_keys=True)}`",
                f"- Metriken: `{json.dumps(metrics, sort_keys=True)}`",
                "- Der kanonische 5D-SNN-Core wurde durch diesen Gateway-Pfad nicht mutiert.",
                "",
                "## Governance",
                "",
                "- Plastic benoetigt eine registrierte, eingefrorene Preregistration, Human Review und mindestens drei unabhaengige Seeds.",
                "- Eine Preregistration bindet Versuchsfrage, Hypothese, Bedingungen, Seeds, Stopregel, Outcomes und KI-Grenzen vor dem Lauf.",
                "- Dieser Bericht ersetzt keine wissenschaftliche Auswertung und keine Human Review.",
                "",
            ]
        )
        markdown_path.write_text(markdown, encoding="utf-8")

        manifest_path = experiment_dir / "manifest.json"
        if not manifest_path.is_file():
            manifest = {
                "record_kind": "gateway_experiment",
                "experiment_id": experiment_id,
                "created_at": generated_at,
                "experiment_status": "gateway_activated",
                "research_run_mode": "gateway_runtime",
                "simulation": {
                    "protocol": "gateway_runtime_v1",
                    "condition": gateway.get("condition"),
                    "seed": gateway.get("seed"),
                },
                "results": {"run_count": 0},
                "artifacts": {
                    "report": "reports/GATEWAY-REPORT.md",
                    "report_json": "reports/GATEWAY-REPORT.json",
                    "data_index": "DATA/gateway_state.json",
                },
                "scientific_evidence": False,
                "human_review_required": True,
            }
            manifest_path.write_text(
                json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )

        root = source.root()
        return {
            "ok": True,
            "report": str(markdown_path.relative_to(root)).replace("\\", "/"),
            "report_json": str(json_path.relative_to(root)).replace("\\", "/"),
            "data": str(state_path.relative_to(root)).replace("\\", "/"),
            "scientific_evidence": False,
            "human_review_required": True,
        }

    def _gateway_action(self, path: str, body: dict[str, object]) -> None:
        """Dispatch only experiment-scoped gateway lifecycle actions."""
        parts = [unquote(part) for part in path.split("/") if part]
        if (
            len(parts) != 5
            or parts[:2] != ["api", "experiments"]
            or parts[3] != "gateway"
        ):
            self._send_api_not_found(path)
            return
        experiment_id = parts[2]
        action = parts[4]
        if action == "report":
            self._send_json(
                self._write_gateway_report(experiment_id, body), HTTPStatus.CREATED
            )
            return
        runtime = self.dashboard_server.gateway_runtime
        if action == "activate":
            condition_value = body.get("condition", GatewayCondition.FROZEN.value)
            seed_value = body.get("seed", 42)
            if (
                not isinstance(condition_value, str)
                or not isinstance(seed_value, int)
                or isinstance(seed_value, bool)
            ):
                raise InvalidRequestError(
                    "gateway condition and integer seed are required"
                )
            preregistration_value = body.get("preregistration")
            preregistration = (
                cast(Mapping[str, Any], preregistration_value)
                if isinstance(preregistration_value, Mapping)
                else None
            )
            if condition_value == GatewayCondition.PLASTIC.value:
                protocol_id = (
                    preregistration.get("protocol_id")
                    if preregistration is not None
                    else None
                )
                if not isinstance(protocol_id, str) or not protocol_id.strip():
                    raise InvalidRequestError(
                        "Plastic gateway activation requires a preregistration with "
                        "a registered protocol_id"
                    )
                protocol = protocol_by_id(
                    self._require_research_source().root(), protocol_id
                )
                if protocol is None:
                    raise InvalidRequestError(
                        f"Gateway Plastic protocol '{protocol_id}' is not registered"
                    )
                if (
                    protocol.get("execution_kind") != "functional_experiment"
                    or protocol.get("direct_test_of_hypothesis") is not True
                ):
                    raise InvalidRequestError(
                        "Gateway Plastic boundary_audit protocols cannot authorize execution"
                    )
                raise InvalidRequestError(
                    "Registered multi-seed Gateway Plastic execution is unavailable; "
                    "single-seed activation remains disabled"
                )
            runtime.activate(
                condition_value,
                experiment_id=experiment_id,
                seed=seed_value,
                preregistration=preregistration,
                experiment_mode=body.get("experiment_mode") is True,
            )
        elif action == "pause":
            runtime.pause(str(body.get("reason") or "operator_pause"))
        elif action == "resume":
            runtime.resume()
        elif action == "stop":
            runtime.stop()
        else:
            self._send_api_not_found(path)
            return
        if self.dashboard_server.gateway_state_path is not None:
            runtime.persist(self.dashboard_server.gateway_state_path)
        self._send_json({"ok": True, "gateway": runtime.status()})

    def _send_embodiment_pipeline(self) -> None:
        """Serve pipeline switches separately from hardware availability."""
        metrics = self.dashboard_server.dashboard_state.snapshot().embodiment
        with self.dashboard_server.embodiment_pipeline_lock:
            enabled = dict(self.dashboard_server.embodiment_pipeline_config)
        experience = self.dashboard_server.experience
        last_step = getattr(experience, "last_step", None)
        attached = experience is not None
        implemented = {
            "sensor": metrics.active_sensors > 0,
            "encoder": attached and callable(getattr(experience, "encoder", None)),
            "snn": True,
            "decoder": attached and callable(getattr(experience, "decoder", None)),
            "actuator": metrics.active_actuators > 0,
            "feedback": attached
            and getattr(experience, "embodiment", None) is not None,
        }
        observed = {
            "sensor": last_step is not None and metrics.active_sensors > 0,
            "encoder": last_step is not None and implemented["encoder"],
            "snn": last_step is not None,
            "decoder": last_step is not None and implemented["decoder"],
            "actuator": getattr(last_step, "action", None) is not None,
            "feedback": getattr(last_step, "observation", None) is not None,
        }
        self._send_json(
            {
                "stages": {
                    stage: {
                        "enabled": enabled[stage],
                        "implemented": implemented[stage],
                        "cycle_observed": observed[stage],
                        "observation_tick": (
                            getattr(last_step, "tick", None)
                            if observed[stage]
                            else None
                        ),
                    }
                    for stage in enabled
                },
                "message": "Enabled is operator intent only; cycle_observed describes the attached runtime. Switches do not activate or stop adapters.",
            }
        )

    def _set_embodiment_pipeline(self, body: dict[str, object]) -> None:
        """Set one pipeline switch without activating an adapter or device."""
        stage = body.get("stage")
        enabled = body.get("enabled")
        valid_stages = {"sensor", "encoder", "snn", "decoder", "actuator", "feedback"}
        if not isinstance(stage, str) or stage not in valid_stages:
            self._send_json(
                {"error": "Unknown embodiment pipeline stage."}, HTTPStatus.BAD_REQUEST
            )
            return
        if not isinstance(enabled, bool):
            self._send_json(
                {"error": "Pipeline enabled must be boolean."}, HTTPStatus.BAD_REQUEST
            )
            return
        with self.dashboard_server.embodiment_pipeline_lock:
            self.dashboard_server.embodiment_pipeline_config[stage] = enabled
        self._send_json({"ok": True, "stage": stage, "enabled": enabled})

    def _serve_network_get(
        self,
        path: str,
        query: dict[str, list[str]],
    ) -> None:
        bridge = self._require_bridge()
        network = getattr(bridge.controller, "network", None)
        if network is None:
            self._send_json(
                {"error": "Live network is not available through the controller."},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        inspector = NetworkInspector(network)

        if path == "/api/network/summary":
            self._send_json(inspector.summary().to_json())
            return

        if path == "/api/network/neurons":
            limit = self._query_int(query, "limit", default=500, maximum=5000)
            offset = self._query_offset(query, "offset", default=0, maximum=10_000_000)
            active_only = query.get("active_only", ["false"])[0].lower() == "true"
            self._send_json(
                inspector.neurons(
                    limit=limit, offset=offset, active_only=active_only
                ).to_json()
            )
            return

        if path == "/api/network/synapses":
            limit = self._query_int(query, "limit", default=500, maximum=5000)
            offset = self._query_offset(query, "offset", default=0, maximum=10_000_000)
            source_id = self._optional_query_int(query, "source")
            target_id = self._optional_query_int(query, "target")
            min_weight = self._optional_query_float(query, "min_weight")
            self._send_json(
                inspector.synapses(
                    limit=limit,
                    offset=offset,
                    source_id=source_id,
                    target_id=target_id,
                    min_weight=min_weight,
                ).to_json()
            )
            return

        if path == "/api/network/projection":
            limit = self._query_int(query, "limit", default=2000, maximum=2000)
            mode = query.get("mode", ["activity"])[0]
            self._send_json(inspector.projection(limit=limit, mode=mode).to_json())
            return

        self._send_api_not_found(path)

    # ========================================================================
    # Network Settings (central config)
    # ========================================================================

    def _serve_network_settings(self) -> None:
        from .network_settings import (
            ALLOW_PUBLIC_DEPLOYMENT,
            DASHBOARD_HOST,
            DASHBOARD_PORT,
            HF_SPACE_HOST,
            HF_SPACE_PORT,
            PUBLIC_DEPLOYMENT_NOTE,
        )

        self._send_json(
            {
                "dashboard_host": DASHBOARD_HOST,
                "dashboard_port": DASHBOARD_PORT,
                "local_url": f"http://127.0.0.1:{DASHBOARD_PORT}",
                "hf_space_host": HF_SPACE_HOST,
                "hf_space_port": HF_SPACE_PORT,
                "allow_public_deployment": ALLOW_PUBLIC_DEPLOYMENT,
                "public_deployment_note": PUBLIC_DEPLOYMENT_NOTE,
                "source": "src/dashboard/network_settings.py",
            }
        )

    # ========================================================================
    # Integration Status (real backend data, Phase 14)
    # ========================================================================

    def _serve_integration_status(self) -> None:
        server = self.dashboard_server
        bridge = server.structural_bridge
        builder = IntegrationStatusBuilder(
            server.dashboard_state.snapshot(),
            bridge=bridge,
            heatmap_source=server.heatmap_source,
            research_source=server.research_source,
            repo_root=Path(__file__).resolve().parents[2],
        )
        self._send_json(builder.build())

    def _serve_gate_status(self) -> None:
        """Serve the dynamic Alpha.5 release-gate status.

        This endpoint returns the evidence-based gate status (Gate A, B, C)
        plus the live runtime profile. The browser must NEVER infer
        scientific completion from this data — the gate truth is built here.
        """
        server = self.dashboard_server
        bridge = server.structural_bridge
        # The bridge may carry a config_dict attribute (set by main.py);
        # if absent, the builder uses an empty dict (all subsystems unknown).
        config_dict: dict[str, object] = cast(
            "dict[str, object]", getattr(bridge, "config_dict", None) or {}
        )
        builder = GateStatusBuilder(
            bridge=bridge,
            research_source=server.research_source,
            repo_root=Path(__file__).resolve().parents[2],
            config_dict=config_dict,
        )
        self._send_json(builder.build())

    def _serve_releases(self) -> None:
        """Serve the immutable release history plus the current development node.

        Historical releases are read from ``releases/*.json`` and are never
        re-evaluated against the current source tree. The current node is read
        from ``releases/current.json``.
        """
        repo_root = Path(__file__).resolve().parents[2]
        releases_dir = repo_root / "releases"
        records: list[dict[str, object]] = []
        current: dict[str, object] | None = None

        if releases_dir.is_dir():
            for path in sorted(releases_dir.glob("*.json")):
                if path.name == "current.json":
                    continue
                try:
                    data = json.loads(path.read_text(encoding="utf-8"))
                    records.append(cast("dict[str, object]", data))
                except Exception:
                    pass

        # Preserve older tagged versions even when they predate the JSON
        # release registry. Tag metadata is descriptive only; gate truth
        # remains available only for immutable JSON release records.
        known_versions = {str(record.get("version")) for record in records}
        try:
            tags = subprocess.run(
                [
                    "git",
                    "for-each-ref",
                    "refs/tags",
                    "--format=%(refname:short)|%(objectname:short)|%(creatordate:short)",
                ],
                cwd=repo_root,
                capture_output=True,
                text=True,
                check=False,
            )
        except OSError:
            tags = None
        if tags is not None:
            for line in tags.stdout.splitlines():
                tag, commit, date = (line.split("|", 2) + ["", "", ""])[:3]
                version = tag.removeprefix("brain5d-core-").removeprefix("v")
                if version in known_versions or not version.startswith("0."):
                    continue
                records.append(
                    {
                        "schema_version": 1,
                        "version": version,
                        "pep440": version,
                        "status": "released",
                        "title": "Historical tagged release",
                        "tag": tag,
                        "commit": commit,
                        "date": date,
                        "gate": "unknown",
                        "historical_tag_only": True,
                    }
                )
                known_versions.add(version)

        current_path = releases_dir / "current.json"
        if current_path.exists():
            try:
                current = cast(
                    "dict[str, object]",
                    json.loads(current_path.read_text(encoding="utf-8")),
                )
            except Exception:
                current = None

        if current is not None:
            current = self._project_release_tasks(current)
        self._send_json(
            {
                "releases": cast(list[JSONValue], records),
                "current": cast(JSONValue, current),
                "source": "releases/",
            }
        )

    def _project_release_tasks(self, record: dict[str, object]) -> dict[str, object]:
        source = self.dashboard_server.research_source
        return project_current_release(
            record,
            source.root() if source is not None and source.is_available() else None,
        )

    def _serve_release_current(self) -> None:
        """Serve the current development release record only."""
        repo_root = Path(__file__).resolve().parents[2]
        current_path = repo_root / "releases" / "current.json"
        if not current_path.exists():
            self._send_json(
                {
                    "version": "unknown",
                    "status": "unknown",
                    "source": "releases/current.json",
                    "error": "releases/current.json not found",
                }
            )
            return
        try:
            data = json.loads(current_path.read_text(encoding="utf-8"))
            self._send_json(
                cast(
                    "dict[str, JSONValue]",
                    self._project_release_tasks(cast(dict[str, object], data)),
                )
            )
        except Exception as exc:
            self._send_json(
                {
                    "version": "unknown",
                    "status": "unknown",
                    "source": "releases/current.json",
                    "error": str(exc),
                }
            )

    def _serve_public_research_networks(self) -> None:
        """Read a fixed public registry, projecting only descriptive fields.

        No credentials, account state checks, external calls or path parameters.
        Missing packaged metadata is explicitly unavailable rather than guessed.
        """
        registry_path = (
            Path(__file__).resolve().parents[2] / "research-network-registry.json"
        )
        try:
            if registry_path.stat().st_size > 256_000:
                raise ValueError("Registry exceeds public metadata limit")
            raw: object = json.loads(registry_path.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                raise ValueError("Invalid registry")
            registry = cast(dict[str, Any], raw)

            def project(value: object, fields: tuple[str, ...]) -> dict[str, JSONValue]:
                if not isinstance(value, dict):
                    raise ValueError("Invalid registry entry")
                entry = cast(dict[str, object], value)
                result: dict[str, JSONValue] = {}
                for field in fields:
                    item = entry.get(field)
                    if isinstance(item, (str, bool, int)) or item is None:
                        result[field] = item
                return result

            networks = registry.get("networks")
            citations = registry.get("citable_objects")
            if not isinstance(networks, list) or not isinstance(citations, list):
                raise ValueError("Invalid registry collections")
            payload: dict[str, JSONValue] = {
                "source": "research-network-registry.json",
                "read_only": True,
                "registry": project(
                    registry,
                    (
                        "schema_version",
                        "updated",
                        "canonical_repository",
                        "epistemic_boundary",
                    ),
                ),
                "networks": [
                    project(
                        item,
                        (
                            "name",
                            "role",
                            "status",
                            "url",
                            "note",
                            "access_note",
                            "runtime_status",
                            "last_sync_source",
                            "last_sync_workflow",
                            "signed_head",
                            "release",
                            "record_url",
                            "doi",
                            "concept_doi",
                            "archive_status",
                            "connection_authorized_on",
                        ),
                    )
                    for item in cast(list[object], networks)
                ],
                "citable_objects": [
                    project(
                        item,
                        (
                            "id",
                            "kind",
                            "title",
                            "version",
                            "canonical_url",
                            "doi",
                            "status",
                            "zenodo_route",
                            "source_commit",
                        ),
                    )
                    for item in cast(list[object], citations)
                ],
                "author": project(registry.get("author"), ("name", "orcid")),
                "author_routes": project(
                    registry.get("author_routes"),
                    ("github", "osf", "huggingface", "neurostars"),
                ),
                "project_routes": project(registry.get("project_routes"), ("website",)),
            }
            self._send_json(payload)
        except (OSError, ValueError):
            self._send_json(
                {
                    "source": "research-network-registry.json",
                    "error": "Public registry unavailable",
                },
                HTTPStatus.SERVICE_UNAVAILABLE,
            )

    def _serve_publication_imprint(self) -> None:
        """Serve public project/imprint metadata without exposing private profile data."""
        repo_root = Path(__file__).resolve().parents[2]
        imprint_path = repo_root / "public_imprint.json"
        identity_path = repo_root / "project_identity.json"

        try:
            imprint_object: object = json.loads(
                imprint_path.read_text(encoding="utf-8")
            )
            if not isinstance(imprint_object, dict):
                raise ValueError("public_imprint.json must contain a JSON object.")
            imprint = cast(dict[str, Any], imprint_object)

            identity_object: object = json.loads(
                identity_path.read_text(encoding="utf-8")
            )
            if not isinstance(identity_object, dict):
                raise ValueError("project_identity.json must contain a JSON object.")
            identity = cast(dict[str, Any], identity_object)
            authorship_object = identity.get("authorship")
            if not isinstance(authorship_object, dict):
                raise ValueError("Canonical authorship metadata must be an object.")
            authorship = cast(dict[str, Any], authorship_object)
            author_object = authorship.get("primary_author")
            if not isinstance(author_object, dict):
                raise ValueError("Canonical primary_author metadata must be an object.")
            author = cast(dict[str, Any], author_object)

            provider = imprint.get("provider", {})
            if not isinstance(provider, dict):
                raise ValueError("Imprint provider metadata must be an object.")
            provider_data = cast(dict[str, Any], provider)

            canonical_name = author.get("display_name")
            if canonical_name and provider_data.get("name") != canonical_name:
                raise ValueError(
                    "Imprint provider does not match canonical authorship."
                )

            required_missing: list[str] = []
            if not provider_data.get("postal_address"):
                required_missing.append("postal_address")
            if not provider_data.get("email"):
                required_missing.append("email")

            payload = dict(imprint)
            payload["missing_required_fields"] = required_missing
            payload["public_internet_ready"] = (
                bool(imprint.get("public_internet_ready")) and not required_missing
            )
            payload["source"] = "public_imprint.json"
            payload["read_only"] = True
            self._send_json(cast(dict[str, JSONValue], payload))
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            self._send_json(
                {"error": str(exc), "source": "public_imprint.json"},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )

    def _serve_current_publication(self, requested_language: str = "en") -> None:
        """Serve the current publication in the requested versioned language when available."""
        import hashlib

        repo_root = Path(__file__).resolve().parents[2]
        research_root = repo_root / "research"
        pub_root = research_root / "publications"
        catalog_path = pub_root / "catalog.json"

        try:
            catalog_object: object = json.loads(
                catalog_path.read_text(encoding="utf-8")
            )
            if not isinstance(catalog_object, dict):
                raise ValueError("Publication catalog must be a JSON object.")
            catalog = cast(dict[str, object], catalog_object)

            publications_object = catalog.get("publications")
            if not isinstance(publications_object, list):
                raise ValueError("Publication catalog has no publications list.")
            publications = cast(list[object], publications_object)

            current_id_object = catalog.get("current_publication_id")
            current_id = current_id_object if isinstance(current_id_object, str) else ""
            if not current_id:
                fallback_id = catalog.get("current_publication")
                current_id = fallback_id if isinstance(fallback_id, str) else ""

            current_item: dict[str, object] | None = None
            for item_raw in publications:
                if not isinstance(item_raw, dict):
                    continue
                item = cast(dict[str, object], item_raw)
                if current_id and item.get("id") == current_id:
                    current_item = item
                    break
                if current_item is None and item.get("current") is True:
                    current_item = item

            if current_item is None:
                raise ValueError("No current publication is declared in catalog.json.")

            entrypoint_rel = current_item.get("entrypoint")
            if not isinstance(entrypoint_rel, str) or not entrypoint_rel.startswith(
                "publications/"
            ):
                raise ValueError("Current publication entrypoint is invalid.")

            entrypoint_path = (research_root / entrypoint_rel).resolve()
            if not entrypoint_path.is_relative_to(pub_root.resolve()):
                raise ValueError(
                    "Current publication entrypoint escapes publications/."
                )
            if not entrypoint_path.is_file():
                raise FileNotFoundError(
                    f"Current publication entrypoint not found: {entrypoint_rel}"
                )

            source_entrypoint_path = entrypoint_path
            requested_language = (
                "de" if str(requested_language).lower().startswith("de") else "en"
            )
            english_translation_rel_raw = current_item.get("english_translation")
            english_translation_rel = (
                english_translation_rel_raw
                if isinstance(english_translation_rel_raw, str)
                and english_translation_rel_raw
                else None
            )
            english_translation_path = (
                (research_root / english_translation_rel).resolve()
                if english_translation_rel
                else None
            )
            english_translation_available = bool(
                english_translation_path is not None
                and english_translation_path.is_relative_to(pub_root.resolve())
                and english_translation_path.is_file()
            )
            if requested_language == "en" and english_translation_available:
                entrypoint_path = cast(Path, english_translation_path)

            snapshot_rel_raw = current_item.get("snapshot")
            snapshot_rel = (
                snapshot_rel_raw
                if isinstance(snapshot_rel_raw, str) and snapshot_rel_raw
                else str(Path(entrypoint_rel).parent).replace("\\", "/")
            )
            snapshot_path = (research_root / snapshot_rel).resolve()
            if (
                not snapshot_path.is_relative_to(pub_root.resolve())
                or not snapshot_path.is_dir()
            ):
                raise ValueError("Current publication snapshot is invalid.")

            content = entrypoint_path.read_text(encoding="utf-8")
            digest = hashlib.sha256(content.encode("utf-8")).hexdigest()

            def markdown_title(path: Path, fallback: str) -> str:
                try:
                    for line in path.read_text(encoding="utf-8").splitlines():
                        if line.startswith("# "):
                            return line[2:].strip() or fallback
                except (OSError, UnicodeDecodeError):
                    pass
                return fallback

            def relative_research_path(path: Path) -> str:
                return str(path.relative_to(research_root)).replace("\\", "/")

            def document_descriptor(
                path: Path,
                *,
                label: str | None = None,
                role: str,
            ) -> dict[str, JSONValue]:
                relative = relative_research_path(path)
                suffix = path.suffix.lower()
                readable = suffix in {".md", ".markdown", ".txt"}
                return {
                    "label": label or markdown_title(path, path.name),
                    "role": role,
                    "source": "research",
                    "path": relative,
                    "kind": "reader" if readable else "file",
                    "format": suffix.lstrip(".") or "file",
                }

            documents: list[dict[str, JSONValue]] = []
            seen_paths: set[str] = set()

            def add_document(
                path: Path,
                *,
                label: str | None = None,
                role: str,
            ) -> dict[str, JSONValue] | None:
                if not path.is_file():
                    return None
                descriptor = document_descriptor(path, label=label, role=role)
                relative = cast(str, descriptor["path"])
                if relative in seen_paths:
                    return descriptor
                seen_paths.add(relative)
                documents.append(descriptor)
                return descriptor

            entrypoint_doc = add_document(
                entrypoint_path,
                label=markdown_title(entrypoint_path, "Gesamtmanuskript"),
                role="entrypoint",
            )

            readme_path = snapshot_path / "README.md"
            overview_doc = add_document(
                readme_path,
                label="Kapitel, Register und Publikationsübersicht",
                role="overview",
            )

            chapters: list[dict[str, JSONValue]] = []
            parts_root = snapshot_path / "parts"
            if parts_root.is_dir():
                for part_path in sorted(parts_root.glob("*.md")):
                    descriptor = add_document(part_path, role="chapter")
                    if descriptor is not None:
                        chapters.append(descriptor)

            preferred_attachments = (
                "CONTENT_INTEGRATION.md",
                "RESEARCH_REGISTER.md",
                "SOURCE_INDEX.md",
                "PRIOR_WORK_MAP.md",
                "LEGACY_V17.md",
                "REFERENCES.md",
                "EXTENDING.md",
                "CITATION.md",
                "manifest.json",
                "references.bib",
                "edition.json",
            )
            attachments: list[dict[str, JSONValue]] = []
            for name in preferred_attachments:
                descriptor = add_document(snapshot_path / name, role="attachment")
                if descriptor is not None:
                    attachments.append(descriptor)

            for folder_name in ("registers", "sources"):
                folder = snapshot_path / folder_name
                if not folder.is_dir():
                    continue
                for path in sorted(item for item in folder.iterdir() if item.is_file()):
                    descriptor = add_document(path, role="attachment")
                    if descriptor is not None:
                        attachments.append(descriptor)

            papers: list[dict[str, JSONValue]] = []
            paper_records_object = catalog.get("papers")
            if isinstance(paper_records_object, list):
                paper_records = cast(list[object], paper_records_object)
                for paper_raw in paper_records:
                    if not isinstance(paper_raw, dict):
                        continue
                    paper = cast(dict[str, object], paper_raw)
                    paper_entry_object = paper.get("entrypoint")
                    if not isinstance(
                        paper_entry_object, str
                    ) or not paper_entry_object.startswith("publications/"):
                        continue
                    paper_path = (research_root / paper_entry_object).resolve()
                    if (
                        not paper_path.is_relative_to(pub_root.resolve())
                        or not paper_path.is_file()
                    ):
                        continue
                    short_title = paper.get("short_title")
                    title = paper.get("title")
                    label = (
                        short_title
                        if isinstance(short_title, str)
                        else title if isinstance(title, str) else paper_path.stem
                    )
                    descriptor = add_document(
                        paper_path,
                        label=label,
                        role="paper",
                    )
                    if descriptor is not None:
                        descriptor["paper_id"] = cast(JSONValue, paper.get("id"))
                        descriptor["status"] = cast(JSONValue, paper.get("status"))
                        descriptor["paper_type"] = cast(JSONValue, paper.get("type"))
                        papers.append(descriptor)

            history: list[dict[str, JSONValue]] = []
            current_pointer = add_document(
                pub_root / "CURRENT.md",
                label="Aktuelle Arbeitsfassung",
                role="history",
            )
            if current_pointer is not None:
                history.append(current_pointer)

            frozen_pointer_raw = current_item.get("frozen_baseline_pointer")
            if isinstance(frozen_pointer_raw, str) and frozen_pointer_raw:
                frozen_pointer = add_document(
                    research_root / frozen_pointer_raw,
                    label="Frozen empirical baseline",
                    role="history",
                )
                if frozen_pointer is not None:
                    history.append(frozen_pointer)

            predecessor_id = current_item.get("predecessor")
            if isinstance(predecessor_id, str) and predecessor_id:
                for item_raw in publications:
                    if not isinstance(item_raw, dict):
                        continue
                    predecessor_item = cast(dict[str, object], item_raw)
                    if predecessor_item.get("id") != predecessor_id:
                        continue
                    predecessor_entry = predecessor_item.get("entrypoint")
                    if isinstance(predecessor_entry, str):
                        predecessor_version = predecessor_item.get("version")
                        predecessor_label = (
                            predecessor_version
                            if isinstance(predecessor_version, str)
                            else predecessor_id
                        )
                        predecessor = add_document(
                            research_root / predecessor_entry,
                            label=f"Vorgänger {predecessor_label}",
                            role="history",
                        )
                        if predecessor is not None:
                            history.append(predecessor)
                    break

            exports: list[JSONValue] = []
            for path in sorted(snapshot_path.rglob("*")):
                if not path.is_file() or path.suffix.lower() not in {".pdf", ".docx"}:
                    continue
                exports.append(
                    {
                        "format": path.suffix.lower().lstrip("."),
                        "path": relative_research_path(path),
                        "size_bytes": path.stat().st_size,
                    }
                )

            forschungsbericht: dict[str, JSONValue] | None = None
            for fb_name in ("FORSCHUNGSBERICHT.md", "Forschungsbericht.md"):
                fb_path = snapshot_path / fb_name
                if not fb_path.exists():
                    continue
                fb_content = fb_path.read_text(encoding="utf-8")
                forschungsbericht = {
                    "path": relative_research_path(fb_path),
                    "sha256": hashlib.sha256(fb_content.encode("utf-8")).hexdigest(),
                }
                break

            def optional_string(value: object) -> str | None:
                return value if isinstance(value, str) else None

            publication_id = optional_string(current_item.get("id"))
            publication_title = (
                optional_string(current_item.get("title"))
                or "Recursive Epistemics / Rekursive Epistemik"
            )
            publication_author = optional_string(current_item.get("author"))
            publication_date = optional_string(current_item.get("date"))
            publication_version = optional_string(current_item.get("version"))
            publication_status = optional_string(current_item.get("edition_status"))
            publication_authority = optional_string(current_item.get("authority"))
            publication_subtitle = optional_string(current_item.get("subtitle"))
            content_language = (
                optional_string(current_item.get("content_language")) or "de"
            )

            self._send_json(
                {
                    "publication": snapshot_path.name,
                    "publication_id": publication_id,
                    "title": publication_title,
                    "subtitle": publication_subtitle,
                    "document_title": markdown_title(
                        entrypoint_path, "Gesamtmanuskript"
                    ),
                    "document_title_en": publication_title,
                    "document_title_de": (
                        publication_subtitle
                        or markdown_title(entrypoint_path, "Gesamtmanuskript")
                    ),
                    "content_language": (
                        "en"
                        if requested_language == "en" and english_translation_available
                        else content_language
                    ),
                    "requested_language": requested_language,
                    "served_language": (
                        "en"
                        if requested_language == "en" and english_translation_available
                        else content_language
                    ),
                    "translation_fallback": bool(
                        requested_language == "en" and not english_translation_available
                    ),
                    "source_entrypoint_path": relative_research_path(
                        source_entrypoint_path
                    ),
                    "ui_default_language": "en",
                    "language_variants": {
                        "de": {
                            "available": True,
                            "source_language": True,
                            "path": relative_research_path(source_entrypoint_path),
                        },
                        "en": {
                            "available": english_translation_available,
                            "source_language": False,
                            "path": (
                                english_translation_rel
                                if english_translation_available
                                else None
                            ),
                            "review_status": (
                                "pending_human_language_review"
                                if english_translation_available
                                else "translation_required"
                            ),
                        },
                    },
                    "author": publication_author,
                    "date": publication_date,
                    "edition": publication_version,
                    "edition_status": publication_status,
                    "authority": publication_authority,
                    "entrypoint_path": relative_research_path(entrypoint_path),
                    "readme_path": (
                        relative_research_path(readme_path)
                        if readme_path.is_file()
                        else relative_research_path(entrypoint_path)
                    ),
                    "sha256": digest,
                    "content": content,
                    "entrypoint": cast(JSONValue, entrypoint_doc),
                    "overview": cast(JSONValue, overview_doc),
                    "chapters": cast(JSONValue, chapters),
                    "attachments": cast(JSONValue, attachments),
                    "papers": cast(JSONValue, papers),
                    "history": cast(JSONValue, history),
                    "documents": cast(JSONValue, documents),
                    "forschungsbericht": forschungsbericht,
                    "exports": exports,
                }
            )
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            self._send_json(
                {"error": str(exc)},
                HTTPStatus.INTERNAL_SERVER_ERROR,
            )

    def _serve_release_timeline(self) -> None:
        """Serve the merged release timeline from the canonical Markdown docs."""
        repo_root = Path(__file__).resolve().parents[2]
        self._send_json(
            cast(dict[str, JSONValue], dict(build_release_timeline(repo_root)))
        )

    def _serve_development_timeline(self) -> None:
        """Serve repository-derived engineering and research maturity."""
        server = self.dashboard_server
        repo_root = Path(__file__).resolve().parents[2]
        runtime: dict[str, object] | None = None
        bridge = server.structural_bridge
        if bridge is not None:
            try:
                metrics = bridge.get_system_metrics()
                runtime = {
                    "neurons": metrics.neurons,
                    "synapses": metrics.synapses,
                }
            except (AttributeError, RuntimeError, TypeError, ValueError):
                runtime = None
        gate_builder = GateStatusBuilder(
            bridge=bridge,
            research_source=server.research_source,
            repo_root=repo_root,
            config_dict=cast(
                "dict[str, object]",
                getattr(bridge, "config_dict", None) or {},
            ),
        )
        gate_status = gate_builder.build()
        payload = build_development_timeline(
            repo_root,
            runtime=runtime,
            gate_status=cast("dict[str, object]", gate_status),
        )
        self._send_json(cast(dict[str, JSONValue], dict(payload)))

    # ========================================================================
    # Structural / runtime POST dispatch
    # ========================================================================

    def _runtime_io_neuron_state(
        self, network: Any, neuron_id: int
    ) -> dict[str, JSONValue]:
        neuron = network.get_neuron(neuron_id)
        if neuron is None:
            raise InvalidRequestError(f"Unknown neuron_id: {neuron_id}")
        coordinates = unpack_coords(int(neuron_id))
        return {
            "neuron_id": int(neuron_id),
            "coordinates": [int(value) for value in coordinates],
            "v": float(getattr(neuron, "v", 0.0)),
            "u": float(getattr(neuron, "u", 0.0)),
            "energy": float(getattr(neuron, "energy", 0.0)),
            "spike_counter": int(getattr(neuron, "spike_counter", 0)),
            "last_spike_tick": int(getattr(neuron, "last_spike_tick", -1)),
            "last_external_current": float(
                getattr(neuron, "last_external_current", 0.0)
            ),
            "last_synaptic_current": float(
                getattr(neuron, "last_synaptic_current", 0.0)
            ),
            "is_input": bool(network.is_input_cell(neuron_id)),
            "is_output": bool(network.is_output_cell(neuron_id)),
        }

    def _runtime_io_payload(self, bridge: OperatorBridge) -> dict[str, JSONValue]:
        network = bridge.controller.network
        snapshot = self.dashboard_server.dashboard_state.snapshot()
        mode = snapshot.experiment_state.current_mode
        input_ids = sorted(
            int(value)
            for value in cast(Iterable[int], getattr(network, "input_cells", ()))
        )
        output_ids = sorted(
            int(value)
            for value in cast(Iterable[int], getattr(network, "output_cells", ()))
        )
        controller_state = bridge.controller.telemetry.controller_state
        controller_state_value = getattr(
            controller_state, "value", str(controller_state)
        )
        return {
            "tick": int(getattr(network, "current_tick", 0)),
            "mode": mode,
            "controller_state": str(controller_state_value),
            "manual_injection_allowed": (
                mode in {"operator", "debug"} and controller_state_value != "running"
            ),
            "operator_intervention": False,
            "scientific_evidence": False,
            "automatic_evidence_promotion": False,
            "input_neurons": [
                self._runtime_io_neuron_state(network, neuron_id)
                for neuron_id in input_ids[:200]
            ],
            "output_neurons": [
                self._runtime_io_neuron_state(network, neuron_id)
                for neuron_id in output_ids[:200]
            ],
            "counts": {
                "input_neurons": len(input_ids),
                "output_neurons": len(output_ids),
            },
            "limits": {
                "max_visible_per_role": 200,
                "max_ticks_per_injection": 10_000,
                "max_abs_current": 1_000.0,
            },
            "scientific_boundary": (
                "Manual runtime I/O is an operator/debug intervention only. "
                "It is disabled in experiment mode and never counts as scientific evidence."
            ),
        }

    def _send_runtime_io(self) -> None:
        bridge = self._require_bridge()
        self._send_json(self._runtime_io_payload(bridge))

    def _send_runtime_io_injection(
        self, bridge: OperatorBridge, body: dict[str, object]
    ) -> None:
        mode = (
            self.dashboard_server.dashboard_state.snapshot().experiment_state.current_mode
        )
        if mode == "experiment":
            self._send_json(
                {
                    "ok": False,
                    "error": "Manual current injection is locked in experiment mode.",
                    "mode": mode,
                    "operator_intervention": True,
                    "scientific_evidence": False,
                },
                HTTPStatus.CONFLICT,
            )
            return
        if mode not in {"operator", "debug"}:
            raise InvalidRequestError(
                f"Manual injection is not permitted in mode: {mode}"
            )

        neuron_id = self._int_field(body, "neuron_id", minimum=0, maximum=(1 << 63) - 1)
        ticks = self._int_field(body, "ticks", minimum=1, maximum=10_000)
        current_raw = body.get("current")
        if isinstance(current_raw, bool) or not isinstance(current_raw, (int, float)):
            raise InvalidRequestError("current must be a finite number")
        current = float(current_raw)
        if not math.isfinite(current) or abs(current) > 1_000.0:
            raise InvalidRequestError("current must be finite and within [-1000, 1000]")

        network = bridge.controller.network
        io_network = cast(_RuntimeIOCapable, network)
        if not io_network.is_input_cell(neuron_id):
            raise InvalidRequestError(
                f"neuron_id {neuron_id} is not a registered input neuron"
            )
        controller_state = bridge.controller.telemetry.controller_state
        controller_state_value = getattr(
            controller_state, "value", str(controller_state)
        )
        if controller_state_value == "running":
            self._send_json(
                {
                    "ok": False,
                    "error": "Manual current injection is unavailable while runtime is running.",
                    "mode": mode,
                    "operator_intervention": True,
                    "scientific_evidence": False,
                },
                HTTPStatus.CONFLICT,
            )
            return

        before_tick = int(getattr(network, "current_tick", 0))
        before_input = self._runtime_io_neuron_state(network, neuron_id)
        output_ids = sorted(
            int(value)
            for value in cast(Iterable[int], getattr(network, "output_cells", ()))
        )
        before_outputs: dict[str, JSONValue] = {
            str(output_id): cast(
                JSONValue, self._runtime_io_neuron_state(network, output_id)
            )
            for output_id in output_ids[:200]
        }
        spike_before = int(getattr(network, "total_spikes", 0))
        io_network.inject_current(neuron_id, current)
        telemetry = bridge.controller.run_ticks(ticks)
        after_input = self._runtime_io_neuron_state(network, neuron_id)
        after_outputs: dict[str, JSONValue] = {
            str(output_id): cast(
                JSONValue, self._runtime_io_neuron_state(network, output_id)
            )
            for output_id in output_ids[:200]
        }
        after_tick = int(getattr(network, "current_tick", 0))
        spike_after = int(getattr(network, "total_spikes", 0))
        self._send_json(
            {
                "ok": True,
                "mode": mode,
                "operator_intervention": True,
                "scientific_evidence": False,
                "automatic_evidence_promotion": False,
                "request": {
                    "neuron_id": neuron_id,
                    "current": current,
                    "ticks": ticks,
                },
                "before": {
                    "tick": before_tick,
                    "input": before_input,
                    "outputs": before_outputs,
                },
                "after": {
                    "tick": after_tick,
                    "input": after_input,
                    "outputs": after_outputs,
                    "telemetry": telemetry.to_dict(),
                },
                "delta": {
                    "ticks": after_tick - before_tick,
                    "total_spikes": spike_after - spike_before,
                    "input_v": cast(float, after_input["v"])
                    - cast(float, before_input["v"]),
                    "input_u": cast(float, after_input["u"])
                    - cast(float, before_input["u"]),
                },
                "scientific_boundary": (
                    "This result records a manual operator/debug intervention and must not "
                    "be interpreted as an experimental observation."
                ),
            }
        )

    def _dispatch_structural_post(
        self,
        bridge: OperatorBridge,
        path: str,
        body: dict[str, object],
    ) -> StructuralCommandResult | None:
        """Dispatch one explicit operator mutation command."""

        if path == "/api/structural/approve":
            return bridge.approve_structural(
                self._string_field(
                    body,
                    "proposal_id",
                )
            )

        if path == "/api/structural/reject":
            return bridge.reject_structural(
                self._string_field(
                    body,
                    "proposal_id",
                )
            )

        if path == "/api/structural/undo":
            return bridge.undo_structural()

        if path == "/api/structural/auto-approval":
            return bridge.set_auto_approval(
                self._bool_field(
                    body,
                    "enabled",
                )
            )

        if path == "/api/runtime/ticks":
            count = self._int_field(
                body,
                "count",
                minimum=1,
                maximum=10_000,
            )

            return bridge.run_ticks(count)

        if path == "/api/runtime/single-step":
            return bridge.single_step()

        if path == "/api/runtime/snapshot":
            return bridge.request_snapshot()

        if path == "/api/runtime/command":
            command = self._string_field(
                body,
                "command",
            )

            ticks_value = body.get("ticks")

            if ticks_value is not None:
                ticks = self._int_field(
                    body,
                    "ticks",
                    minimum=1,
                    maximum=10_000,
                )

                result = bridge.command(
                    command,
                    ticks=ticks,
                )

            else:
                result = bridge.command(command)

            ok = bool(result.get("ok", False))

            if ok:
                message = str(
                    result.get(
                        "status",
                        "command completed",
                    )
                )
            else:
                message = str(
                    result.get(
                        "error",
                        "command failed",
                    )
                )

            return StructuralCommandResult(
                ok,
                message,
            )

        return None

    # ========================================================================
    # Heatmap
    # ========================================================================

    def _serve_heatmap(
        self,
        query: dict[str, list[str]],
    ) -> None:
        source = self.dashboard_server.heatmap_source

        if source is None:
            self._send_json(
                {"error": ("No .b5d snapshot configured for heatmaps.")},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        kind = query.get(
            "kind",
            ["activity"],
        )[0]

        snapshot_name = query.get(
            "snapshot",
            [None],
        )[0]

        try:
            payload = source.build(
                kind,
                snapshot_name,
            )

        except ValueError as exc:
            self._send_json(
                {"error": str(exc)},
                HTTPStatus.BAD_REQUEST,
            )
            return

        except FileNotFoundError as exc:
            self._send_json(
                {"error": str(exc)},
                HTTPStatus.NOT_FOUND,
            )
            return

        except RuntimeError as exc:
            self._send_json(
                {"error": str(exc)},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        self._send_json(payload.to_json())

    # ========================================================================
    # Live Projection (LIVE_RUNTIME source — never from snapshot)
    # ========================================================================

    def _serve_live_projection(
        self,
        query: dict[str, list[str]],
    ) -> None:
        """Serve a live runtime projection.

        This endpoint reads directly from the in-memory NeuralNetwork,
        never from a .b5d snapshot file. The response is tagged as
        ``live_runtime`` so the frontend can distinguish it from
        snapshot-based heatmaps.
        """
        try:
            bridge = self._require_bridge()
        except BridgeNotConfiguredError:
            self._send_json(
                {"error": "No live runtime available."},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        # Check if telemetry is available
        if bridge.live_projection.frame_store is None:
            self._send_json(
                {
                    "error": "Live telemetry is not enabled (no TelemetryFrameStore configured)."
                },
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        kind = query.get("kind", ["activity"])[0]
        dim_x = int(query.get("dimension_x", ["0"])[0])
        dim_y = int(query.get("dimension_y", ["1"])[0])
        bins = int(query.get("resolution", ["50"])[0])
        aggregation = query.get("aggregation", ["mean"])[0]

        try:
            projection = bridge.live_projection.project(
                kind=kind,
                dim_x=dim_x,
                dim_y=dim_y,
                bins=bins,
                aggregation=aggregation,
            )
        except ValueError as exc:
            self._send_json(
                {"error": str(exc)},
                HTTPStatus.BAD_REQUEST,
            )
            return

        self._send_json(projection.to_json())

    # ========================================================================
    # Live IO Flow
    # ========================================================================

    def _serve_live_io_flow(self) -> None:
        try:
            bridge = self._require_bridge()
        except BridgeNotConfiguredError:
            self._send_json(
                {"error": "No live runtime available."},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        network = getattr(bridge.controller, "network", None)
        if network is None:
            self._send_json(
                {"error": "Live network is not available."},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        telemetry = bridge.live_projection.frame_store
        acc: ActivityWindowAccumulator | None = (
            telemetry.accumulator if telemetry is not None else None
        )

        generation = native_observation_generation(bridge.controller, network)
        try:
            data = compute_io_flow(network, acc)
        except Exception as exc:
            self._send_json(
                {"error": str(exc)},
                HTTPStatus.INTERNAL_SERVER_ERROR,
            )
            return

        payload = data.to_json()
        state = getattr(bridge.controller, "state", None)
        matched = (
            generation is not None
            and native_observation_generation(bridge.controller, network) == generation
        )
        payload["observation_generation"] = generation if matched else None
        payload["observation_controller_state"] = (
            str(getattr(state, "value", state))
            if matched and state is not None
            else None
        )
        self._send_json(payload)

    # ========================================================================
    # Live Population Overview
    # ========================================================================

    def _serve_live_population(self) -> None:
        try:
            bridge = self._require_bridge()
        except BridgeNotConfiguredError:
            self._send_json(
                {"error": "No live runtime available."},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        network = getattr(bridge.controller, "network", None)
        if network is None:
            self._send_json(
                {"error": "Live network is not available."},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        telemetry = bridge.live_projection.frame_store
        acc: ActivityWindowAccumulator | None = (
            telemetry.accumulator if telemetry is not None else None
        )

        try:
            data = compute_population_data(network, acc)
        except Exception as exc:
            self._send_json(
                {"error": str(exc)},
                HTTPStatus.INTERNAL_SERVER_ERROR,
            )
            return

        self._send_json(data.to_json())

    # ========================================================================
    # Live Rate Histogram
    # ========================================================================

    def _serve_live_histogram(self, query: dict[str, list[str]]) -> None:
        try:
            bridge = self._require_bridge()
        except BridgeNotConfiguredError:
            self._send_json(
                {"error": "No live runtime available."},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        network = getattr(bridge.controller, "network", None)
        if network is None:
            self._send_json(
                {"error": "Live network is not available."},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        telemetry = bridge.live_projection.frame_store
        acc: ActivityWindowAccumulator | None = (
            telemetry.accumulator if telemetry is not None else None
        )
        num_bins = int(query.get("bins", ["30"])[0])

        try:
            data = compute_rate_histogram(network, acc, num_bins=num_bins)
        except Exception as exc:
            self._send_json(
                {"error": str(exc)},
                HTTPStatus.INTERNAL_SERVER_ERROR,
            )
            return

        self._send_json(data.to_json())

    # ========================================================================
    # Live Spike Raster
    # ========================================================================

    def _serve_live_raster(self) -> None:
        try:
            bridge = self._require_bridge()
        except BridgeNotConfiguredError:
            self._send_json(
                {"error": "No live runtime available."},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        network = getattr(bridge.controller, "network", None)
        if network is None:
            self._send_json(
                {"error": "Live network is not available."},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        telemetry = bridge.live_projection.frame_store
        acc: ActivityWindowAccumulator | None = (
            telemetry.accumulator if telemetry is not None else None
        )

        try:
            data = compute_spike_raster(network, acc)
        except Exception as exc:
            self._send_json(
                {"error": str(exc)},
                HTTPStatus.INTERNAL_SERVER_ERROR,
            )
            return

        self._send_json(data.to_json())

    def _serve_scientific_metrics(self) -> None:
        try:
            bridge = self._require_bridge()
        except BridgeNotConfiguredError:
            self._send_json(
                {"error": "No live runtime available."}, HTTPStatus.SERVICE_UNAVAILABLE
            )
            return
        network = getattr(bridge.controller, "network", None)
        if network is None:
            self._send_json(
                {"error": "Live network is not available."},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return
        telemetry_store = bridge.live_projection.frame_store
        accumulator = (
            telemetry_store.accumulator if telemetry_store is not None else None
        )
        runtime_tick = getattr(network, "current_tick", 0)
        telemetry = (
            telemetry_store.stats_at(runtime_tick)
            if telemetry_store is not None
            else None
        )
        self._send_json(
            build_scientific_metrics(
                network,
                accumulator,
                self.dashboard_server.dashboard_state.snapshot(),
                telemetry,
            )
        )

    # ========================================================================
    # Snapshots
    # ========================================================================

    def _serve_snapshots(self) -> None:
        source = self.dashboard_server.heatmap_source

        if source is None:
            self._send_json(
                {
                    "error": "No heatmap source configured.",
                },
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        try:
            entries = source.list_snapshots()

            snapshots = [entry.to_json() for entry in entries]

            self._send_json(
                {
                    "snapshots": cast(
                        list[JSONValue],
                        snapshots,
                    )
                }
            )

        except Exception as exc:
            self._send_json(
                {
                    "error": str(exc),
                },
                HTTPStatus.INTERNAL_SERVER_ERROR,
            )

    def _serve_snapshot_info(self) -> None:
        """Return info about the current active snapshot."""
        source = self.dashboard_server.heatmap_source

        if source is None or not hasattr(source, "snapshot_path"):
            self._send_json(
                {
                    "active": False,
                    "path": None,
                    "tick": None,
                    "size_bytes": None,
                    "message": "No snapshot source configured.",
                }
            )
            return

        try:
            path = source.snapshot_path
            info: dict[str, object] = {
                "active": path.exists(),
                "path": str(path.name) if path.exists() else None,
                "tick": None,
                "size_bytes": path.stat().st_size if path.exists() else None,
            }

            if path.exists():
                try:
                    from src.storage.b5d import B5DReader

                    reader = B5DReader(str(path))
                    info["tick"] = reader.header.snapshot_tick
                    reader.close()
                except Exception:
                    pass

            self._send_json(cast(dict[str, JSONValue], info))
        except Exception as exc:
            self._send_json(
                {"active": False, "error": str(exc)},
                HTTPStatus.INTERNAL_SERVER_ERROR,
            )

    # ========================================================================
    # Documentation
    # ========================================================================

    def _serve_docs(
        self,
        query: dict[str, list[str]],
    ) -> None:
        docs_source = self.dashboard_server.docs_source or create_docs_source(
            _DEFAULT_DOCS_ROOT
        )

        recursive = (
            query.get(
                "recursive",
                ["false"],
            )[0].lower()
            == "true"
        )

        file_type = query.get(
            "type",
            [None],
        )[0]

        try:
            from .docs_source import DocumentationEntry

            entries: list[DocumentationEntry] = list(
                docs_source.list_documents(recursive=recursive)
            )

            if file_type:
                from .docs_source import FileType

                try:
                    requested_type = FileType(file_type)

                    entries = [
                        entry for entry in entries if entry.file_type == requested_type
                    ]

                except ValueError:
                    self._send_json(
                        {
                            "error": (
                                f"Unknown documentation file type: " f"{file_type}"
                            )
                        },
                        HTTPStatus.BAD_REQUEST,
                    )
                    return

            documents = [entry.to_json() for entry in entries]

            self._send_json(
                {
                    "documents": cast(
                        list[JSONValue],
                        documents,
                    )
                }
            )

        except FileNotFoundError as exc:
            self._send_json(
                {"error": str(exc)},
                HTTPStatus.NOT_FOUND,
            )

        except Exception as exc:
            self._send_json(
                {"error": str(exc)},
                HTTPStatus.INTERNAL_SERVER_ERROR,
            )

    def _serve_doc_file(
        self,
        path: str,
        query: dict[str, list[str]],
    ) -> None:
        docs_source = self.dashboard_server.docs_source or create_docs_source(
            _DEFAULT_DOCS_ROOT
        )

        prefix = "/api/docs-files/"

        if not path.startswith(prefix):
            self._send_api_not_found(path)
            return

        file_path = unquote(path[len(prefix) :])

        if not file_path:
            raise InvalidRequestError("Document path must not be empty.")

        preview = query.get(
            "preview",
            ["false"],
        )[
            0
        ].lower() in {"1", "true", "yes", "on"}

        try:
            entry = docs_source.get_document(file_path)

            if preview:
                content = docs_source.read_preview(file_path)
            else:
                content = docs_source.read_content(file_path)

            self._send_json(
                {
                    "metadata": entry.to_json(),
                    "content": content,
                    "is_preview": preview,
                }
            )

        except FileNotFoundError:
            self._send_json(
                {"error": (f"Document not found: {file_path}")},
                HTTPStatus.NOT_FOUND,
            )

        except ValueError as exc:
            self._send_json(
                {
                    "error": str(exc),
                },
                HTTPStatus.BAD_REQUEST,
            )

    # ========================================================================
    # Docs API – Tree, Statistics, Search
    # ========================================================================

    def _serve_docs_tree(self) -> None:
        docs_source = self.dashboard_server.docs_source or create_docs_source(
            _DEFAULT_DOCS_ROOT
        )
        try:
            tree = docs_source.get_directory_structure()
            self._send_json(tree)
        except Exception as exc:
            self._send_json(
                {"error": str(exc)},
                HTTPStatus.INTERNAL_SERVER_ERROR,
            )

    def _serve_docs_statistics(self) -> None:
        docs_source = self.dashboard_server.docs_source or create_docs_source(
            _DEFAULT_DOCS_ROOT
        )
        try:
            entries = docs_source.list_documents(recursive=True)
            total_files = len(entries)
            total_size = sum(e.size_bytes for e in entries)
            supported = sum(1 for e in entries if e.supported)
            self._send_json(
                {
                    "total_files": total_files,
                    "total_size_bytes": total_size,
                    "supported_files": supported,
                }
            )
        except Exception as exc:
            self._send_json(
                {"error": str(exc)},
                HTTPStatus.INTERNAL_SERVER_ERROR,
            )

    def _serve_docs_search(self, query: dict[str, list[str]]) -> None:
        docs_source = self.dashboard_server.docs_source or create_docs_source(
            _DEFAULT_DOCS_ROOT
        )
        q = query.get("q", [""])[0].lower().strip()
        if not q or len(q) < 2:
            self._send_json({"results": []})
            return
        try:
            entries = docs_source.list_documents(recursive=True)
            results = [
                {
                    "name": e.name,
                    "path": e.path,
                    "size_bytes": e.size_bytes,
                    "file_type": e.file_type.value,
                }
                for e in entries
                if q in e.name.lower() or q in e.path.lower()
            ]
            self._send_json({"results": cast(list[JSONValue], results)})
        except Exception as exc:
            self._send_json(
                {"error": str(exc)},
                HTTPStatus.INTERNAL_SERVER_ERROR,
            )

    # ========================================================================
    # Research API (B5D-SEF)
    # ========================================================================

    def _require_research_source(self) -> ResearchSource:
        source = self.dashboard_server.research_source
        if source is None or not source.is_available():
            raise BridgeNotConfiguredError("Research source is not configured.")
        return source

    def _serve_research_summary(self) -> None:
        source = self.dashboard_server.research_source
        if source is None:
            self._send_json(
                {"available": False, "categories": {}},
                HTTPStatus.OK,
            )
            return
        self._send_json(source.registry_summary())

    def _serve_research_documents(self) -> None:
        source = self.dashboard_server.research_source
        if source is None:
            self._send_json(
                {"documents": []},
                HTTPStatus.OK,
            )
            return
        documents = [
            {
                "name": doc.name,
                "path": doc.path,
                "kind": doc.kind,
                "size_bytes": doc.size_bytes,
                "category": doc.category,
            }
            for doc in source.list_documents()
        ]
        self._send_json({"documents": cast(list[JSONValue], documents)})

    def _serve_research_reports(self) -> None:
        source = self.dashboard_server.research_source
        if source is None:
            self._send_json(
                {"reports": []},
                HTTPStatus.OK,
            )
            return
        self._send_json({"reports": cast(list[JSONValue], source.generated_reports())})

    def _serve_ai_reports(self, query: dict[str, list[str]]) -> None:
        source = self.dashboard_server.research_source
        if source is None:
            self._send_json({"reports": []})
            return
        experiment_id = query.get("experiment_id", [None])[0]
        self._send_json(
            {"reports": cast(list[JSONValue], source.ai_reports(experiment_id))}
        )

    def _serve_ai_report(self, path: str) -> None:
        source = self._require_research_source()
        report_path = unquote(path[len("/api/research/ai-reports/") :])
        if not report_path or report_path.endswith("/review"):
            self._send_api_not_found(path)
            return
        try:
            content = source.read_content(f"reports/{report_path}")
        except FileNotFoundError:
            self._send_json({"error": "AI report not found."}, HTTPStatus.NOT_FOUND)
            return
        self._send_json({"path": f"reports/{report_path}", "content": content})

    def _generate_ai_report(self, body: dict[str, object]) -> None:
        experiment_id = body.get("experiment_id")
        if not isinstance(experiment_id, str) or not experiment_id:
            raise InvalidRequestError("experiment_id is required.")
        backend = self.dashboard_server.research_ai_backend
        source = self._require_research_source()
        if backend is None:
            self._send_json(
                {"error": "No AI backend is configured; report was not generated."},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return
        report = AIRRPipeline(source.root()).analyze(experiment_id, backend)
        ai_result: dict[str, object] = {
            "status": "generated",
            "report_id": report.report_id,
            "json": f"experiments/{experiment_id}/reports/{report.report_id}.json",
            "markdown": f"experiments/{experiment_id}/reports/{report.report_id}.md",
            "human_review": "PENDING",
            "scientific_evidence": False,
        }
        summary_path = write_experiment_summary(source.root(), experiment_id, ai_result)
        response = report.to_dict()
        response["summary"] = summary_path
        self._send_json(response, HTTPStatus.CREATED)

    def _handle_chat_config_action(self, body: dict[str, object]) -> None:
        """Handle 'config' action from the research chat: read or update config."""
        from src.research_assistant.config_tool import (
            apply_config_change,
            get_config_value,
            validate_config_change,
        )

        config_path = self.dashboard_server.research_chat_config_path
        if config_path is None or not config_path.is_file():
            self._send_json(
                {"error": "No active config file is set on this server."},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        sub_action = body.get("config_action", "read")
        key = body.get("key")
        if not isinstance(key, str) or not key.strip():
            self._send_json(
                {"error": "key is required."},
                HTTPStatus.BAD_REQUEST,
            )
            return
        key = key.strip()

        if sub_action == "read":
            found, value = get_config_value(config_path, key)
            if found:
                self._send_json({"key": key, "value": value})
            else:
                self._send_json(
                    {"error": f"Key '{key}' not found in config."},
                    HTTPStatus.NOT_FOUND,
                )
        elif sub_action == "write":
            value = body.get("value")
            error = validate_config_change(key, value)
            if error is not None:
                self._send_json(
                    {"error": error},
                    HTTPStatus.BAD_REQUEST,
                )
                return
            success, message = apply_config_change(config_path, key, value)
            if success:
                print(f"🔧 Config change via chat: {key} = {value!r}")
                self._send_json({"success": True, "message": message})
            else:
                self._send_json(
                    {"error": message},
                    HTTPStatus.INTERNAL_SERVER_ERROR,
                )
        else:
            self._send_json(
                {"error": "config_action must be 'read' or 'write'."},
                HTTPStatus.BAD_REQUEST,
            )

    def _execute_chat_config_commands(self, answer: str) -> list[dict[str, object]]:
        """Parse and execute [CONFIG_READ] and [CONFIG_WRITE] commands from AI response."""
        from src.research_assistant.config_tool import (
            apply_config_change,
            get_config_value,
        )

        config_path = self.dashboard_server.research_chat_config_path
        if config_path is None or not config_path.is_file():
            return []

        results: list[dict[str, object]] = []
        for line in answer.splitlines():
            line = line.strip()
            # Match [CONFIG_READ] key.name
            if line.startswith("[CONFIG_READ]") or line.startswith("[CONFIG_READ]"):
                key = (
                    line.split("]", 1)[1].strip() if "]" in line else line[13:].strip()
                )
                if key:
                    found, current_value = get_config_value(config_path, key)
                    results.append(
                        {
                            "action": "read",
                            "key": key,
                            "found": found,
                            "value": cast(JSONValue, current_value) if found else None,
                        }
                    )
            # Match [CONFIG_WRITE] key.name = value
            elif line.startswith("[CONFIG_WRITE]") or line.startswith("[CONFIG_WRITE]"):
                rest = (
                    line.split("]", 1)[1].strip() if "]" in line else line[14:].strip()
                )
                if "=" in rest:
                    key = rest.split("=", 1)[0].strip()
                    value_str = rest.split("=", 1)[1].strip()
                    # Parse value: try int, float, bool, list, or keep as string
                    parsed_value: object = value_str
                    if value_str.lower() == "true":
                        parsed_value = True
                    elif value_str.lower() == "false":
                        parsed_value = False
                    else:
                        try:
                            parsed_value = int(value_str)
                        except ValueError:
                            try:
                                parsed_value = float(value_str)
                            except ValueError:
                                if value_str.startswith("[") and value_str.endswith(
                                    "]"
                                ):
                                    try:
                                        parsed_value = json.loads(value_str)
                                    except (json.JSONDecodeError, ValueError):
                                        pass
                    success, message = apply_config_change(
                        config_path, key, parsed_value
                    )
                    results.append(
                        {
                            "action": "write",
                            "key": key,
                            "value": cast(JSONValue, parsed_value),
                            "success": success,
                            "message": message,
                        }
                    )
        return results

    def _research_chat(self, body: dict[str, object]) -> None:
        source = self._require_research_source()
        action = body.get("action", "ask")
        if action == "execute_registered_experiment":
            workflow = body.get("workflow")
            if not isinstance(workflow, dict):
                raise InvalidRequestError("workflow object is required for execution.")
            self._run_experiment_workflow(cast(dict[str, object], workflow))
            return
        if action == "config":
            self._handle_chat_config_action(body)
            return
        if action != "ask":
            raise InvalidRequestError("Unknown research chat action.")
        response_mode = body.get("response_mode", "detailed")
        if response_mode not in {"short", "detailed", "scientific"}:
            raise InvalidRequestError(
                "response_mode must be short, detailed, or scientific."
            )
        response_mode = str(response_mode)
        message = body.get("message")
        if not isinstance(message, str) or not message.strip():
            raise InvalidRequestError("message is required.")
        backend = self.dashboard_server.research_chat_backend
        if backend is None:
            self._send_json(
                {"error": "No research chat backend is configured."},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return
        docs = self.dashboard_server.docs_source or create_docs_source(
            _DEFAULT_DOCS_ROOT
        )
        # No external request before explicit per-message approval and validation.
        is_fallback = (
            self.dashboard_server.research_chat_settings.get("provider")
            == "local-fallback"
        )
        wants_web = body.get("web_search") is True
        if wants_web:
            if body.get("web_search_confirmed") is not True:
                raise InvalidRequestError(
                    "External web search requires explicit per-message confirmation."
                )
            if is_fallback:
                raise InvalidRequestError(
                    "The local fallback cannot use web results. No query was sent."
                )
            if not self.dashboard_server.research_chat_web_search_enabled:
                raise InvalidRequestError("Web search is disabled in chat settings.")
        conversation_context = body.get("conversation_context", "")
        if (
            not isinstance(conversation_context, str)
            or len(conversation_context) > 20_000
        ):
            raise InvalidRequestError(
                "conversation_context must be text up to 20000 characters."
            )
        images = body.get("images", [])
        if not isinstance(images, list):
            raise InvalidRequestError(
                "images must contain at most four small base64 strings."
            )
        raw_images = cast(list[object], images)
        if (
            any(
                not isinstance(image, str) or len(image) > 4_000_000
                for image in raw_images
            )
            or len(raw_images) > 4
        ):
            raise InvalidRequestError(
                "images must contain at most four small base64 strings."
            )
        images = cast(list[str], raw_images)
        if images and not self.dashboard_server.research_chat_vision_enabled:
            raise InvalidRequestError("Vision is disabled in chat settings.")
        context_chars = self.dashboard_server.research_chat_context_chars
        requested_context_chars = body.get("max_context_chars")
        if requested_context_chars is not None:
            if (
                not isinstance(requested_context_chars, int)
                or not 4_000 <= requested_context_chars <= 120_000
            ):
                raise InvalidRequestError(
                    "max_context_chars must be between 4000 and 120000."
                )
            context_chars = requested_context_chars
        snapshot = self.dashboard_server.dashboard_state.snapshot()
        system_context = json.dumps(
            {
                "current_time": datetime.datetime.now().astimezone().isoformat(),
                "runtime": snapshot.runtime,
                "system": snapshot.system,
                "health": snapshot.health.to_json(),
            },
            default=str,
            sort_keys=True,
        )
        request_backend = backend
        ollama = self.dashboard_server.research_chat_ollama_backend
        if ollama is not None and (
            images or self.dashboard_server.research_chat_tools_enabled
        ):

            def _ollama_generate(prompt: str) -> str:
                generated_text, _metadata = ollama.generate_text(
                    prompt,
                    images=images,
                    tools=(
                        []
                        if not self.dashboard_server.research_chat_tools_enabled
                        else []
                    ),
                )
                return generated_text

            request_backend = chat_backend_from_text_backend(_ollama_generate)
        # Reduziere Kontext für Fallback-Backend (sowieso kein LLM-Kontext nötig)
        web_context = self._search_web(message) if wants_web else ""
        effective_context_chars = (
            min(context_chars, 8000) if is_fallback else context_chars
        )
        try:
            answer, metadata = ResearchChat(
                cast(Any, source),
                cast(Any, docs),
                request_backend,
                max_context_chars=effective_context_chars,
                system_context=system_context if not is_fallback else "",
                system_prompt=self.dashboard_server.research_chat_system_prompt,
                conversation_context=conversation_context,
                handoff_prompt=self.dashboard_server.research_chat_handoff_prompt,
                response_mode=response_mode,
                web_context=web_context if not is_fallback else "",
                config_tool_enabled=self.dashboard_server.research_chat_tools_enabled,
            ).answer(message)
            # Parse config commands from AI response
            config_results = self._execute_chat_config_commands(answer)
            self._send_json(
                {
                    "answer": answer,
                    "metadata": cast(JSONValue, metadata),
                    "grounded": True,
                    "config_results": cast(JSONValue, config_results),
                }
            )
        except (OSError, TimeoutError) as exc:
            # Automatisches Fallback bei Provider-Fehler:
            # 1. Versuche kleines Ollama-Modell (z. B. gemma3:1b)
            # 2. Wenn das auch fehlschlägt, lokales Fallback
            fallback_ollama = (
                self.dashboard_server.research_chat_ollama_fallback_backend
            )
            fallback_local = self.dashboard_server.research_chat_fallback_backend
            used_fallback = False

            # Stufe 1: Kleines Ollama-Modell
            if fallback_ollama is not None and not is_fallback:
                print(
                    f"⚠️ Primary model failed ({exc}), "
                    f"trying fallback model {fallback_ollama.model}"
                )
                try:
                    fb_backend = chat_backend_from_text_backend(
                        fallback_ollama.generate_text
                    )
                    answer, metadata = ResearchChat(
                        cast(Any, source),
                        cast(Any, docs),
                        fb_backend,
                        max_context_chars=8000,
                        system_context="",
                        system_prompt=self.dashboard_server.research_chat_system_prompt,
                        conversation_context=conversation_context,
                        handoff_prompt=self.dashboard_server.research_chat_handoff_prompt,
                        response_mode=response_mode,
                        web_context="",
                        config_tool_enabled=False,
                    ).answer(message)
                    self._send_json(
                        {
                            "answer": answer,
                            "metadata": cast(JSONValue, metadata),
                            "grounded": True,
                            "fallback": True,
                            "fallback_model": fallback_ollama.model,
                        }
                    )
                    used_fallback = True
                    return
                except (OSError, TimeoutError) as fb_err:
                    print(
                        f"⚠️ Fallback model also failed ({fb_err}), "
                        f"trying local-fallback"
                    )

            # Stufe 2: Lokales Fallback (regelbasiert)
            if fallback_local is not None and not used_fallback:
                print(
                    "⚠️ All models failed, "
                    "falling back to local-fallback for this request"
                )
                fallback_backend = chat_backend_from_text_backend(
                    fallback_local.generate_text
                )
                answer, metadata = ResearchChat(
                    cast(Any, source),
                    cast(Any, docs),
                    fallback_backend,
                    max_context_chars=8000,
                    system_context="",
                    system_prompt=self.dashboard_server.research_chat_system_prompt,
                    conversation_context=conversation_context,
                    handoff_prompt=self.dashboard_server.research_chat_handoff_prompt,
                    response_mode=response_mode,
                    web_context="",
                    config_tool_enabled=False,
                ).answer(message)
                self._send_json(
                    {
                        "answer": answer,
                        "metadata": cast(JSONValue, metadata),
                        "grounded": True,
                        "fallback": True,
                        "fallback_reason": str(exc),
                    }
                )
            else:
                raise

    def _run_learning_workflow(self, body: dict[str, object]) -> None:
        """Run only the fixed, explicitly operator-triggered learning workflow."""
        if body.get("operator_confirmed") is not True:
            raise InvalidRequestError(
                "operator_confirmed must be true to start learning."
            )
        workflow = dict(body)
        workflow.pop("operator_confirmed", None)
        workflow["protocol"] = "science_suite_v1"
        self._run_experiment_workflow(workflow)

    def _learning_preparation(self, body: dict[str, object]) -> None:
        """Persist or approve a guarded, non-executable learning preparation."""
        source = self._require_research_source()
        service = LearningPreparationService(
            source.root() / "learning" / "preparations"
        )
        action = body.get("action", "create")
        if action == "approve":
            plan_id = self._string_field(body, "plan_id")
            approved_by = self._string_field(body, "approved_by")
            plan = service.approve(
                service.load_proposal(plan_id),
                approved_by=approved_by,
                approval_note=str(body.get("approval_note", "")),
            )
            path = service.persist_approved(plan)
            self._send_json(
                {
                    "status": "approved",
                    "path": str(path.relative_to(source.root())).replace("\\", "/"),
                    "plan": cast(JSONValue, plan.to_dict()),
                },
                HTTPStatus.CREATED,
            )
            return
        if action != "create":
            raise InvalidRequestError("action must be create or approve")
        objective = body.get("objective")
        if not isinstance(objective, dict):
            raise InvalidRequestError("objective object is required")
        typed_objective = cast(dict[str, object], objective)
        raw_sources = body.get("sources", [])
        if not isinstance(raw_sources, list):
            raise InvalidRequestError("sources must be a list")
        typed_sources = cast(list[object], raw_sources)
        sources = [
            self._learning_source_from_mapping(cast(dict[str, object], item))
            for item in typed_sources
            if isinstance(item, dict)
        ]
        proposal = service.create_proposal(
            plan_id=self._string_field(body, "plan_id"),
            objective=LearningObjective(
                objective_id=self._mapping_string(typed_objective, "objective_id"),
                description=self._mapping_string(typed_objective, "description"),
                success_metric=self._mapping_string(typed_objective, "success_metric"),
                evaluation_question=self._mapping_string(
                    typed_objective, "evaluation_question"
                ),
            ),
            sources=sources,
            baseline_protocol=self._string_field(body, "baseline_protocol"),
            exposure_protocol=self._string_field(body, "exposure_protocol"),
            evaluation_protocol=self._string_field(body, "evaluation_protocol"),
            stopping_rule=self._string_field(body, "stopping_rule"),
            controls=(
                [str(value) for value in cast(list[object], body.get("controls", []))]
                if isinstance(body.get("controls", []), list)
                else []
            ),
            origin=LearningPlanOrigin(
                str(body.get("origin", LearningPlanOrigin.HUMAN.value))
            ),
            rationale=str(body.get("rationale", "")),
            ai_interaction_id=(
                cast(str | None, body.get("ai_interaction_id"))
                if isinstance(body.get("ai_interaction_id"), str)
                else None
            ),
            raw_proposal_payload=body,
        )
        path = service.persist_proposal(proposal)
        self._send_json(
            {
                "status": "created",
                "path": str(path.relative_to(source.root())).replace("\\", "/"),
                "proposal": cast(JSONValue, proposal.to_dict()),
            },
            HTTPStatus.CREATED,
        )

    def _list_learning_preparations(self) -> None:
        source = self._require_research_source()
        service = LearningPreparationService(
            source.root() / "learning" / "preparations"
        )
        self._send_json({"plans": cast(JSONValue, service.list_plans())})

    @staticmethod
    def _mapping_string(mapping: dict[str, object], name: str) -> str:
        value = mapping.get(name)
        if not isinstance(value, str) or not value.strip():
            raise InvalidRequestError(f"'{name}' must be a non-empty string.")
        return value.strip()

    @classmethod
    def _learning_source_from_mapping(
        cls, item: dict[str, object]
    ) -> LearningSourceRef:
        return LearningSourceRef(
            source_id=cls._mapping_string(item, "source_id"),
            digest=cls._mapping_string(item, "digest"),
            origin=cls._mapping_string(item, "origin"),
            partition=LearningDataPartition(cls._mapping_string(item, "partition")),
            trust=str(item.get("trust", "UNKNOWN")),
        )

    def _update_research_chat_settings(self, body: dict[str, object]) -> None:
        """Update bounded runtime chat preferences from the settings panel."""
        server = self.dashboard_server
        if "system_prompt" in body:
            prompt = body["system_prompt"]
            if not isinstance(prompt, str) or len(prompt) > 8_000:
                raise InvalidRequestError(
                    "system_prompt must be text up to 8000 characters."
                )
            server.research_chat_system_prompt = prompt.strip()
        if "handoff_prompt" in body:
            prompt = body["handoff_prompt"]
            if not isinstance(prompt, str) or len(prompt) > 8_000:
                raise InvalidRequestError(
                    "handoff_prompt must be text up to 8000 characters."
                )
            server.research_chat_handoff_prompt = prompt.strip()
        # ── Provider-Wechsel ──
        if "provider" in body:
            provider = body["provider"]
            if not isinstance(provider, str) or provider not in {
                "ollama",
                "local-fallback",
            }:
                raise InvalidRequestError(
                    "provider must be 'ollama' or 'local-fallback'."
                )
            if provider == "local-fallback" and server.research_chat_fallback_backend:
                server.research_chat_backend = chat_backend_from_text_backend(
                    server.research_chat_fallback_backend.generate_text
                )
                server.research_chat_settings["provider"] = "local-fallback"
                server.research_chat_settings["model"] = "local-fallback"
                server.research_chat_settings["vision_enabled"] = False
                server.research_chat_settings["tools_enabled"] = False
                print("🔄 Chat provider switched to: local-fallback")
            elif provider == "ollama" and server.research_chat_ollama_backend:
                server.research_chat_backend = chat_backend_from_text_backend(
                    server.research_chat_ollama_backend.generate_text
                )
                server.research_chat_settings["provider"] = "ollama"
                server.research_chat_settings["model"] = (
                    server.research_chat_ollama_backend.model
                )
                print("🔄 Chat provider switched to: ollama")
        for key in ("vision_enabled", "tools_enabled"):
            if key in body:
                value = body[key]
                if not isinstance(value, bool):
                    raise InvalidRequestError(f"{key} must be boolean.")
                setattr(server, f"research_chat_{key}", value)
                server.research_chat_settings[key] = value
        for key in ("model", "endpoint"):
            if key in body:
                value = body[key]
                if not isinstance(value, str) or not value.strip() or len(value) > 500:
                    raise InvalidRequestError(f"{key} must be a non-empty string.")
                if server.research_chat_ollama_backend is not None:
                    setattr(server.research_chat_ollama_backend, key, value.strip())
                server.research_chat_settings[key] = value.strip()
        for key, minimum, maximum in (
            ("temperature", 0.0, 2.0),
            ("top_p", 0.0, 1.0),
        ):
            if key in body:
                value = body[key]
                if (
                    not isinstance(value, (int, float))
                    or not minimum <= float(value) <= maximum
                ):
                    raise InvalidRequestError(f"{key} is outside its allowed range.")
                if server.research_chat_ollama_backend is not None:
                    setattr(server.research_chat_ollama_backend, key, float(value))
                server.research_chat_settings[key] = float(value)
        if "max_tokens" in body:
            value = body["max_tokens"]
            if not isinstance(value, int) or not 128 <= value <= 16_384:
                raise InvalidRequestError("max_tokens must be between 128 and 16384.")
            if server.research_chat_ollama_backend is not None:
                server.research_chat_ollama_backend.max_tokens = value
            server.research_chat_settings["max_tokens"] = value
        if "max_context_chars" in body:
            value = body["max_context_chars"]
            if not isinstance(value, int) or not 4_000 <= value <= 120_000:
                raise InvalidRequestError(
                    "max_context_chars must be between 4000 and 120000."
                )
            server.research_chat_context_chars = value
            server.research_chat_settings["max_context_chars"] = value
        server.research_chat_settings["system_prompt"] = (
            server.research_chat_system_prompt
        )
        server.research_chat_settings["handoff_prompt"] = (
            server.research_chat_handoff_prompt
        )
        self._send_json(server.research_chat_settings)

    def _research_chat_oauth_start(self) -> None:
        """Start Microsoft Entra PKCE authorization without exposing client secrets."""
        client_id = os.environ.get("BRAIN5D_MICROSOFT_CLIENT_ID", "").strip()
        tenant = os.environ.get("BRAIN5D_MICROSOFT_TENANT", "common").strip()
        redirect_uri = os.environ.get(
            "BRAIN5D_MICROSOFT_REDIRECT_URI",
            "http://127.0.0.1:8767/api/research/chat/oauth/callback",
        ).strip()
        if not client_id:
            self._send_json(
                {
                    "ok": False,
                    "error": "BRAIN5D_MICROSOFT_CLIENT_ID is not configured.",
                },
                HTTPStatus.NOT_IMPLEMENTED,
            )
            return
        state = secrets.token_urlsafe(32)
        self.dashboard_server.research_chat_oauth_state = state
        params = {
            "client_id": client_id,
            "response_type": "code",
            "redirect_uri": redirect_uri,
            "response_mode": "query",
            "scope": "openid profile offline_access",
            "state": state,
        }
        authorize = f"https://login.microsoftonline.com/{quote(tenant)}/oauth2/v2.0/authorize?{urlencode(params)}"
        self._send_json(
            {"ok": True, "authorize_url": authorize, "provider": "microsoft-copilot"}
        )

    def _research_chat_oauth_callback(self, query: dict[str, list[str]]) -> None:
        """Validate the OAuth callback state; token exchange remains server-side configuration."""
        state = query.get("state", [""])[0]
        code = query.get("code", [""])[0]
        if not state or not secrets.compare_digest(
            state, self.dashboard_server.research_chat_oauth_state or ""
        ):
            self._send_json(
                {"ok": False, "error": "Invalid OAuth state."}, HTTPStatus.BAD_REQUEST
            )
            return
        if not code:
            self._send_json(
                {
                    "ok": False,
                    "error": query.get(
                        "error_description", ["Authorization was denied."]
                    )[0],
                },
                HTTPStatus.BAD_REQUEST,
            )
            return
        self.dashboard_server.research_chat_oauth_token = code
        self.dashboard_server.research_chat_oauth_state = None
        self._send_json(
            {
                "ok": True,
                "message": "Authorization code received. Configure the server-side token exchange before enabling Copilot chat.",
            },
            HTTPStatus.OK,
        )

    def _research_chat_health(self) -> None:
        """Probe the configured provider. Falls back to local-fallback if Ollama is down."""
        ollama = self.dashboard_server.research_chat_ollama_backend
        fallback = self.dashboard_server.research_chat_fallback_backend
        # Prüfe Ollama zuerst
        if ollama is not None:
            tags_endpoint = ollama.endpoint.rsplit("/api/", 1)[0] + "/api/tags"
            try:
                with urlopen(
                    tags_endpoint, timeout=3
                ) as response:  # nosec B310: configured local provider endpoint
                    ok = 200 <= response.status < 300
                if ok:
                    self._send_json({"ok": True, "provider": ollama.name})
                    return
            except OSError:
                pass
        # Fallback: LocalFallback ist immer verfügbar
        if fallback is not None:
            self._send_json(
                {
                    "ok": True,
                    "provider": fallback.name,
                    "fallback": True,
                    "message": "Ollama nicht erreichbar — lokales Fallback-Modell aktiv.",
                }
            )
            return
        # Kein Provider
        self._send_json(
            {
                "ok": False,
                "provider": "unconfigured",
                "error": "No provider configured.",
            },
            HTTPStatus.SERVICE_UNAVAILABLE,
        )

    def _research_chat_providers(self) -> None:
        """Return configured provider choices and locally available Ollama models."""
        backend = self.dashboard_server.research_chat_ollama_backend
        fallback = self.dashboard_server.research_chat_fallback_backend
        models: list[str] = []
        if backend is not None:
            tags_endpoint = backend.endpoint.rsplit("/api/", 1)[0] + "/api/tags"
            try:
                with urlopen(
                    tags_endpoint, timeout=3
                ) as response:  # nosec B310: configured local provider endpoint
                    payload = cast(
                        dict[str, Any], json.loads(response.read().decode("utf-8"))
                    )
                raw_models = payload.get("models", [])
                if isinstance(raw_models, list):
                    for raw_model in cast(list[object], raw_models):
                        if isinstance(raw_model, dict):
                            model = cast(dict[str, object], raw_model)
                            model_name = model.get("name")
                            if isinstance(model_name, str):
                                models.append(model_name)
            except (OSError, ValueError, TypeError):
                pass
        self._send_json(
            cast(
                dict[str, JSONValue],
                {
                    "providers": [
                        {
                            "id": "ollama",
                            "label": "Ollama",
                            "available": backend is not None,
                            "capabilities": ["chat", "vision", "tools"],
                        },
                        {
                            "id": "local-fallback",
                            "label": "Lokales Fallback",
                            "available": fallback is not None,
                            "capabilities": ["chat"],
                            "reason": "Eingebautes Mini-Modell, kein Netzwerk nötig.",
                        },
                        {
                            "id": "microsoft-copilot",
                            "label": "Microsoft Copilot",
                            "available": bool(
                                self.dashboard_server.research_chat_oauth_token
                            ),
                            "reason": "Requires Microsoft Entra OAuth and an approved Copilot API endpoint.",
                        },
                    ],
                    "models": cast(list[JSONValue], models),
                },
            )
        )

    def _search_web(self, query: str) -> str:
        """Read a small set of structured public search results."""
        request = Request(
            "https://api.duckduckgo.com/?q=" + quote(query) + "&format=json&no_html=1",
            headers={"User-Agent": "MHRN Research Assistant/1.0"},
        )
        with urlopen(request, timeout=10) as response:  # nosec B310: fixed HTTPS host
            payload = cast(
                dict[str, Any], json.loads(response.read(256_000).decode("utf-8"))
            )
        results: list[str] = []
        abstract = payload.get("AbstractText")
        abstract_url = payload.get("AbstractURL")
        if isinstance(abstract, str) and abstract and isinstance(abstract_url, str):
            results.append(f"- {abstract} ({abstract_url})")
        for topic in payload.get("RelatedTopics", []):
            if not isinstance(topic, dict):
                continue
            topic_data = cast(dict[str, object], topic)
            text = topic_data.get("Text")
            url = topic_data.get("FirstURL")
            if isinstance(text, str) and isinstance(url, str):
                results.append(f"- {text} ({url})")
            if len(results) >= 5:
                break
        return "\n".join(results) or "No structured web results were returned."

    def _write_ai_review(self, path: str, body: dict[str, object]) -> None:
        source = self._require_research_source()
        prefix = "/api/research/ai-reports/"
        report_ref = unquote(path[len(prefix) : -len("/review")])
        parts = report_ref.split("/", 1)
        if len(parts) != 2:
            raise InvalidRequestError("AI report review path is invalid.")
        review = dict(body)
        review.pop("report_id", None)
        review_path = write_human_review(source.root(), parts[0], parts[1], review)
        self._send_json(
            {
                "ok": True,
                "path": str(review_path.relative_to(source.root())).replace("\\", "/"),
            },
            HTTPStatus.CREATED,
        )

    def _serve_research_experiments(self) -> None:
        source = self.dashboard_server.research_source
        if source is None:
            self._send_json(
                {"experiments": []},
                HTTPStatus.OK,
            )
            return
        self._send_json(
            {"experiments": cast(list[JSONValue], source.list_experiments())}
        )

    def _serve_experiment_evaluation(self, path: str) -> None:
        prefix = "/api/research/experiments/"
        experiment_id = unquote(path[len(prefix) : -len("/evaluation")]).strip("/")
        try:
            source = self._require_research_source()
            self._send_json(
                cast(
                    Mapping[str, JSONValue],
                    read_experiment_evaluation(source.root(), experiment_id),
                )
            )
        except ExperimentEvaluationError as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)

    def _write_experiment_evaluation(self, body: dict[str, Any]) -> None:
        source = self._require_research_source()
        try:
            result = write_experiment_evaluation(source.root(), body)
        except ExperimentEvaluationError as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
            return
        self._send_json(
            cast(Mapping[str, JSONValue], result),
            HTTPStatus.CREATED,
        )

    def _write_artifact_review(self, body: dict[str, Any]) -> None:
        source = self._require_research_source()
        artifact_path = body.get("artifact_path")
        if not isinstance(artifact_path, str):
            raise InvalidRequestError("artifact_path is required")
        review_path = write_artifact_review(source.root(), artifact_path, body)
        self._send_json(
            {
                "ok": True,
                "path": str(review_path.relative_to(source.root())).replace("\\", "/"),
            },
            HTTPStatus.CREATED,
        )

    def _serve_research_file(self, path: str) -> None:
        source = self._require_research_source()
        prefix = "/api/research-files/"
        if not path.startswith(prefix):
            self._send_api_not_found(path)
            return

        file_path = unquote(path[len(prefix) :])
        if not file_path:
            raise InvalidRequestError("Research document path must not be empty.")

        try:
            content = source.read_content(file_path)
        except FileNotFoundError:
            self._send_json(
                {"error": f"Research document not found: {file_path}"},
                HTTPStatus.NOT_FOUND,
            )
            return
        except ValueError as exc:
            self._send_json(
                {"error": str(exc)},
                HTTPStatus.BAD_REQUEST,
            )
            return

        self._send_json(
            {
                "path": file_path,
                "content": content,
                "size_bytes": len(content.encode("utf-8")),
            }
        )

    # ========================================================================
    # Unified File Manager (Research + Docs)
    # ========================================================================

    def _serve_files_tree(self, query: dict[str, list[str]]) -> None:
        """Serve the unified file tree (research + docs)."""
        self._send_json(
            {
                "tree": [],
                "source": "unified",
            }
        )

    def _serve_files_search(self, query: dict[str, list[str]]) -> None:
        """Serve unified file search results."""
        self._send_json(
            {
                "results": [],
                "total": 0,
                "source": "unified",
            }
        )

    def _serve_files_statistics(self) -> None:
        """Serve unified file statistics."""
        self._send_json(
            {
                "total_files": 0,
                "total_size_bytes": 0,
                "source": "unified",
            }
        )

    def _serve_file_content(self, path: str, query: dict[str, list[str]]) -> None:
        """Serve content of a unified file."""
        self._send_json(
            {
                "path": path,
                "content": "",
                "size_bytes": 0,
            }
        )

    # ========================================================================
    # Operator Workbench Helpers
    # ========================================================================

    def _send_components(self) -> None:
        """Serve all component statuses."""
        snapshot = self.dashboard_server.dashboard_state.snapshot()
        components = snapshot.components or {}
        self._send_json(
            {
                "components": {k: v.to_json() for k, v in components.items()},
                "count": len(components),
            }
        )

    def _send_component(self, name: str) -> None:
        """Serve a single component status."""
        snapshot = self.dashboard_server.dashboard_state.snapshot()
        components = snapshot.components or {}
        component = components.get(name)
        if component is None:
            self._send_json(
                {"error": f"Component '{name}' not found"},
                HTTPStatus.NOT_FOUND,
            )
            return
        self._send_json(component.to_json())

    def _send_parameters(self) -> None:
        """Serve all parameter schemas."""
        snapshot = self.dashboard_server.dashboard_state.snapshot()
        parameters = snapshot.parameters or {}
        self._send_json(
            {
                "parameters": {k: v.to_json() for k, v in parameters.items()},
                "count": len(parameters),
            }
        )

    def _send_parameter(self, name: str) -> None:
        """Serve a single parameter schema."""
        snapshot = self.dashboard_server.dashboard_state.snapshot()
        parameters = snapshot.parameters or {}
        # Support both raw name and URL-encoded dotted names
        decoded = unquote(name)
        parameter = parameters.get(decoded) or parameters.get(name)
        if parameter is None:
            self._send_json(
                {"error": f"Parameter '{decoded}' not found"},
                HTTPStatus.NOT_FOUND,
            )
            return
        self._send_json(parameter.to_json())

    def _send_health(self) -> None:
        """Serve the aggregated health snapshot."""
        snapshot = self.dashboard_server.dashboard_state.snapshot()
        self._send_json(snapshot.health.to_json())

    def _send_experiment_mode(self) -> None:
        """Serve the current experiment mode and active session."""
        snapshot = self.dashboard_server.dashboard_state.snapshot()
        self._send_json(snapshot.experiment_state.to_json())

    def _send_experiment_sessions(self) -> None:
        """Serve the full experiment session history."""
        snapshot = self.dashboard_server.dashboard_state.snapshot()
        sessions = snapshot.experiment_state.sessions
        self._send_json(
            {
                "sessions": [s.to_json() for s in sessions],
                "count": len(sessions),
            }
        )

    def _send_experiment_workflow_catalog(self) -> None:
        """Serve valid registry links for a new controlled experiment."""
        source = self._require_research_source()
        service = ExperimentWorkflowService(source.root())
        self._send_json(service.catalog())

    def _run_experiment_batch(self, body: dict[str, object]) -> None:
        source = self._require_research_source()
        result = ExperimentWorkflowService(
            source.root(),
            self.dashboard_server.research_ai_backend,
            self.dashboard_server.experiment_resources,
        ).run_batch(body)
        self._send_json(cast(dict[str, JSONValue], {"ok": True, **result}))

    def _serve_archived_experiments(self) -> None:
        source = self._require_research_source()
        service = ExperimentArchiveService(source.root())
        self._send_json({"experiments": cast(list[JSONValue], service.list_archived())})

    def _serve_experiment_series(self) -> None:
        source = self._require_research_source()
        archive_service = ExperimentArchiveService(source.root())
        service = ExperimentOrganizerService(source.root())
        self._send_json(
            {
                "series": cast(
                    list[JSONValue],
                    service.list_series(
                        archive_service.archived_series_ids(),
                        archive_service.archived_ids(),
                        archive_service.fully_archived_series_ids(),
                    ),
                )
            }
        )

    def _serve_analysis_jobs(self) -> None:
        source = self._require_research_source()
        self._send_json(
            {"jobs": cast(list[JSONValue], list_embedding_jobs(source.root().parent))}
        )

    def _run_analysis_job(self, body: dict[str, object]) -> None:
        bridge = self._require_bridge()
        network = getattr(bridge.controller, "network", None)
        if network is None:
            raise BridgeNotConfiguredError(
                "Live network is not available for analysis."
            )
        method = body.get("method")
        if not isinstance(method, str):
            raise InvalidRequestError("method is required")
        source = self._require_research_source()
        repo_root = source.root().parent

        def integer_option(name: str, default: int) -> int:
            value = body.get(name, default)
            if isinstance(value, bool) or not isinstance(value, int):
                raise InvalidRequestError(f"{name} must be an integer")
            return value

        def float_option(name: str, default: float) -> float:
            value = body.get(name, default)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise InvalidRequestError(f"{name} must be numeric")
            return float(value)

        try:
            job = run_embedding_job(
                repo_root,
                network,
                method=method,
                random_state=integer_option("random_state", 42),
                max_points=integer_option("max_points", 500),
                perplexity=float_option("perplexity", 30.0),
                n_neighbors=integer_option("n_neighbors", 15),
                n_clusters=integer_option("n_clusters", 5),
            )
        except (EmbeddingJobError, ValueError, TypeError) as exc:
            raise InvalidRequestError(str(exc)) from exc
        self._send_json(cast(dict[str, JSONValue], {"ok": True, "job": job}))

    def _archive_experiment(self, body: dict[str, object]) -> None:
        source = self._require_research_source()
        experiment_id = body.get("experiment_id")
        series_id = body.get("series_id")
        action = str(body.get("action") or "archive")
        if isinstance(series_id, str) and series_id:
            target_id = series_id
        elif isinstance(experiment_id, str) and experiment_id:
            target_id = experiment_id
        else:
            raise InvalidRequestError("experiment_id or series_id is required")
        service = ExperimentArchiveService(source.root())
        try:
            if isinstance(series_id, str) and series_id:
                result = (
                    service.restore_series(target_id)
                    if action == "restore_series"
                    else service.archive_series(
                        target_id, str(body.get("reason") or "")
                    )
                )
            else:
                result = (
                    service.restore_experiment(target_id)
                    if action == "restore"
                    else service.archive_experiment(
                        target_id, str(body.get("reason") or "")
                    )
                )
        except ExperimentArchiveError as exc:
            raise InvalidRequestError(str(exc)) from exc
        self._send_json(cast(dict[str, JSONValue], {"ok": True, **result}))

    def _run_experiment_workflow(self, body: dict[str, object]) -> None:
        """Run bounded controller ticks and publish reproducible artifacts."""
        source = self._require_research_source()
        protocol = body.get("protocol")
        if (
            protocol
            in {
                "science_suite_v1",
                "science_all_v1",
                "science_time_v1",
                "science_5d_v1",
            }
            or protocol in OPERATIONAL_RUNNERS
        ):
            runtime_result = ExperimentWorkflowService(
                source.root(),
                self.dashboard_server.research_ai_backend,
                self.dashboard_server.experiment_resources,
            ).run_science(body)
            self._send_json(cast(dict[str, JSONValue], {"ok": True, **runtime_result}))
            return
        if protocol == "stdp_pair_timing_v1":
            from src.research.stdp_pair_experiment import execute_stdp_pair_experiment

            experiment_id_value = body.get("experiment_id")
            if isinstance(experiment_id_value, str) and experiment_id_value.strip():
                experiment_id = experiment_id_value.strip()
            else:
                next_experiment_id = (
                    ExperimentWorkflowService(source.root())
                    .catalog()
                    .get("next_experiment_id")
                )
                if (
                    not isinstance(next_experiment_id, str)
                    or not next_experiment_id.strip()
                ):
                    raise InvalidRequestError(
                        "No generated experiment ID is available."
                    )
                experiment_id = next_experiment_id.strip()
            protocol_result = execute_stdp_pair_experiment(
                experiment_id=experiment_id, research_root=source.root()
            )
            self._send_json(cast(dict[str, JSONValue], {"ok": True, **protocol_result}))
            return
        if protocol not in {None, "runtime_ticks_v1"}:
            raise InvalidRequestError(f"Unknown experiment protocol: {protocol!r}")
        bridge = self._require_bridge()
        step = getattr(bridge.controller, "step", None)
        if not callable(step):
            raise BridgeNotConfiguredError(
                "Runtime controller does not support step()."
            )

        state = self.dashboard_server.dashboard_state

        def metrics() -> dict[str, int]:
            snapshot = state.snapshot().system
            return {
                "tick": snapshot.tick,
                "neurons": snapshot.neurons,
                "synapses": snapshot.synapses,
            }

        runtime_result = ExperimentWorkflowService(
            source.root(), resource_monitor=self.dashboard_server.experiment_resources
        ).run(
            body,
            step,
            metrics(),
            metrics,
        )
        runtime_result["ai_report"] = self._append_ai_report(
            cast(str, runtime_result["experiment_id"])
        )
        runtime_result["summary"] = write_experiment_summary(
            source.root(),
            cast(str, runtime_result["experiment_id"]),
            cast(dict[str, object], runtime_result["ai_report"]),
        )
        self._send_json(cast(dict[str, JSONValue], {"ok": True, **runtime_result}))

    def _append_ai_report(self, experiment_id: str) -> dict[str, JSONValue]:
        """Append an AIRR interpretation after a completed experiment.

        AIRR generation is post-hoc and therefore cannot influence the run. A
        missing or failing AI backend is reported without changing run status.
        """
        backend = self.dashboard_server.research_ai_backend
        if backend is None:
            return {"status": "unavailable", "reason": "AI backend not configured"}
        try:
            report = AIRRPipeline(self._require_research_source().root()).analyze(
                experiment_id, backend
            )
        except Exception as exc:
            return {
                "status": "failed",
                "error": type(exc).__name__,
                "message": str(exc),
            }
        return {
            "status": "generated",
            "report_id": report.report_id,
            "json": f"experiments/{experiment_id}/reports/{report.report_id}.json",
            "markdown": f"experiments/{experiment_id}/reports/{report.report_id}.md",
            "human_review": "PENDING",
            "scientific_evidence": False,
        }

    def _set_experiment_mode(
        self,
        body: dict[str, object],
    ) -> None:
        """Set the current experiment mode."""
        mode = self._string_field(body, "mode")
        if mode not in {"operator", "experiment", "debug"}:
            self._send_json(
                {"error": f"Invalid experiment mode: {mode!r}"},
                HTTPStatus.BAD_REQUEST,
            )
            return

        state = self.dashboard_server.dashboard_state
        state.set_experiment_mode(mode)

        self._send_json(
            {
                "ok": True,
                "message": f"Experiment mode set to '{mode}'",
                "mode": mode,
            }
        )

    def _start_experiment_session(
        self,
        body: dict[str, object],
    ) -> None:
        """Start a new experiment or debug session."""
        mode = self._string_field(body, "mode")
        if mode not in {"operator", "experiment", "debug"}:
            self._send_json(
                {"error": f"Invalid experiment mode: {mode!r}"},
                HTTPStatus.BAD_REQUEST,
            )
            return

        session_id = self._string_field(body, "session_id")
        hypothesis = str(body.get("hypothesis", ""))
        note = str(body.get("note", ""))

        state = self.dashboard_server.dashboard_state
        snapshot = state.snapshot()
        start_tick = snapshot.system.tick

        # Capture a lightweight config snapshot from current parameters.
        config_snapshot: dict[str, JSONValue] = {}
        for name, param in (snapshot.parameters or {}).items():
            config_snapshot[name] = param.value

        now = datetime.datetime.now(tz=datetime.timezone.utc).isoformat()
        notes: tuple[str, ...] = ()
        if note:
            notes = (f"[{now}] {note}",)

        session = ExperimentSession(
            session_id=session_id,
            mode=mode,
            hypothesis=hypothesis,
            notes=notes,
            start_tick=start_tick,
            start_time=now,
            config_snapshot=config_snapshot,
            active=True,
        )
        state.start_experiment_session(session)

        self._send_json(
            {
                "ok": True,
                "message": f"Started {mode} session '{session_id}'",
                "session": session.to_json(),
            }
        )

    def _stop_experiment_session(
        self,
        body: dict[str, object],
    ) -> None:
        """Stop the active experiment/debug session."""
        state = self.dashboard_server.dashboard_state
        snapshot = state.snapshot()
        end_tick = int(cast(Any, body.get("end_tick", snapshot.system.tick)))
        state.stop_experiment_session(end_tick=end_tick)

        self._send_json(
            {
                "ok": True,
                "message": "Experiment session stopped",
                "end_tick": end_tick,
            }
        )

    def _add_experiment_note(
        self,
        body: dict[str, object],
    ) -> None:
        """Add a note to the active experiment session."""
        note = body.get("note")
        if note is None or str(note).strip() == "":
            self._send_json(
                {"error": "Missing or empty 'note' field"},
                HTTPStatus.BAD_REQUEST,
            )
            return

        state = self.dashboard_server.dashboard_state
        state.add_experiment_note(str(note).strip())

        self._send_json(
            {
                "ok": True,
                "message": "Note added to active session",
            }
        )

    def _send_pending_parameters(self) -> None:
        """Serve all pending parameter changes."""
        snapshot = self.dashboard_server.dashboard_state.snapshot()
        pending = snapshot.pending_changes or {}
        self._send_json(
            {
                "pending": {k: v.to_json() for k, v in pending.items()},
                "count": len(pending),
                "history": [r.to_json() for r in snapshot.change_history],
            }
        )

    def _set_pending_parameter(
        self,
        name: str,
        body: dict[str, object],
    ) -> None:
        """Record a proposed value for a parameter without applying it."""
        state = self.dashboard_server.dashboard_state
        snapshot = state.snapshot()
        parameter = (snapshot.parameters or {}).get(name)
        if parameter is None:
            self._send_json(
                {"error": f"Parameter '{name}' not found"},
                HTTPStatus.NOT_FOUND,
            )
            return

        proposed = body.get("value")
        if proposed is None:
            self._send_json(
                {"error": "Missing 'value' field"},
                HTTPStatus.BAD_REQUEST,
            )
            return

        # Coerce numeric strings back to numbers when the schema expects it.
        coerced = self._coerce_parameter_value(parameter, proposed)

        change = PendingParameterChange(
            name=name,
            current_value=parameter.value,
            proposed_value=coerced,
            default_value=parameter.default,
            timestamp=datetime.datetime.now(tz=datetime.timezone.utc).isoformat(),
            requires_restart=parameter.requires_restart,
            scientific_sensitive=parameter.scientific_sensitive,
        )
        state.set_pending_change(change)

        self._send_json(
            {
                "ok": True,
                "message": f"Pending change recorded for '{name}'",
                "pending": change.to_json(),
            }
        )

    def _apply_pending_parameters(
        self,
        body: dict[str, object],
        save_profile: bool = False,
    ) -> None:
        """Apply selected or all pending parameter changes.

        Args:
            body: Request body. May contain ``names`` to apply a subset.
            save_profile: Whether this application should also persist a profile.
        """
        state = self.dashboard_server.dashboard_state
        snapshot = state.snapshot()
        pending = dict(snapshot.pending_changes or {})

        requested_names = body.get("names")
        if requested_names is None:
            names = list(pending.keys())
        elif isinstance(requested_names, list):
            names = [str(n) for n in cast(list[object], requested_names)]
        else:
            self._send_json(
                {"error": "'names' must be a list or omitted"},
                HTTPStatus.BAD_REQUEST,
            )
            return

        if not names:
            self._send_json(
                {
                    "ok": True,
                    "message": "No pending changes to apply",
                    "applied": [],
                }
            )
            return

        applied: list[str] = []
        failed: list[str] = []
        now = datetime.datetime.now(tz=datetime.timezone.utc).isoformat()

        for name in names:
            change = pending.pop(name, None)
            if change is None:
                failed.append(name)
                continue

            parameter = (snapshot.parameters or {}).get(name)
            if parameter is None:
                failed.append(name)
                continue

            old_value = parameter.value
            new_parameter = ParameterSchema(
                name=parameter.name,
                value=change.proposed_value,
                default=parameter.default,
                min=parameter.min,
                max=parameter.max,
                unit=parameter.unit,
                description=parameter.description,
                source="operator" if not save_profile else "profile",
                runtime_mutable=parameter.runtime_mutable,
                requires_restart=parameter.requires_restart,
                scientific_sensitive=parameter.scientific_sensitive,
            )
            state.update_parameter(new_parameter)

            record = ParameterChangeRecord(
                name=name,
                action="applied",
                old_value=old_value,
                new_value=change.proposed_value,
                timestamp=now,
                saved_profile=save_profile,
            )
            state.append_change_history(record)
            applied.append(name)

        state.update(pending_changes=pending)

        self._send_json(
            cast(
                dict[str, Any],
                {
                    "ok": True,
                    "message": f"Applied {len(applied)} parameter(s)",
                    "applied": applied,
                    "failed": failed,
                    "saved_profile": save_profile,
                },
            )
        )

    def _cancel_pending_parameters(
        self,
        body: dict[str, object],
    ) -> None:
        """Cancel selected or all pending parameter changes."""
        state = self.dashboard_server.dashboard_state
        snapshot = state.snapshot()
        pending = dict(snapshot.pending_changes or {})

        requested_names = body.get("names")
        if requested_names is None:
            names = list(pending.keys())
        elif isinstance(requested_names, list):
            names = [str(n) for n in cast(list[object], requested_names)]
        else:
            self._send_json(
                {"error": "'names' must be a list or omitted"},
                HTTPStatus.BAD_REQUEST,
            )
            return

        now = datetime.datetime.now(tz=datetime.timezone.utc).isoformat()
        cancelled: list[str] = []

        for name in names:
            change = pending.pop(name, None)
            if change is not None:
                record = ParameterChangeRecord(
                    name=name,
                    action="cancelled",
                    old_value=change.current_value,
                    new_value=None,
                    timestamp=now,
                    saved_profile=False,
                )
                state.append_change_history(record)
                cancelled.append(name)

        state.update(pending_changes=pending)

        self._send_json(
            cast(
                dict[str, Any],
                {
                    "ok": True,
                    "message": f"Cancelled {len(cancelled)} pending change(s)",
                    "cancelled": cancelled,
                },
            )
        )

    def _coerce_parameter_value(
        self,
        parameter: ParameterSchema,
        value: object,
    ) -> JSONScalar | list[JSONValue] | dict[str, JSONValue]:
        """Coerce a proposed value towards the parameter's expected type."""
        if isinstance(value, (list, dict)):
            return cast("JSONScalar | list[JSONValue] | dict[str, JSONValue]", value)

        current = parameter.value
        if isinstance(current, bool):
            if isinstance(value, str):
                return value.lower() in {"true", "1", "yes", "on"}
            return bool(value)
        if isinstance(current, (int, float)):
            try:
                if isinstance(current, int):
                    return int(cast("Any", value))
                return float(cast("Any", value))
            except (TypeError, ValueError):
                return cast(
                    "JSONScalar | list[JSONValue] | dict[str, JSONValue]", value
                )
        if isinstance(current, str):
            return str(value)
        return cast("JSONScalar | list[JSONValue] | dict[str, JSONValue]", value)

    # ========================================================================
    # Static / SPA
    # ========================================================================

    def _serve_static(
        self,
        request_path: str,
    ) -> None:
        """Serve dashboard assets or the SPA entry point.

        This method must never be called for ``/api/...`` requests.
        """

        if request_path.startswith("/api/"):
            self._send_api_not_found(request_path)
            return

        if request_path == "/review":
            self.send_response(HTTPStatus.MOVED_PERMANENTLY)
            self.send_header("Location", "/review/")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return

        if request_path in {"", "/"}:
            relative = "index.html"
        elif request_path == "/review/":
            relative = "review/index.html"
        else:
            relative = request_path.lstrip("/")

        if ".." in relative or relative.startswith("/"):
            self._send_static_not_found()
            return

        static_root = _STATIC_ROOT.resolve()
        candidate = (_STATIC_ROOT / relative).resolve()

        try:
            candidate.relative_to(static_root)

        except ValueError:
            self._send_static_not_found()
            return

        # SPA fallback is allowed only outside /api.
        if not candidate.is_file():
            candidate = (_STATIC_ROOT / "index.html").resolve()

        if candidate.suffix.lower() not in _ALLOWED_STATIC_EXTENSIONS:
            self._send_static_not_found()
            return

        try:
            content = candidate.read_bytes()

        except OSError:
            self._send_static_not_found()
            return

        self.send_response(HTTPStatus.OK)

        self.send_header(
            "Content-Type",
            _media_type(candidate.suffix),
        )

        self.send_header(
            "Content-Length",
            str(len(content)),
        )

        self.send_header(
            "Cache-Control",
            "no-cache",
        )

        self.end_headers()

        self.wfile.write(content)

    def _send_static_not_found(self) -> None:
        """Return a minimal non-API 404 response."""
        content = b"404 Not Found"

        self.send_response(HTTPStatus.NOT_FOUND)

        self.send_header(
            "Content-Type",
            "text/plain; charset=utf-8",
        )

        self.send_header(
            "Content-Length",
            str(len(content)),
        )

        self.end_headers()

        self.wfile.write(content)

    # ========================================================================
    # JSON response helpers
    # ========================================================================

    def _read_json_body(self, max_size: int = _MAX_BODY_SIZE) -> dict[str, Any]:
        """Read and parse a JSON request body."""
        content_length = self.headers.get("Content-Length")
        if content_length is None:
            raise ValueError("Missing Content-Length header")

        length = int(content_length)
        if length > max_size:
            raise ValueError(f"Request body too large: {length} bytes")

        raw = self.rfile.read(length)
        if len(raw) != length:
            raise ValueError("Incomplete request body")

        return cast(dict[str, Any], json.loads(raw.decode("utf-8")))

    def _send_json(
        self,
        payload: Mapping[str, JSONValue],
        status: HTTPStatus = HTTPStatus.OK,
    ) -> None:
        """Serialize and send a JSON HTTP response."""

        try:
            encoded = json.dumps(
                payload,
                ensure_ascii=False,
                separators=(",", ":"),
            ).encode("utf-8")

        except (TypeError, ValueError) as exc:
            status = HTTPStatus.INTERNAL_SERVER_ERROR

            encoded = json.dumps(
                {"error": (f"JSON serialization error: {exc}")},
                ensure_ascii=False,
                separators=(",", ":"),
            ).encode("utf-8")

        try:
            self.send_response(status)

            self.send_header(
                "Content-Type",
                "application/json; charset=utf-8",
            )

            self.send_header(
                "Cache-Control",
                "no-store, no-cache, must-revalidate",
            )

            self.send_header(
                "Content-Length",
                str(len(encoded)),
            )

            self.end_headers()

            self.wfile.write(encoded)
        except (
            BrokenPipeError,
            ConnectionResetError,
            ConnectionAbortedError,
        ):
            pass

    def _send_bytes(self, payload: bytes, content_type: str, filename: str) -> None:
        """Send a bounded binary export without routing it through JSON."""
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def _send_api_not_found(
        self,
        path: str,
    ) -> None:
        """Return a JSON 404 for unknown API routes."""
        self._send_json(
            {"error": (f"Unknown API endpoint: {path}")},
            HTTPStatus.NOT_FOUND,
        )

    def _send_command_result(
        self,
        result: StructuralCommandResult,
    ) -> None:
        """Serialize a structural command result."""

        status = HTTPStatus.OK if result.ok else HTTPStatus.CONFLICT

        self._send_json(
            {
                "ok": result.ok,
                "message": result.message,
            },
            status,
        )

    # ========================================================================
    # Request parsing
    # ========================================================================

    def _discard_rejected_model_lab_body(self) -> None:
        """Drain only a bounded rejected POST body before closing its socket.

        Windows can abort an otherwise delivered 403/404/413 when unread
        request bytes are present. This does not parse content or authorize
        an operation. Unbounded/ambiguous framing is never drained, and a
        short deadline prevents a client from holding the rejection open.
        """
        self.close_connection = True
        lengths = self.headers.get_all("Content-Length") or []
        if len(lengths) != 1 or self.headers.get("Transfer-Encoding") is not None:
            return
        try:
            length = int(lengths[0])
        except ValueError:
            return
        if not 0 < length <= _MAX_BODY_SIZE:
            return
        previous = self.connection.gettimeout()
        budget = 0.5 if previous is None else min(previous, 0.5)
        deadline = time.monotonic() + budget
        remaining = length
        try:
            while remaining:
                left = deadline - time.monotonic()
                if left <= 0:
                    break
                self.connection.settimeout(left)
                # read1 performs at most one underlying read, unlike read(n).
                chunk = self.rfile.read1(remaining)
                if not chunk:
                    break
                remaining -= len(chunk)
        except OSError:
            # Never grant authorization if a rejecting client stalls or disconnects.
            pass
        finally:
            self.connection.settimeout(previous)

    def _read_json_object(
        self,
    ) -> dict[str, object]:
        """Read one bounded JSON object from the request body."""

        content_type = self.headers.get_content_type()

        if content_type != "application/json":
            raise UnsupportedMediaTypeError("Content-Type must be application/json.")

        length_header = self.headers.get("Content-Length")

        if length_header is None:
            raise InvalidRequestError("Content-Length header is required.")

        try:
            length = int(length_header)

        except ValueError as exc:
            raise InvalidRequestError("Invalid Content-Length header.") from exc

        if length < 0:
            raise InvalidRequestError("Content-Length cannot be negative.")

        if length > _MAX_BODY_SIZE:
            raise RequestBodyTooLargeError(
                f"Request body too large " f"(max {_MAX_BODY_SIZE} bytes)."
            )

        if length == 0:
            return {}

        raw_bytes = self.rfile.read(length)

        try:
            raw_text = raw_bytes.decode("utf-8")

        except UnicodeDecodeError as exc:
            raise InvalidRequestError("Request body must be UTF-8.") from exc

        try:
            decoded: Any = json.loads(raw_text)

        except json.JSONDecodeError as exc:
            raise InvalidRequestError(f"Invalid JSON: {exc.msg}") from exc

        if not isinstance(decoded, dict):
            raise InvalidRequestError("JSON body must be an object.")

        decoded_dict = cast("dict[str, object]", decoded)
        return {k: cast("JSONValue", v) for k, v in decoded_dict.items()}

    # ========================================================================
    # Exception handling
    # ========================================================================

    def _handle_exception(
        self,
        exc: Exception,
    ) -> None:
        """Translate request exceptions into JSON responses."""

        # Client disconnect – socket is dead, do not attempt any write.
        if isinstance(
            exc,
            (
                BrokenPipeError,
                ConnectionResetError,
                ConnectionAbortedError,
            ),
        ):
            return

        if isinstance(
            exc,
            BridgeNotConfiguredError,
        ):
            self._send_json(
                {
                    "error": str(exc),
                },
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        if isinstance(exc, ProfileNotFoundError):
            self._send_json({"error": str(exc)}, HTTPStatus.NOT_FOUND)
            return

        if isinstance(exc, ProfileCompatibilityError):
            self._send_json({"error": str(exc)}, HTTPStatus.CONFLICT)
            return

        if isinstance(exc, ProfileError):
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
            return

        if isinstance(
            exc,
            RequestBodyTooLargeError,
        ):
            self._send_json(
                {
                    "error": str(exc),
                },
                HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
            )
            return

        if isinstance(
            exc,
            UnsupportedMediaTypeError,
        ):
            self._send_json(
                {
                    "error": str(exc),
                },
                HTTPStatus.UNSUPPORTED_MEDIA_TYPE,
            )
            return

        if isinstance(
            exc,
            GatewayGuardError,
        ):
            self._send_json(
                {
                    "error": str(exc),
                },
                HTTPStatus.BAD_REQUEST,
            )
            return

        if isinstance(
            exc,
            (
                InvalidRequestError,
                TypeError,
                ValueError,
                json.JSONDecodeError,
            ),
        ):
            self._send_json(
                {
                    "error": str(exc),
                },
                HTTPStatus.BAD_REQUEST,
            )
            return

        if isinstance(
            exc,
            FileNotFoundError,
        ):
            self._send_json(
                {
                    "error": str(exc),
                },
                HTTPStatus.NOT_FOUND,
            )
            return

        if isinstance(exc, PlaygroundRateLimitError):
            self._send_json(
                {"error": str(exc)},
                HTTPStatus.TOO_MANY_REQUESTS,
            )
            return

        if isinstance(exc, PlaygroundBusyError):
            self._send_json(
                {"error": str(exc)},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        if isinstance(
            exc,
            RuntimeError,
        ):
            self._send_json(
                {
                    "error": str(exc),
                },
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        if isinstance(exc, TimeoutError):
            self._send_json(
                {
                    "error": "The provider did not respond in time. Check that Ollama is running and the model is loaded.",
                },
                HTTPStatus.GATEWAY_TIMEOUT,
            )
            return

        self._send_json(
            {"error": (f"Internal server error: " f"{type(exc).__name__}: {exc}")},
            HTTPStatus.INTERNAL_SERVER_ERROR,
        )

    # ========================================================================
    # Field validation
    # ========================================================================

    @staticmethod
    def _string_field(
        body: dict[str, object],
        name: str,
    ) -> str:
        value = body.get(name)

        if not isinstance(value, str) or not value.strip():
            raise TypeError(f"'{name}' must be a non-empty string.")

        return value.strip()

    @staticmethod
    def _bool_field(
        body: dict[str, object],
        name: str,
    ) -> bool:
        value = body.get(name)

        if not isinstance(value, bool):
            raise TypeError(f"'{name}' must be boolean.")

        return value

    @staticmethod
    def _int_field(
        body: dict[str, object],
        name: str,
        *,
        minimum: int,
        maximum: int,
    ) -> int:
        value = body.get(name)

        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"'{name}' must be an integer.")

        if not minimum <= value <= maximum:
            raise ValueError(f"'{name}' must be in " f"[{minimum}, {maximum}].")

        return value

    @classmethod
    def _query_int(
        cls,
        query: dict[str, list[str]],
        name: str,
        *,
        default: int,
        maximum: int,
    ) -> int:
        raw = query.get(
            name,
            [str(default)],
        )[0]

        try:
            value = int(raw)

        except ValueError:
            raise ValueError(f"Query parameter '{name}' " f"must be an integer.")

        return cls._int_field(
            {
                name: value,
            },
            name,
            minimum=1,
            maximum=maximum,
        )

    @staticmethod
    def _optional_query_int(
        query: dict[str, list[str]],
        name: str,
    ) -> int | None:
        """Return an optional integer query parameter, or None if absent."""
        raw_list = query.get(name)
        if not raw_list or not raw_list[0]:
            return None
        try:
            return int(raw_list[0])
        except ValueError:
            raise ValueError(f"Query parameter '{name}' must be an integer.")

    @staticmethod
    def _optional_query_float(
        query: dict[str, list[str]],
        name: str,
    ) -> float | None:
        """Return an optional float query parameter, or None if absent."""
        raw_list = query.get(name)
        if not raw_list or not raw_list[0]:
            return None
        try:
            return float(raw_list[0])
        except ValueError:
            raise ValueError(f"Query parameter '{name}' must be a number.")

    @staticmethod
    def _query_offset(
        query: dict[str, list[str]],
        name: str,
        *,
        default: int,
        maximum: int,
    ) -> int:
        """Return a non-negative integer offset query parameter."""
        raw = query.get(name, [str(default)])[0]
        try:
            value = int(raw)
        except ValueError:
            raise ValueError(f"Query parameter '{name}' must be an integer.")
        if value < 0:
            raise ValueError(f"Query parameter '{name}' must be >= 0.")
        if value > maximum:
            raise ValueError(f"Query parameter '{name}' exceeds maximum {maximum}.")
        return value


# ============================================================================
# MIME types
# ============================================================================


def _media_type(
    suffix: str,
) -> str:
    """Return MIME type for one supported dashboard asset."""

    return {
        ".html": "text/html; charset=utf-8",
        ".json": "application/json; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".js": "text/javascript; charset=utf-8",
        ".svg": "image/svg+xml",
        ".ico": "image/x-icon",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".gif": "image/gif",
        ".webp": "image/webp",
    }.get(
        suffix.lower(),
        "application/octet-stream",
    )


# ============================================================================
# Signal handling
# ============================================================================


def _serve_until_interrupt(server: DashboardServer) -> None:
    """Exit the listener on SIGINT/SIGTERM without waiting on its own thread.

    ``BaseServer.shutdown()`` waits for ``serve_forever()`` to finish and
    must be invoked from a different thread. Python invokes signal handlers
    on the main thread, which is also our serving thread. Unwind the serving
    loop instead; its finally block and the caller's context manager close
    the listener, and the integrated runtime's finally block stops its
    controller and continues the normal artifact finalization path.
    """
    previous_handlers = {
        signum: signal.getsignal(signum) for signum in (signal.SIGINT, signal.SIGTERM)
    }
    interrupted = False

    def signal_handler(signum: int, frame: object) -> None:
        del signum
        del frame
        nonlocal interrupted
        # Repeated signals while unwinding must not interrupt cleanup again.
        if not interrupted:
            interrupted = True
            raise KeyboardInterrupt

    try:
        for signum in previous_handlers:
            signal.signal(signum, signal_handler)
        server.serve_forever(poll_interval=0.25)
    except KeyboardInterrupt:
        print("\nDashboard stopped.")
    finally:
        for signum, previous in previous_handlers.items():
            signal.signal(signum, previous)


# ============================================================================
# Server composition
# ============================================================================


def serve_dashboard(
    host: str,
    port: int,
    state: DashboardStateStore | None = None,
    snapshot_path: Path | None = None,
    structural_bridge: OperatorBridge | None = None,
    docs_root: Path | None = None,
    research_root: Path | None = None,
    chat_settings: Mapping[str, Any] | None = None,
    experience: Any | None = None,
    config_path: Path | None = None,
) -> None:
    """Run the local MHRN operator dashboard until interrupted."""

    store = state if state is not None else DashboardStateStore()

    # ------------------------------------------------------------------------
    # Snapshot / heatmap source
    # ------------------------------------------------------------------------

    heatmaps: SnapshotHeatmapSource | None = None

    if snapshot_path is not None and snapshot_path.exists():
        try:
            heatmaps = create_heatmap_source(snapshot_path)

        except FileNotFoundError:
            print(f"⚠️ Snapshot not found: " f"{snapshot_path}")

    # If no real heatmap source, do NOT create a demo source.
    # Synthetic demo data must never be presented as real network state.
    # The dashboard will show "NO REAL SNAPSHOT AVAILABLE" instead.
    if heatmaps is None:
        print("⚠️ No .b5d snapshot available — heatmap projection disabled")

    # ------------------------------------------------------------------------
    # Documentation source
    # ------------------------------------------------------------------------

    docs_source: DocumentationSource | None = None

    effective_docs_root = docs_root if docs_root is not None else _DEFAULT_DOCS_ROOT

    if effective_docs_root.exists():
        try:
            docs_source = create_docs_source(effective_docs_root)

        except Exception as exc:
            print("⚠️ Documentation source could not " f"be initialized: {exc}")

    # ------------------------------------------------------------------------
    # Research source (B5D-SEF)
    # ------------------------------------------------------------------------

    effective_research_root = (
        research_root if research_root is not None else _DEFAULT_RESEARCH_ROOT
    )

    research_source: ResearchSource | None = None
    if effective_research_root.exists():
        try:
            research_source = create_research_source(effective_research_root)
        except Exception as exc:
            print("⚠️ Research source could not " f"be initialized: {exc}")

    chat_backend: ChatBackend | None = None
    configured_chat = chat_settings or {}
    chat_model = os.environ.get(
        "BRAIN5D_CHAT_MODEL", str(configured_chat.get("model", ""))
    ).strip()
    context_chars = int(
        os.environ.get(
            "BRAIN5D_CHAT_CONTEXT_CHARS",
            str(configured_chat.get("max_context_chars", 24_000)),
        )
    )
    web_search_enabled = os.environ.get(
        "BRAIN5D_CHAT_WEB_SEARCH",
        str(configured_chat.get("web_search_enabled", False)),
    ).lower() in {"1", "true", "yes", "on"}
    system_prompt = os.environ.get(
        "BRAIN5D_CHAT_SYSTEM_PROMPT", str(configured_chat.get("system_prompt", ""))
    ).strip()
    top_p = float(
        os.environ.get("BRAIN5D_CHAT_TOP_P", str(configured_chat.get("top_p", 0.9)))
    )
    max_tokens = int(
        os.environ.get(
            "BRAIN5D_CHAT_MAX_TOKENS", str(configured_chat.get("max_tokens", 2048))
        )
    )
    handoff_prompt = os.environ.get(
        "BRAIN5D_CHAT_HANDOFF_PROMPT", str(configured_chat.get("handoff_prompt", ""))
    ).strip()
    vision_enabled = os.environ.get(
        "BRAIN5D_CHAT_VISION", str(configured_chat.get("vision_enabled", False))
    ).lower() in {"1", "true", "yes", "on"}
    tools_enabled = os.environ.get(
        "BRAIN5D_CHAT_TOOLS", str(configured_chat.get("tools_enabled", False))
    ).lower() in {"1", "true", "yes", "on"}
    # ── Ollama Backend (primär) ──
    ollama_backend: OllamaBackend | None = None
    ollama_fallback_backend: OllamaBackend | None = None
    ollama_available = False
    resolved_chat_settings: dict[str, JSONValue] = {}
    if chat_model:
        chat_endpoint = os.environ.get(
            "BRAIN5D_CHAT_ENDPOINT",
            str(configured_chat.get("endpoint", "http://127.0.0.1:11434/api/generate")),
        ).strip()
        if not chat_endpoint.startswith(("http://", "https://")):
            raise ValueError("BRAIN5D_CHAT_ENDPOINT must use http:// or https://")
        temperature = float(
            os.environ.get(
                "BRAIN5D_CHAT_TEMPERATURE",
                str(configured_chat.get("temperature", 0.0)),
            )
        )
        # Kleines Fallback-Modell für schnelle Antworten (z. B. gemma3:1b)
        fallback_model = str(configured_chat.get("fallback_model", "gemma3:1b")).strip()
        ollama_backend = OllamaBackend(
            chat_model,
            chat_endpoint,
            temperature,
            top_p,
            max_tokens,
            timeout=120.0,
            retries=1,
            retry_backoff_seconds=1.0,
        )
        # Prüfe ob Ollama tatsächlich erreichbar ist
        try:
            tags_url = chat_endpoint.rsplit("/api/", 1)[0] + "/api/tags"
            with urlopen(  # nosec B310: validated HTTP(S) provider endpoint
                tags_url, timeout=5
            ) as resp:
                ollama_available = 200 <= resp.status < 300
        except Exception:
            ollama_available = False

        if ollama_available:
            chat_backend = chat_backend_from_text_backend(ollama_backend.generate_text)
            # Zweites Ollama-Backend mit kleinem Modell für Fallback
            if fallback_model and fallback_model != chat_model:
                ollama_fallback_backend = OllamaBackend(
                    fallback_model,
                    chat_endpoint,
                    temperature,
                    top_p,
                    min(max_tokens, 512),
                    timeout=60.0,
                )
                print(
                    f"🤖 Ollama fallback model: {fallback_model} "
                    f"(für schnelle Antworten bei Auslastung)"
                )
            # Warmup: Hauptmodell vorladen
            try:
                print(f"🤖 Warming up Ollama model ({chat_model})...")
                warmup_payload = json.dumps(
                    {
                        "model": chat_model,
                        "prompt": "Hello",
                        "stream": False,
                        "options": {"temperature": 0.0, "num_predict": 1},
                    }
                ).encode("utf-8")
                warmup_req = Request(
                    chat_endpoint,
                    data=warmup_payload,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urlopen(  # nosec B310: validated HTTP(S) provider endpoint
                    warmup_req, timeout=180
                ) as warmup_resp:
                    warmup_resp.read()
                print(f"✅ Ollama model {chat_model} warmed up successfully")
            except Exception as warmup_err:
                print(f"⚠️ Ollama warmup failed: {warmup_err}")
            resolved_chat_settings = {
                "provider": "ollama",
                "model": chat_model,
                "fallback_model": fallback_model,
                "endpoint": chat_endpoint,
                "temperature": temperature,
                "top_p": top_p,
                "max_tokens": max_tokens,
                "max_context_chars": context_chars,
                "read_only": True,
                "web_search_enabled": web_search_enabled,
                "system_prompt": system_prompt,
                "handoff_prompt": handoff_prompt,
                "vision_enabled": vision_enabled,
                "tools_enabled": tools_enabled,
            }
            print(f"🤖 Research chat backend: Ollama ({chat_model})")
        else:
            print(
                f"⚠️ Ollama ({chat_model}) nicht erreichbar "
                f"– Fallback wird verwendet"
            )

    # ── Local Fallback Backend (immer verfügbar, letzte Reserve) ──
    local_fallback_backend = create_local_fallback_backend()
    local_fallback_chat_backend = chat_backend_from_text_backend(
        local_fallback_backend.generate_text
    )
    print("🤖 Local fallback backend: immer verfügbar (kein Netzwerk nötig)")

    # ── Aktiven Backend wählen ──
    if not chat_backend and local_fallback_chat_backend:
        chat_backend = local_fallback_chat_backend
        if not resolved_chat_settings:
            resolved_chat_settings = {
                "provider": "local-fallback",
                "model": "local-fallback",
                "endpoint": None,
                "temperature": 0.0,
                "top_p": 0.0,
                "max_tokens": 1024,
                "max_context_chars": context_chars,
                "read_only": True,
                "web_search_enabled": False,
                "vision_enabled": False,
                "tools_enabled": False,
                "system_prompt": system_prompt,
                "handoff_prompt": handoff_prompt,
            }

    # ------------------------------------------------------------------------
    # Server
    # ------------------------------------------------------------------------

    print("🌉 Operator bridge configured: " f"{structural_bridge is not None}")

    with DashboardServer(
        (host, port),
        store,
        heatmaps,
        structural_bridge,
        docs_source,
        research_source,
        gateway_state_path=Path("artifacts/gateway_runtime.json"),
        experience=experience,
    ) as server:
        server.research_chat_backend = chat_backend
        server.research_ai_backend = cast(AnalysisBackend | None, ollama_backend)
        server.research_chat_context_chars = context_chars
        server.research_chat_system_prompt = system_prompt
        server.research_chat_handoff_prompt = handoff_prompt
        server.research_chat_vision_enabled = vision_enabled
        server.research_chat_tools_enabled = tools_enabled
        server.research_chat_config_path = config_path
        server.research_chat_ollama_backend = ollama_backend
        server.research_chat_ollama_fallback_backend = ollama_fallback_backend
        server.research_chat_fallback_backend = local_fallback_backend
        server.research_chat_settings = cast(
            dict[str, JSONValue],
            (
                {
                    **resolved_chat_settings,
                    "web_search_enabled": web_search_enabled,
                }
                if resolved_chat_settings
                else {
                    **configured_chat,
                    "web_search_enabled": web_search_enabled,
                }
            ),
        )
        server.research_chat_web_search_enabled = web_search_enabled
        if structural_bridge is not None:
            print("✅ Operator bridge attached to " "dashboard server")
        else:
            print(
                "⚠️ Dashboard started without an "
                "operator bridge; control APIs are unavailable."
            )

        print(f"✅ Dashboard server ready: bind={host}:{port}")
        print(f"   Local URL: http://127.0.0.1:{port}")
        # This comparison only controls the LAN URL printed below; it does not
        # open a listener or change the user-selected bind address.
        if host in {"0.0.0.0", "::"}:  # nosec B104
            lan_address: str | None = None
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
                    probe.connect(("8.8.8.8", 80))
                    candidate = str(probe.getsockname()[0])
                    if candidate and not candidate.startswith("127."):
                        lan_address = candidate
            except OSError:
                pass
            if lan_address:
                print(f"   LAN URL: http://{lan_address}:{port}")
            else:
                print("   LAN URL: unavailable (no non-loopback IPv4 detected)")
        else:
            print(f"   Access URL: http://{host}:{port}")
        print("   Runtime controls: dashboard API enabled")
        print("   Stop: Ctrl+C")

        _serve_until_interrupt(server)


# ============================================================================
# Standalone CLI
# ============================================================================


def main() -> None:
    """Run a standalone dashboard.

    A standalone dashboard has no MHRN OperatorBridge and therefore
    exposes monitoring/documentation only. Runtime control requires the
    integrated ``src.main`` application path.
    """

    parser = argparse.ArgumentParser(description=("MHRN operator dashboard"))

    parser.add_argument(
        "--host",
        default="127.0.0.1",
    )

    parser.add_argument(
        "--port",
        type=int,
        default=8767,
    )

    parser.add_argument(
        "--snapshot",
        type=Path,
    )

    parser.add_argument(
        "--docs",
        type=Path,
    )

    args = parser.parse_args()

    if not 1 <= args.port <= 65535:
        parser.error("--port must be in the range 1..65535")

    serve_dashboard(
        args.host,
        args.port,
        snapshot_path=args.snapshot,
        docs_root=args.docs,
    )


if __name__ == "__main__":
    main()
