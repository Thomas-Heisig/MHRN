"use strict";
import { apiGet } from "../core/api.js";
import { ciPresentation } from "../core/ci-presentation.js";
import { isPollVisible } from "../core/polling-governor.js";
import { fetchSharedGateStatus } from "../../state-store.js";

let timer = null;
let lastRefreshAt = 0;
let lastPayload = null;
let lastSlowAt = 0;
let slowResults = null;
let refreshing = false;

function runtimeState(status) {
  return status?.status || status?.runtime?.state || status?.runtime?.controller_state || "unknown";
}
function runtimeTick(status) {
  return status?.system?.tick ?? status?.runtime?.tick ?? "unknown";
}
function activeExperiment(mode) {
  const session = mode?.active_session;
  return session?.session_id || session?.experiment_id || "none";
}
function ageLabel() {
  if (!lastRefreshAt) return "—";
  const seconds = Math.max(0, Math.floor((Date.now() - lastRefreshAt) / 1000));
  return seconds > 30 ? `stale ${seconds}s` : `${seconds}s`;
}

/** The footer already exists in the HTML — just query it. */
function getBar() {
  return document.getElementById("mhrn-global-status");
}

function set(bar, key, value, explicitState = null) {
  const target = bar.querySelector(`[data-gs="${key}"]`);
  if (!target) return;
  target.textContent = String(value);
  const normalized = String(value).toLowerCase();
  target.dataset.state = explicitState || (/failed|blocked|error/.test(normalized) ? "failed" : /stale|pending|unknown/.test(normalized) ? "pending" : /passed|running|idle|operator|debug/.test(normalized) ? "ok" : "neutral");
}

export function renderVerificationFooter(bar, gate, observedAt, error = null) {
  const ci = ciPresentation(gate);
  const audited = gate?.local_verification;
  const localOK = audited?.classification === "local_source_bound_qa_not_ci_or_release"
    && audited.status === "local_verified" && audited.current_tree_matches === true;
  const count = (name) => {
    const items = gate?.scientific_gate?.[name]?.items || gate?.[name]?.items;
    return Array.isArray(items) && items.length ? `${items.filter(item => item.status === "passed").length}/${items.length}` : "–";
  };
  const gateState = gate?.scientific_gate?.overall || gate?.overall || "unknown";
  const localGood = localOK && audited.required_nodes_passed === audited.required_nodes_total;
  const format = (number) => Number.isInteger(number) ? number.toLocaleString("de-DE") : "–";
  set(bar, "local", localOK ? `${format(audited.passed)} bestanden` : audited?.status === "stale" ? "veraltet" : "kein Beleg", localGood ? "ok" : "pending");
  const localSegment = bar.querySelector('[data-gs-wrap="local"]');
  if (localSegment) localSegment.title = localOK
    ? `Lokale QA (kein Hosted-CI): ${format(audited.passed)} bestanden, ${format(audited.skipped)} übersprungen; ${format(audited.required_nodes_passed)}/${format(audited.required_nodes_total)} erforderliche Testknoten; lokale A-Kriterien ${format(audited.local_gate_a_criteria_passed)}/${format(audited.local_gate_a_criteria_total)}. Geprüfter Commit ${audited.tested_commit || "–"}; Quellbaum stimmt überein.`
    : `Lokaler Prüfnachweis nicht bestätigt: ${audited?.reason || error || "noch nicht verfügbar"}`;
  set(bar, "ci", ci.sourceStatus === "passed" ? "bestätigt" : ci.sourceStatus === "stale" ? "veraltet" : "offen", ci.sourceStatus === "passed" ? "ok" : "pending");
  const ciSegment = bar.querySelector('[data-gs-wrap="ci"]');
  if (ciSegment) ciSegment.title = `Unabhängige Hosted-CI: ${ci.sourceStatus}; geprüfter SHA ${ci.testedCommit || "–"}; aktueller HEAD ${gate?.source_freeze?.current_commit || "–"}; HEAD-CI ${ci.headStatus}. Lokale Prüfungen sind kein CI-Ersatz.`;
  set(bar, "gate", `A ${count("gate_a")} · B ${count("gate_b")} · C ${count("gate_c")}`, gateState === "passed" ? "ok" : gateState === "failed" || gateState === "blocked" ? "failed" : "pending");
  const gateSegment = bar.querySelector('[data-gs-wrap="gate"]');
  if (gateSegment) gateSegment.title = `Kanonische Gates: ${gateState}; letzte erfolgreiche Abfrage ${observedAt ? new Date(observedAt).toLocaleTimeString("de-DE") : "nicht vorhanden"}. ${error ? `Fehler: ${error}` : "Gate-Status setzt unabhängige CI voraus."}`;
  const release = gate?.release_readiness;
  set(bar, "release", release?.ready === true ? "bereit" : release ? "offen" : "unbekannt", release?.ready === true ? "ok" : "pending");
  const releaseSegment = bar.querySelector('[data-gs-wrap="release"]');
  if (releaseSegment) releaseSegment.title = release?.ready === true ? "Release-Reife bestätigt" : `Keine Release-Freigabe: ${(release?.blockers || []).join("; ") || "Prüfstand unbekannt"}`;
}

async function refresh() {
  const bar = getBar();
  if (!bar || refreshing) return;
  refreshing = true;
  try {
  const fast = Promise.allSettled([apiGet("/api/status"), apiGet("/api/experiment/mode")]);
  // Gate and integration facts change more slowly than runtime ticks. A real
  // fresh probe every 15s, with no synthetic status in between.
  const slow = !slowResults || Date.now() - lastSlowAt >= 15000
    ? Promise.allSettled([apiGet("/api/integration/status")]).then(results => { slowResults = results; lastSlowAt = Date.now(); return results; })
    : Promise.resolve(slowResults);
  // Only the visible Beginner gate summary needs promptly refreshed gate
  // state; every other workspace retains the slow 15s shared receipt cadence.
  const gateProbe = fetchSharedGateStatus(isPollVisible("#mhrn-beginner-status-ci") ? 3000 : 15000);
  const [[statusResult, modeResult], [integrationResult], gateReceipt] = await Promise.all([fast, slow, gateProbe]);
  const status = statusResult.status === "fulfilled" ? statusResult.value : null;
  const integration = integrationResult.status === "fulfilled" ? integrationResult.value : null;
  const gate = gateReceipt.value;
  const mode = modeResult.status === "fulfilled" ? modeResult.value : null;
  if (statusResult.status === "fulfilled") lastRefreshAt = Date.now();
  lastPayload = { status, integration, gate, mode, gateObservedAt: gateReceipt.observedAt,
    failures: [...[statusResult, integrationResult, modeResult].filter((r) => r.status === "rejected").map((r) => String(r.reason?.message || r.reason)), ...(gateReceipt.error ? [gateReceipt.error] : [])] };

  // Update footer status-pill + tick
  const statusEl = document.getElementById("system-status");
  if (statusEl) {
    const state = runtimeState(status);
    statusEl.textContent = state;
    statusEl.dataset.state = /failed|blocked|error/.test(state) ? "failed" : /stale|pending|unknown/.test(state) ? "pending" : /passed|running|idle|operator|debug/.test(state) ? "ok" : "neutral";
  }
  const tickEl = document.getElementById("footer-runtime-tick");
  if (tickEl) tickEl.textContent = runtimeTick(status);

  // Update footer CI / Gate / Age
  renderVerificationFooter(bar, gate, gateReceipt.observedAt, gateReceipt.error);
  set(bar, "age", ageLabel());

  // Update mode badge (top-right)
  const modeBadge = document.getElementById("mhrn-mode-badge");
  if (modeBadge) {
    const mode = modeResult.status === "fulfilled" ? modeResult.value : null;
    const currentMode = mode?.current_mode || "unknown";
    modeBadge.textContent = `✓ ${currentMode}`;
    modeBadge.className = "mhrn-badge";
    modeBadge.classList.add(/operator|debug/.test(currentMode) ? "mhrn-badge-ok" : "mhrn-badge-warn");
  }

  // Workflow progress owns this segment until another workflow clears it.
  // Polling runtime mode must not replace a finished batch with "inactive".
  if (!["true", "completed"].includes(document.body.dataset.experimentWorkflowActive)) {
    const expState = document.getElementById("footer-experiment-state");
    const expId = document.getElementById("footer-experiment-id");
    const expSeg = document.getElementById("footer-experiment");
    const currentMode = mode?.current_mode;
    if (expState) expState.textContent = currentMode || "inactive";
    if (expId) expId.textContent = activeExperiment(mode);
    if (expSeg) expSeg.dataset.active = String(Boolean(currentMode && currentMode !== "operator"));
  }

  window.dispatchEvent(new CustomEvent("mhrn:global-status", { detail: lastPayload }));
  } finally { refreshing = false; }
}

function tickAge() {
  const bar = getBar();
  if (!bar) return;
  set(bar, "age", ageLabel());
}

export function initStatusBar() {
  refresh();
  if (timer) clearInterval(timer);
  timer = setInterval(async () => { tickAge(); await refresh(); }, 3000);
}
export { refresh as refreshStatusBar };
