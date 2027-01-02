/**
 * MHRN Dashboard — Central Frontend State Store
 *
 * Replaces panel-individual fetch calls with a single source of truth.
 * Polls /api/status, /api/components, /api/parameters and /api/health
 * and notifies subscribers.  Domain modules subscribe to this store instead
 * of calling fetch themselves.
 *
 * @version 1.0.0
 * @license MIT
 */

"use strict";

import { pollInterval, readJson } from "./api-client.js";
import { fetchSharedRuntimeStatus, projectRuntime } from "./runtime-status.js";

const POLL_INTERVAL_MS = pollInterval(3000);

// One read-only owner for the source-bound gate receipt shared by both stores.
// A pending request is shared; failures clear the previous receipt instead of
// republishing stale green. A visible Beginner panel may request the short age.
let gateReceipt = null;
let gateAttemptAt = 0;
let gatePending = null;
export function fetchSharedGateStatus(maxAge = 15000) {
  if (gatePending) return gatePending;
  if (gateReceipt && Date.now() - gateAttemptAt < maxAge) return Promise.resolve(gateReceipt);
  gatePending = (async () => {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort("Gate-Abfrage: Zeitlimit"), 8000);
    try {
      const response = await fetch("/api/gate/status", {cache: "no-store", signal: controller.signal});
      if (!response.ok) throw new Error(`Gate HTTP ${response.status}`);
      gateReceipt = {value: await readJson(response), observedAt: Date.now(), error: null};
    } catch (error) {
      gateReceipt = {value: null, observedAt: 0, error: controller.signal.aborted ? "Gate-Abfrage: Zeitlimit" : String(error)};
    } finally {
      clearTimeout(timeout);
      gateAttemptAt = Date.now();
      gatePending = null;
    }
    return gateReceipt;
  })();
  return gatePending;
}


/**
 * Deep-merge two objects (shallow merge for arrays).
 * @param {object} target
 * @param {object} source
 */
function merge(target, source) {
  for (const key of Object.keys(source)) {
    const val = source[key];
    if (val && typeof val === "object" && !Array.isArray(val)) {
      target[key] = merge(target[key] || {}, val);
    } else {
      target[key] = val;
    }
  }
  return target;
}

/**
 * Central dashboard state store.
 */
export class DashboardStateStore {
  constructor() {
    this.state = {
      runtime: {},
      network: {},
      learning: {},
      homeostasis: {},
      structural: {},
      storage: {},
      telemetry: {},
      health: {},
      verification: {},
      gate: {},
      research: {},
      experiment_state: {},
      embodiment: {},
      embodiment_detail: {},
      embodiment_history: {},
      embodiment_connections: {},
      components: {},
      parameters: {},
      pending_changes: {},
      change_history: [],
      system: {},
      structural_errors: { errors: [] },
      status: "unknown",
      version: "unknown",
    };
    this.subscribers = [];
    this.pollTimer = null;
    this.lastError = null;
    this.fetching = false;
    this.lastSupplementalFetch = 0;
    this.lastSupplementalRoute = "";
    this.lastFallbackFetch = 0;
    this.refreshRequested = false;
    this.onRoute = () => { this.lastSupplementalFetch = 0; if (this.fetching) this.refreshRequested = true; else void this._fetch(); };
  }

  /**
   * Subscribe to state changes.
   * @param {(state: object) => void} callback
   * @returns {() => void} unsubscribe function
   */
  subscribe(callback) {
    this.subscribers.push(callback);
    callback(this.state);
    return () => {
      const idx = this.subscribers.indexOf(callback);
      if (idx >= 0) this.subscribers.splice(idx, 1);
    };
  }

  /**
   * Notify all subscribers.
   * @private
   */
  _notify() {
    for (const fn of this.subscribers) {
      try {
        fn(this.state);
      } catch (e) {
        console.error("State subscriber failed:", e);
      }
    }
  }

  /**
   * Update state from a status payload.
   * @param {object} payload
   * @private
   */
  _updateFromStatus(payload) {
    const next = {
      status: projectRuntime(payload).state,
      version: payload.version || this.state.version,
      system: payload.system || {},
      runtime: {
        ...(payload.runtime || {}),
        tick: projectRuntime(payload).tick,
        neurons: payload.system?.neurons ?? this.state.runtime.neurons,
        synapses: payload.system?.synapses ?? this.state.runtime.synapses,
        status: projectRuntime(payload).state,
      },
      network: payload.network || {},
      learning: payload.learning || {},
      homeostasis: payload.homeostasis || {},
      structural: payload.structural || {},
      storage: payload.storage || {},
      telemetry: {
        tick: payload.system?.tick ?? this.state.telemetry.tick,
        core_step_ms: payload.system?.core_step_ms ?? this.state.telemetry.core_step_ms,
      },
      health: payload.health || {},
      verification: payload.verification || {},
      gate: this.state.gate || {},
      gate_observed_at: this.state.gate_observed_at ?? 0,
      research: this.state.research || {},
      experiment_state: payload.experiment_state || this.state.experiment_state || {},
      embodiment: payload.embodiment || {},
      embodiment_detail: this.state.embodiment_detail || {},
      embodiment_history: this.state.embodiment_history || {},
      embodiment_connections: this.state.embodiment_connections || {},
      components: payload.components || this.state.components || {},
      parameters: payload.parameters || this.state.parameters || {},
      pending_changes: payload.pending_changes || {},
      change_history: payload.change_history || [],
    };
    this.state = next;
  }

  /**
   * Fetch fresh state from all backend endpoints.
   * @private
   */
  async _fetch() {
    if (this.fetching) return;
    this.fetching = true;
    try {
      const receipt = await fetchSharedRuntimeStatus();
      if (!receipt.value) { this._updateFromStatus({}); throw new Error(receipt.error || "Status unavailable"); }
      const status = receipt.value;
      this._updateFromStatus(status);
      this.lastError = null;
      // Do not wait for slow research/embodiment supplements to show live status.
      this._notify();
      const area = document.body?.dataset.currentArea || "dashboard";
      const route = document.body?.dataset.currentRoute || "overview";
      const routeKey = `${area}/${route}`;
      const fallbackDue = Date.now() - this.lastFallbackFetch >= 15000 || routeKey !== this.lastSupplementalRoute;

      // Health and components may already be embedded; if not, fetch them.
      if (fallbackDue && (!this.state.health || !this.state.health.problems)) {
        try {
          const healthRes = await fetch("/api/health", { cache: "no-store" });
          if (healthRes.ok) {
            this.state.health = await readJson(healthRes);
          }
        } catch (e) {
          // ignore — status already has best-effort health
        }
      }
      if (fallbackDue && (!this.state.components || Object.keys(this.state.components).length === 0)) {
        try {
          const compRes = await fetch("/api/components", { cache: "no-store" });
          if (compRes.ok) {
            const compData = await readJson(compRes);
            this.state.components = compData.components || {};
          }
        } catch (e) {
          // ignore
        }
      }
      if (fallbackDue && (!this.state.parameters || Object.keys(this.state.parameters).length === 0)) {
        try {
          const paramRes = await fetch("/api/parameters", { cache: "no-store" });
          if (paramRes.ok) {
            const paramData = await readJson(paramRes);
            this.state.parameters = paramData.parameters || {};
          }
        } catch (e) {
          // ignore
        }
      }

      if (fallbackDue) this.lastFallbackFetch = Date.now();
      if (Date.now() - this.lastSupplementalFetch >= 15000 || routeKey !== this.lastSupplementalRoute) {
        // These detail payloads own their corresponding visible workspaces, not
        // the globally visible status strip. Keep the last actually fetched
        // data; refresh immediately when the user enters the relevant route.
        const researchNeeded = ["dashboard", "science", "review", "files", "publication", "release"].includes(area) || (area === "old" && route.startsWith("science-"));
        const embodimentNeeded = area === "wesen" || (area === "old" && (route.startsWith("wesen-") || ["dashboard-organs", "dashboard-memory"].includes(route)));
        const skip = Promise.resolve(null);
        const [gateResult, modeResult, researchResult, embodimentResult, embodimentHistoryResult, connectionResult, pipelineResult] = await Promise.allSettled([
          fetchSharedGateStatus(),
          fetch("/api/experiment/mode", { cache: "no-store" }),
          researchNeeded ? fetch("/api/research", { cache: "no-store" }) : skip,
          embodimentNeeded ? fetch("/api/embodiment/state", { cache: "no-store" }) : skip,
          embodimentNeeded ? fetch("/api/embodiment/history?limit=100", { cache: "no-store" }) : skip,
          embodimentNeeded ? fetch("/api/embodiment/connections", { cache: "no-store" }) : skip,
          embodimentNeeded ? fetch("/api/embodiment/pipeline", { cache: "no-store" }) : skip,
        ]);
        this.state.gate = gateResult.status === "fulfilled" && gateResult.value.value
          ? gateResult.value.value : {};
        this.state.gate_observed_at = gateResult.status === "fulfilled" ? gateResult.value.observedAt : 0;
        if (modeResult.status === "fulfilled" && modeResult.value.ok) {
          const modeData = await readJson(modeResult.value);
          this.state.experiment_state = {
            ...this.state.experiment_state,
            ...modeData,
          };
        }
        if (researchResult.status === "fulfilled" && researchResult.value?.ok) {
          this.state.research = await readJson(researchResult.value);
        }
        if (embodimentResult.status === "fulfilled" && embodimentResult.value?.ok) {
          this.state.embodiment_detail = await readJson(embodimentResult.value);
        }
        if (embodimentHistoryResult.status === "fulfilled" && embodimentHistoryResult.value?.ok) {
          this.state.embodiment_history = await readJson(embodimentHistoryResult.value);
        }
        if (connectionResult.status === "fulfilled" && connectionResult.value?.ok) {
          this.state.embodiment_connections = await readJson(connectionResult.value);
        }
        if (pipelineResult.status === "fulfilled" && pipelineResult.value?.ok) {
          this.state.embodiment_detail = {
            ...this.state.embodiment_detail,
            pipeline: await readJson(pipelineResult.value),
          };
        }
        this.lastSupplementalFetch = Date.now();
        this.lastSupplementalRoute = routeKey;
      }

      // Fetch runtime structural errors for health drawer visibility
      try {
        const errorsRes = await fetch("/api/structural/errors", { cache: "no-store" });
        if (errorsRes.ok) {
          const errorsData = await readJson(errorsRes);
          this.state.structural_errors = { errors: errorsData.errors || [] };
        }
      } catch (e) {
        // ignore — errors endpoint is optional
      }

      this.lastError = null;
      this._notify();
    } catch (error) {
      this.lastError = String(error);
      this._notify();
    } finally {
      this.fetching = false;
      if (this.refreshRequested) { this.refreshRequested = false; void this._fetch(); }
    }
  }

  /**
   * Start polling the backend.
   */
  start() {
    if (this.pollTimer) return;
    this._fetch();
    this.pollTimer = setInterval(() => this._fetch(), POLL_INTERVAL_MS);
    window.addEventListener("mhrn:route", this.onRoute);
  }

  /**
   * Stop polling the backend.
   */
  stop() {
    if (this.pollTimer) {
      clearInterval(this.pollTimer);
      this.pollTimer = null;
      window.removeEventListener("mhrn:route", this.onRoute);
    }
  }

  /**
   * Force an immediate refresh.
   */
  refresh() {
    // A manual refresh must also invalidate the slower supplemental cadence.
    this.lastSupplementalFetch = 0;
    return this._fetch();
  }
}

/**
 * Shared singleton store instance.
 */
export const dashboardStore = new DashboardStateStore();
