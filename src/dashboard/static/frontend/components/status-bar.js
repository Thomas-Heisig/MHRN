"use strict";
import { apiGet } from "../core/api.js";
import { ciPresentation } from "../core/ci-presentation.js";
import { isPollVisible } from "../core/polling-governor.js";
import { fetchSharedGateStatus } from "../../state-store.js";
import { currentRuntimeReceipt, fetchSharedRuntimeStatus, projectRuntime, RUNTIME_FRESH_MS } from "../../runtime-status.js";

let timer = null;
let lastRefreshAt = 0;
let lastPayload = null;
let lastSlowAt = 0;
let slowResults = null;
let refreshing = false;
let gateRefreshing = false;
let lastGateReceipt = null;

// The global snapshot is the sole writer of the header and footer runtime fields.
export function renderRuntimeStatus(receipt, now=Date.now()) {
  const age = receipt?.observedAt ? now-receipt.observedAt : Infinity;
  const stale = Boolean(receipt?.value && age>RUNTIME_FRESH_MS);
  const status = stale ? null : receipt?.value;
  const {state,tick}=projectRuntime(status);
  const info = state==="unknown" ? (stale?"stale":"unknown") : state;
  const source = receipt?.observedAt
    ? `/api/status - received ${new Date(receipt.observedAt).toLocaleTimeString("de-DE")}; published snapshot tick${stale?" (stale)":""}`
    : "/api/status - no current observation";
  for(const id of ["system-status","overview-header-status","overview-system-status","overview-runtime-status","footer-runtime-state-value"]){
    const node=document.getElementById(id);
    if(node){node.textContent=info;node.title=source;node.dataset.state=info==="unknown"||info==="stale"?"pending":/failed|blocked|error|faulted/.test(info)?"failed":/running|idle|stopped|paused/.test(info)?"ok":"neutral";}
  }
  for(const id of ["footer-runtime-tick","overview-header-tick"]){
    const node=document.getElementById(id);
    if(node){node.textContent=tick??"unknown";node.title=source;}
  }
  return status;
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
function gateAgeLabel() {
  if (lastGateReceipt?.error) return "nicht verfügbar";
  const observed = lastGateReceipt?.observedAt;
  if (!observed) return "unbekannt";
  const seconds = Math.max(0, Math.floor((Date.now() - observed) / 1000));
  return seconds > 30 ? `veraltet ${seconds}s` : `${seconds}s`;
}

function renderGateAge(bar) {
  const age = gateAgeLabel();
  set(bar, "gate-age", age, /veraltet|nicht verfügbar|unbekannt/.test(age) ? "pending" : null);
}

function publishStatus() {
  if (!lastPayload) return;
  const receipt = lastGateReceipt;
  window.dispatchEvent(new CustomEvent("mhrn:global-status", { detail: {
    ...lastPayload, gate: receipt?.value ?? null, gateObservedAt: receipt?.observedAt ?? 0,
    failures: [...lastPayload.failures, ...(receipt?.error ? [receipt.error] : [])],
  } }));
}

function refreshVerification(bar) {
  if (gateRefreshing) return;
  gateRefreshing = true;
  const maxAge = isPollVisible("#mhrn-beginner-status-ci") ? 3000 : 15000;
  fetchSharedGateStatus(maxAge).then(receipt => {
    const changed = receipt !== lastGateReceipt;
    lastGateReceipt = receipt;
    renderVerificationFooter(bar, receipt.value, receipt.observedAt, receipt.error);
    renderGateAge(bar);
    if (changed) publishStatus();
  }).catch(error => {
    lastGateReceipt = {value: null, observedAt: 0, error: String(error)};
    renderVerificationFooter(bar, null, 0, lastGateReceipt.error);
    renderGateAge(bar);
    publishStatus();
  }).finally(() => { gateRefreshing = false; });
}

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
  set(bar, "ci", error ? "nicht verfügbar" : ci.sourceStatus === "passed" ? "bestätigt" : ci.sourceStatus === "stale" ? "veraltet" : "offen", ci.sourceStatus === "passed" ? "ok" : "pending");
  const ciSegment = bar.querySelector('[data-gs-wrap="ci"]');
  if (ciSegment) ciSegment.title = `Unabhängige Hosted-CI: ${ci.sourceStatus}; geprüfter SHA ${ci.testedCommit || "–"}; aktueller HEAD ${gate?.source_freeze?.current_commit || "–"}; HEAD-CI ${ci.headStatus}. Lokale Prüfungen sind kein CI-Ersatz.`;
  set(bar, "gate", error ? "nicht verfügbar" : `A ${count("gate_a")} · B ${count("gate_b")} · C ${count("gate_c")}`, gateState === "passed" && !error ? "ok" : gateState === "failed" || gateState === "blocked" ? "failed" : "pending");
  const gateSegment = bar.querySelector('[data-gs-wrap="gate"]');
  if (gateSegment) gateSegment.title = `Kanonische Gates: ${gateState}; letzte erfolgreiche Abfrage ${observedAt ? new Date(observedAt).toLocaleTimeString("de-DE") : "nicht vorhanden"}. ${error ? `Fehler: ${error}` : "Gate-Status setzt unabhängige CI voraus."}`;
  const release = gate?.release_readiness;
  set(bar, "release", release?.ready === true ? "bereit" : release ? "offen" : "unbekannt", release?.ready === true ? "ok" : "pending");
  const releaseSegment = bar.querySelector('[data-gs-wrap="release"]');
  if (releaseSegment) releaseSegment.title = release?.ready === true ? "Release-Reife bestätigt" : `Keine Release-Freigabe: ${(release?.blockers || []).join("; ") || "Prüfstand unbekannt"}`;
}

async function refresh(force=true) {
  const bar = getBar();
  if (!bar || refreshing) return;
  refreshing = true;
  try {
  const runtimeProbe=fetchSharedRuntimeStatus(force?0:1000);
  const fast = Promise.allSettled([apiGet("/api/experiment/mode")]);
  // Gate and integration facts change more slowly than runtime ticks. A real
  // fresh probe every 15s, with no synthetic status in between.
  const slow = !slowResults || Date.now() - lastSlowAt >= 15000
    ? Promise.allSettled([apiGet("/api/integration/status")]).then(results => { slowResults = results; lastSlowAt = Date.now(); return results; })
    : Promise.resolve(slowResults);
  // Verification has its own request/age. A slow gate cannot block runtime ticks.
  refreshVerification(bar);
  const [[modeResult], [integrationResult]] = await Promise.all([fast, slow, runtimeProbe]);
  const current = currentRuntimeReceipt();
  const status = renderRuntimeStatus(current);
  const integration = integrationResult.status === "fulfilled" ? integrationResult.value : null;
  const mode = modeResult.status === "fulfilled" ? modeResult.value : null;
  lastRefreshAt = current.observedAt;
  lastPayload = { status, statusObservedAt:current.observedAt, integration, mode,
    failures: [...[integrationResult,modeResult].filter(r=>r.status==="rejected").map(r=>String(r.reason?.message||r.reason)),...(current.error?[current.error]:[])] };
  // Runtime age and gate age refer to independent successful reads.
  set(bar, "age", ageLabel());
  renderGateAge(bar);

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

  publishStatus();
  } finally { refreshing = false; }
}

function onRuntimeStatus({detail}) {
  const status=renderRuntimeStatus(detail);
  lastRefreshAt=detail.observedAt;
  lastPayload={...(lastPayload||{integration:null,mode:null,failures:[]}),status,statusObservedAt:detail.observedAt};
  const bar=getBar();if(bar)set(bar,"age",ageLabel());
  publishStatus();
}
function tickAge() {
  const current=currentRuntimeReceipt();
  if(current.value && Date.now()-current.observedAt>RUNTIME_FRESH_MS && lastPayload?.status) onRuntimeStatus({detail:current});
  const bar = getBar();
  if (!bar) return;
  set(bar, "age", ageLabel());
  renderGateAge(bar);
}

export function initStatusBar() {
  window.addEventListener("mhrn:runtime-status",onRuntimeStatus);
  window.addEventListener("mhrn:route",()=>{ void fetchSharedRuntimeStatus(0); });
  document.addEventListener("visibilitychange",()=>{if(!document.hidden){tickAge();void fetchSharedRuntimeStatus(0);}});
  onRuntimeStatus({detail:currentRuntimeReceipt()});
  refresh();
  if (timer) clearInterval(timer);
  timer = setInterval(async () => { tickAge(); void fetchSharedRuntimeStatus(); await refresh(false); }, 3000);
}
export { refresh as refreshStatusBar };
