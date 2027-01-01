"use strict";

// Only known JSON telemetry GETs share this bounded lane. Explicit operations,
// job status/cancel, research runs, files, downloads and other requests bypass it.
const TELEMETRY = new Set([
  "/api/experiment/resources", "/api/status", "/api/health", "/api/components", "/api/parameters", "/api/experiment/mode",
  "/api/gate/status", "/api/integration/status", "/api/structural/errors", "/api/errors",
  "/api/research", "/api/embodiment/state", "/api/embodiment/history", "/api/embodiment/connections",
  "/api/embodiment/pipeline", "/api/embodiment/metrics", "/api/embodiment/gateways", "/api/embodiment/gateway-experiments",
  "/api/runtime/io", "/api/live/io-flow", "/api/live/population", "/api/live/projection", "/api/live/raster",
  "/api/live/histogram", "/api/heatmap", "/api/snapshot-info", "/api/network/summary", "/api/network/projection",
  "/api/structural/live-loop", "/api/config", "/api/state", "/api/releases/current",
]);
const PRIORITY = new Set(["/api/status", "/api/experiment/mode", "/api/health", "/api/errors", "/api/structural/errors"]);
const VISIBLE_POLL = Symbol("mhrn-visible-poll");

export function isPollVisible(target) {
  const node = typeof target === "string" ? document.querySelector(target) : target;
  return Boolean(node && !document.hidden && !node.closest("[hidden], [inert], .is-hidden") && node.getClientRects().length);
}

/** A background-only callback; manual and mutation handlers keep their original code path. */
export function visiblePoll(callback, target) {
  const visible = typeof target === "function" ? target : () => isPollVisible(target);
  let running = false;
  const wrapped = async (...args) => {
    if (running || !visible()) return;
    running = true;
    try { return await callback(...args); }
    finally { running = false; }
  };
  wrapped[VISIBLE_POLL] = visible;
  return wrapped;
}

/** No cached scientific values: share only identical pending safe GETs. */
export function createTelemetryScheduler(nativeFetch, origin, maxActive = 3) {
  let active = 0;
  let backgroundActive = 0;
  let coalesced = 0;
  const pending = new Map();
  const queued = [];
  function eligible(input, init) {
    if (typeof input !== "string" && !(input instanceof URL)) return null;
    if (init && Object.keys(init).some(key => !["method", "cache", "headers", "credentials"].includes(key))) return null;
    if (init?.method && init.method.toUpperCase() !== "GET") return null;
    if (init?.credentials && init.credentials !== "same-origin") return null;
    try {
      const url = new URL(input, origin);
      if (url.origin !== origin || !TELEMETRY.has(url.pathname)) return null;
      const headers = new Headers(init?.headers || {});
      for (const [key, value] of headers) {
        if (key === "accept" && ["application/json", "*/*"].includes(value)) continue;
        if (key === "cache-control" && value === "no-store") continue;
        return null;
      }
      return url;
    } catch { return null; }
  }
  function drain() {
    while (active < maxActive && queued.length) {
      // Essential runtime status ahead of purely supplementary telemetry.
      const priorityIndex = queued.findIndex(entry => PRIORITY.has(entry.url.pathname));
      if (priorityIndex < 0 && backgroundActive >= Math.max(1, maxActive - 1)) return;
      const [entry] = queued.splice(priorityIndex >= 0 ? priorityIndex : 0, 1);
      const background = !PRIORITY.has(entry.url.pathname);
      active += 1;
      if (background) backgroundActive += 1;
      Promise.resolve().then(() => nativeFetch(entry.url.href, { cache: "no-store", headers: { Accept: "application/json" }, credentials: "same-origin" }))
        .then(async response => {
          // Keep the lane occupied until the actual response body arrives; retain
          // the original immutable response so each consumer can read a clone.
          await response.clone().arrayBuffer();
          entry.resolve(response);
        }, entry.reject).catch(entry.reject)
        .finally(() => { pending.delete(entry.url.href); active -= 1; if (background) backgroundActive -= 1; drain(); });
    }
  }
  function fetchTelemetry(input, init) {
    const url = eligible(input, init);
    if (!url) return nativeFetch(input, init);
    let promise = pending.get(url.href);
    if (promise) { coalesced += 1; return promise.then(response => response.clone()); }
    promise = new Promise((resolve, reject) => queued.push({ url, resolve, reject }));
    pending.set(url.href, promise);
    drain();
    return promise.then(response => response.clone());
  }
  return { fetch: fetchTelemetry, stats: () => ({ active, backgroundActive, queued: queued.length, coalesced, pending: pending.size }) };
}

/** Shared intervals, no overlapping callback, immediate visible-route refresh. */
export function installPollingGovernor() {
  if (window.__mhrnPollingGovernorInstalled) return;
  window.__mhrnPollingGovernorInstalled = true;

  const nativeSetInterval = window.setInterval.bind(window);
  const nativeClearInterval = window.clearInterval.bind(window);
  const nativeSetTimeout = window.setTimeout.bind(window);
  const nativeFetch = window.fetch.bind(window);
  const telemetry = createTelemetryScheduler(nativeFetch, window.location.origin);
  window.fetch = telemetry.fetch;
  const buckets = new Map();
  const handles = new Map();
  let nextHandle = 1_000_000_000;

  async function invoke(entry) {
    // A scheduled stagger must not run after clearInterval; async callbacks
    // must finish before another poll starts.
    if (!handles.has(entry.handle) || entry.running) return;
    const predicate = entry.callback[VISIBLE_POLL];
    if (predicate && !predicate()) return;
    entry.running = true;
    try { await entry.callback(...entry.args); }
    catch (error) { console.error("polling callback failed", error); }
    finally { entry.running = false; }
  }

  function tickBucket(bucket) {
    bucket.cycles += 1;
    if (document.hidden && bucket.cycles % 4 !== 0) return;
    const callbacks = [...bucket.callbacks.values()];
    callbacks.forEach((entry, index) => {
      nativeSetTimeout(() => { void invoke(entry); }, index * 25);
    });
  }

  window.setInterval = function governedSetInterval(callback, delay = 0, ...args) {
    if (typeof callback !== "function") return nativeSetInterval(callback, delay, ...args);
    const cadence = Math.max(250, Math.trunc(Number(delay) || 0));
    let bucket = buckets.get(cadence);
    if (!bucket) {
      bucket = { callbacks: new Map(), nativeId: null, cycles: 0 };
      bucket.nativeId = nativeSetInterval(() => tickBucket(bucket), cadence);
      buckets.set(cadence, bucket);
    }
    const handle = nextHandle++;
    bucket.callbacks.set(handle, { handle, callback, args, running: false });
    handles.set(handle, cadence);
    return handle;
  };

  window.clearInterval = function governedClearInterval(handle) {
    const cadence = handles.get(handle);
    if (cadence === undefined) { nativeClearInterval(handle); return; }
    handles.delete(handle);
    const bucket = buckets.get(cadence);
    if (!bucket) return;
    bucket.callbacks.delete(handle);
    if (!bucket.callbacks.size) { nativeClearInterval(bucket.nativeId); buckets.delete(cadence); }
  };

  // The router mounts/reconciles visibility asynchronously after route change.
  // Refresh only registered view-owned callbacks once the new route is visible.
  let routeFrame = false;
  const refreshVisible = () => {
    if (routeFrame || document.hidden) return;
    routeFrame = true;
    requestAnimationFrame(() => requestAnimationFrame(() => {
      routeFrame = false;
      for (const bucket of buckets.values()) for (const entry of bucket.callbacks.values()) {
        if (entry.callback[VISIBLE_POLL]) void invoke(entry);
      }
    }));
  };
  const observeBody = () => {
    if (document.body) new MutationObserver(refreshVisible).observe(document.body, { attributes: true, attributeFilter: ["data-current-area", "data-current-route", "data-current-group"] });
  };
  if (document.body) observeBody(); else document.addEventListener("DOMContentLoaded", observeBody, { once: true });
  document.addEventListener("visibilitychange", refreshVisible);
  window.MHRNPollingGovernor = { stats: () => ({ nativeIntervals: buckets.size, logicalIntervals: handles.size, hidden: document.hidden, telemetry: telemetry.stats() }) };
}
