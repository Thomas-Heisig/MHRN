"use strict";
import { apiGet } from "../core/api.js";
import { openFMFile, openDocumentationFile } from "../../file-viewer.js";

const EMPIRICAL_ANALYSIS = "experiments/EXP-EMP-20260910/ANALYSIS.md";
const EMPIRICAL_ANALYSIS_SHA256 = "f66fb8a262238956ed3a0c42fc2390a2f2811170adff7a91bb4db7eebc93f3a2";
const TODO_DOC = "08-roadmap/TODO.md";
let refreshInFlight = false;

// Only the exact historical analysis underlying these two short statements
// may render them. This is source identity, not a new experiment or review.
async function verifiedHistoricalAnalysis(payload, expectedHash = EMPIRICAL_ANALYSIS_SHA256) {
  if (payload?.path !== EMPIRICAL_ANALYSIS || typeof payload.content !== "string" || !globalThis.crypto?.subtle) return false;
  try {
    const bytes = new TextEncoder().encode(payload.content);
    const digest = new Uint8Array(await globalThis.crypto.subtle.digest("SHA-256", bytes));
    return Array.from(digest, (byte) => byte.toString(16).padStart(2, "0")).join("") === expectedHash;
  } catch {
    return false;
  }
}

function historicalAnalysisMarkup(verified) {
  if (!verified) return {
    baseline: '<p><b data-state="pending">Brian2:</b> keine verifizierte lokale Messung · nicht bewertet.</p>',
    dimensions: '<p><b data-state="pending">2D/3D/4D/5D/6D/8D:</b> keine verifizierte lokale Messung · nicht bewertet.</p>',
  };
  return {
    baseline: '<p><b data-state="failed">Brian2:</b> historischer negativer Konformitätsbefund vom 10.09.2026; keine neue Messung und kein Framework-Ranking.</p><button data-open-research="' + EMPIRICAL_ANALYSIS + '">Historischen Messbericht öffnen</button>',
    dimensions: '<p><b>2D/3D/4D/5D/6D/8D:</b> Die historischen vorab deklarierten 5D-Kontraste vom 10.09.2026 belegen keinen robusten 5D-Vorteil. Negativer/neutraler Befund, kein Nachweis der Gleichwertigkeit und keine neue Messung.</p><button data-open-research="' + EMPIRICAL_ANALYSIS + '">Historische Analyse öffnen</button>',
  };
}

function renderHistoricalAnalysis(panel, verified) {
  const markup = historicalAnalysisMarkup(verified);
  panel.querySelector("#science-baseline-historical").innerHTML = markup.baseline;
  panel.querySelector("#science-dimensions-historical").innerHTML = markup.dimensions;
}

let snapshotA = null;

function ensurePanel() {
  let panel = document.getElementById("mhrn-science-transparency"); if (panel) return panel;
  const workspace = document.getElementById("tab-research"); if (!workspace) return null;
  panel = document.createElement("section"); panel.id = "mhrn-science-transparency"; panel.className = "mhrn-science-transparency card"; panel.dataset.mhrnRoute = "science:observatory"; panel.hidden = true;
  panel.innerHTML = `<header><div><span class="workspace-kicker">SCIENCE TRANSPARENCY</span><h2>Nachweise, Baselines, Provenienz & Diff</h2><p>Unknown, planned, stale und negative Befunde bleiben eigenständige Zustände.</p></div></header>
  <div class="science-transparency-grid">
    <article><h3>DATA / EVID Chronologie</h3><div id="science-chronology">lade …</div></article>
    <article><h3>Baseline Comparator</h3><div id="science-baseline-historical">${historicalAnalysisMarkup(false).baseline}</div><p><b data-state="pending">NEST / Lava:</b> keine task-matched Messung hier bestätigt.</p><button data-open-doc="${TODO_DOC}">Roadmap öffnen</button></article>
    <article><h3>Dimensionsablation</h3><div id="science-dimensions-historical">${historicalAnalysisMarkup(false).dimensions}</div></article>
    <article><h3>Ethics Gate</h3><p id="science-ethics"><b data-state="pending">unknown / human review required</b><br>Eine technische Gate-Ampel wird nicht als institutionelle Ethikfreigabe ausgegeben.</p><button data-open-doc="06-research/CONSCIOUSNESS_AND_WELFARE.md">Welfare Policy öffnen</button></article>
    <article><h3>Provenance Viewer</h3><div id="science-provenance">Noch kein Analysis-Job geladen.</div></article>
    <article><h3>Export Center</h3><div id="science-export">JSON-/CSV-Artefakte erscheinen nach einem Analysis-Job.</div></article>
    <article><h3>Runtime Snapshot Diff</h3><p>Vergleicht zwei bewusst erfasste Live-Samples im Browser; scientific_evidence=false.</p><div class="snapshot-diff-actions"><button data-snapshot="a">Snapshot A</button><button data-snapshot="b">Snapshot B + Diff</button></div><pre id="science-snapshot-diff">Noch kein Vergleich.</pre></article>
  </div>`;
  workspace.append(panel);
  panel.addEventListener("click", handleClick); return panel;
}
async function refresh() {
  const panel = ensurePanel(); if (!panel || panel.hidden || refreshInFlight) return;
  refreshInFlight = true;
  renderHistoricalAnalysis(panel, false);
  try {
  const [experiments, jobs, gate, analysis] = await Promise.allSettled([
    apiGet("/api/research/experiments"), apiGet("/api/research/analysis-jobs"), apiGet("/api/gate/status"),
    apiGet("/api/files/content/" + encodeURIComponent(EMPIRICAL_ANALYSIS) + "?source=research"),
  ]);
  renderHistoricalAnalysis(panel, analysis.status === "fulfilled" && await verifiedHistoricalAnalysis(analysis.value));
  const expPayload = experiments.status === "fulfilled" ? experiments.value : {};
  const expList = expPayload.experiments || expPayload.items || [];
  panel.querySelector("#science-chronology").innerHTML = Array.isArray(expList) && expList.length ? expList.slice(0, 6).map((entry) => `<p><b>${entry.experiment_id || entry.id || "DATA"}</b> · ${entry.status || "unknown"} · ${entry.updated_at || entry.created_at || "date unknown"}</p>`).join("") : `<p>Keine Chronologie über API verfügbar · unknown.</p>`;
  const jobList = jobs.status === "fulfilled" && Array.isArray(jobs.value.jobs) ? jobs.value.jobs : [];
  const job = jobList[0];
  panel.querySelector("#science-provenance").textContent = job ? `${job.job_id} · ${job.method} · tick ${job.input?.network_tick ?? "unknown"} · input ${job.input?.input_digest || "unknown"} · commit ${job.provenance?.git_commit || "unknown"} · source ${job.provenance?.source_tree_digest || "unknown"}` : "Keine persistierten Analysis-Jobs · unknown.";
  const exportRoot = panel.querySelector("#science-export");
  exportRoot.innerHTML = job ? `<button data-open-research="${job.artifacts?.json || ""}">JSON</button> <button data-open-research="${job.artifacts?.csv || ""}">CSV</button><p>scientific_evidence=${job.provenance?.scientific_evidence === true ? "true" : "false"}</p>` : "JSON-/CSV-Artefakte erscheinen nach einem Analysis-Job.";
  const gateText = panel.querySelector("#science-ethics");
  if (gate.status === "fulfilled") gateText.dataset.releaseGate = gate.value.overall || gate.value.status || "unknown";
  } finally { refreshInFlight = false; }
}
async function captureSnapshot() {
  const projection = await apiGet("/api/network/projection?limit=500&mode=activity");
  return { tick: projection.tick ?? projection.network_tick ?? "unknown", points: (projection.points || []).map((p) => ({ id: p.neuron_id, v: p.v ?? null, u: p.u ?? null, activity: p.value ?? null, spikes: p.spike_counter ?? null })) };
}
function diffSnapshots(a, b) {
  const left = new Map(a.points.map((p) => [String(p.id), p])); let changed = 0; let compared = 0;
  for (const point of b.points) { const old = left.get(String(point.id)); if (!old) continue; compared += 1; if (JSON.stringify(old) !== JSON.stringify(point)) changed += 1; }
  return { scientific_evidence: false, snapshot_a_tick: a.tick, snapshot_b_tick: b.tick, compared_neurons: compared, changed_neurons: changed, sample_a: a.points.length, sample_b: b.points.length };
}
async function handleClick(event) {
  const research = event.target.closest("[data-open-research]"); if (research && research.dataset.openResearch) { openFMFile(research.dataset.openResearch); return; }
  const docs = event.target.closest("[data-open-doc]"); if (docs && docs.dataset.openDoc) { openDocumentationFile(docs.dataset.openDoc); return; }
  const snap = event.target.closest("[data-snapshot]"); if (!snap) return;
  const output = document.getElementById("science-snapshot-diff");
  try { const current = await captureSnapshot(); if (snap.dataset.snapshot === "a") { snapshotA = current; output.textContent = `Snapshot A erfasst · tick ${current.tick} · ${current.points.length} Neuronen`; } else if (!snapshotA) output.textContent = "Zuerst Snapshot A erfassen."; else output.textContent = JSON.stringify(diffSnapshots(snapshotA, current), null, 2); } catch (error) { output.textContent = `Diff nicht verfügbar: ${error.message}`; }
}
export function initScienceTransparency() {
  const panel = ensurePanel();
  if (!panel || panel.dataset.scienceObserverBound) return;
  panel.dataset.scienceObserverBound = "true";
  // A route activation, never a polling timer, triggers a finite read-only
  // refresh. Default/hidden state cannot publish historical claims.
  const observer = new MutationObserver(() => { if (!panel.hidden) void refresh(); });
  observer.observe(panel, { attributes: true, attributeFilter: ["hidden"] });
  void refresh();
}
