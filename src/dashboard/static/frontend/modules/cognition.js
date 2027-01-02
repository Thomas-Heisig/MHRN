/** Existing cognition surface: consume summary and prediction endpoints separately. */
import { apiGet, apiPost } from "../core/api.js";
import { displayValue, memorySummary, predictionRows } from "./cognition-contract.js";

let timer = null;
let refreshing = false;
let writing = false;
let controlRevision = 0;
let refreshRequested = false;
const escape = (value) => displayValue(value).replace(/[&<>"']/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[char]));
const row = (name, value) => `<dt>${escape(name)}</dt><dd>${escape(value)}</dd>`;

function ensurePanel() {
  let panel = document.getElementById("mhrn-cognition");
  if (panel) return panel;
  const host = document.getElementById("tab-wesen");
  if (!host) return null;
  panel = document.createElement("section");
  panel.id = "mhrn-cognition";
  panel.className = "mhrn-cognition card";
  panel.innerHTML = `
    <header><h2>Kognition: Ged\u00e4chtnis und Weltmodell</h2><span id="cognition-state-badge" class="maturity-state pending">Unbekannt</span><button type="button" data-refresh>Aktualisieren</button></header>
    <p>Technische Referenzkomponenten. Kein Nachweis neuronalen semantischen Ged\u00e4chtnisses oder eines mehrschrittigen Weltmodells.</p>
    <p data-message role="status" aria-live="polite"></p>
    <div class="cognition-grid">
      <article class="cognition-section"><h4>Zustand</h4><div id="cognition-state-detail" class="cognition-detail" data-state>Wird geladen \u2026</div></article>
      <article class="cognition-section"><h4>Ged\u00e4chtnis</h4><div id="cognition-memory-detail" class="cognition-detail" data-memory>Wird geladen \u2026</div></article>
      <article class="cognition-section"><h4>Weltmodell</h4><div id="cognition-world-model-detail" class="cognition-detail" data-world>Wird geladen \u2026</div></article>
    </div>`;
  const anchor = host.querySelector(":scope > .wesen-subnav") || host.querySelector(":scope > header");
  if (anchor) anchor.insertAdjacentElement("afterend", panel);
  else host.prepend(panel);
  panel.querySelector("[data-refresh]").addEventListener("click", () => refresh(true));
  return panel;
}

function unavailableReason(payload) {
  switch (payload?.reason) {
    case "experience_disabled_by_config": return "Im laufenden Profil deaktiviert (experience.enabled=false). Für einen kontrollierten, getrennten Versuch ein Profil mit aktivierter ExperienceEngine und experience.memory.enabled wählen; kein automatischer Start.";
    case "experience_not_attached": return "ExperienceEngine nicht angebunden. Runtime-Profil und Integrationsstatus prüfen; kein Speicherstand ableitbar.";
    case "memory_disabled_by_config": return "Gedächtnis im laufenden Experience-Profil deaktiviert (experience.memory.enabled=false). Nur in einem getrennten, freigegebenen Profil aktivieren.";
    case "memory_not_attached": return "Gedächtnismodul nicht angebunden. Kein Speicherstand ableitbar.";
    case "memory_read_disabled": return "Vorhersagedaten nicht verfügbar: Lesen von Speicherinhalten deaktiviert.";
    default: return "Datenquelle derzeit nicht abrufbar. Backend-Verbindung prüfen und Aktualisieren wählen.";
  }
}

function renderState(panel, payload) {
  panel.querySelector("#cognition-state-badge").textContent = displayValue(payload.status);
  panel.querySelector("[data-state]").innerHTML = `<dl>${row("Status", payload.status ?? null)}${row("Verf\u00fcgbar", payload.available ?? null)}</dl>${payload.available === false ? `<p>${escape(unavailableReason(payload))}</p>` : ""}`;
}

function renderMemory(panel, payload) {
  const node = panel.querySelector("[data-memory]");
  const memory = memorySummary(payload);
  if (!memory) { node.textContent = unavailableReason(payload); return; }
  node.innerHTML = `<dl>${row("Episoden", memory.episodeCount)}${row("Arbeitsspeicher", memory.workingCount)}${row("Vorhersagedatens\u00e4tze", memory.predictionCount)}${row("Integrit\u00e4tsdigest", memory.integrityDigest?.slice(0, 16))}${row("Quelle", payload.source ?? null)}${row("Run-ID", payload.run_id ?? null)}${row("Letzter Schreib-Tick", payload.last_write_tick ?? null)}${row("Status", payload.status ?? null)}</dl>
    <label><input type="checkbox" id="cognition-read-enabled" data-control="read_enabled" ${memory.readEnabled ? "checked" : ""} ${(memory.readEnabled === null || memory.writeEnabled === null) ? "disabled" : ""}> Episoden lesen</label>
    <label><input type="checkbox" id="cognition-write-enabled" data-control="write_enabled" ${memory.writeEnabled ? "checked" : ""} ${(memory.readEnabled === null || memory.writeEnabled === null) ? "disabled" : ""}> Episoden schreiben</label>
    <p>Speicherschalter steuern nicht das Pr\u00e4diktorlernen.</p>`;
  node.querySelectorAll("[data-control]").forEach((input) => input.addEventListener("change", async () => {
    writing = true;
    controlRevision += 1;
    panel.querySelectorAll("[data-prediction-export]").forEach((button) => { button.disabled = true; });
    node.querySelectorAll("input").forEach((control) => { control.disabled = true; });
    const body = { read_enabled: memory.readEnabled, write_enabled: memory.writeEnabled, [input.dataset.control]: input.checked };
    try {
      await apiPost("/api/cognition/memory/controls", body);
      panel.querySelector("[data-message]").textContent = "Speichereinstellung vom Server best\u00e4tigt.";
    } catch (error) {
      panel.querySelector("[data-message]").textContent = `Nicht gespeichert: ${error.message || error}`;
    } finally {
      writing = false;
      await refresh(true);
    }
  }));
}

function renderWorld(panel, model, predictions) {
  const rows = predictionRows(predictions);
  const header = `<dl>${row("Status", model?.status ?? null)}${row("Modellversion", model?.model?.model_version ?? null)}${row("Bedingung", model?.condition ?? null)}${row("Vorhersagen aktiviert", model?.prediction_enabled ?? null)}${row("Prädiktorlernen aktiviert", model?.learning_enabled ?? null)}</dl>`;
  const boundary = "<p>Feldweise Fehler und Abdeckung; der Legacy-Mittelwert mischt Einheiten und ist keine Genauigkeit. Unsicherheit: nicht kalibrierte St\u00fctzh\u00e4ufigkeit.</p>";
  let content;
  if (rows === null) content = `<p>${escape(unavailableReason(model?.reason ? model : predictions))}</p>`;
  else if (!rows.length) content = "<p>Keine gespeicherten Vorhersagen.</p>";
  else content = `<div class="table-scroll"><table><thead><tr><th>Tick</th><th>Vorhersage</th><th>Beobachtung</th><th>Feldweise Fehler / Abdeckung</th></tr></thead><tbody>${rows.map((item) => `<tr><td>${escape(item.tick)} \u2192 ${escape(item.targetTick)}</td><td>${escape(item.predicted)}</td><td>${escape(item.actual)}</td><td>${escape(item.errorComponents)}</td></tr>`).join("")}</tbody></table></div>`;
  const world = panel.querySelector("[data-world]");
  world.innerHTML = header + boundary + content;
  if (rows !== null && rows.length) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = "Angezeigte Vorhersagen als JSON exportieren (max. 20)";
    button.dataset.predictionExport = "";
    button.addEventListener("click", () => {
      const blob = new Blob([JSON.stringify({ schema_version: 1, scope: "visible_bounded_prediction_records", scientific_evidence: false, predictions: predictions.predictions.slice(-20) }, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = "mhrn-predictions-bounded.json";
      anchor.click();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    });
    world.append(button);
  }
}

async function refresh(force = false) {
  const panel = ensurePanel();
  if (!panel || document.hidden) return;
  if (refreshing || writing) { refreshRequested ||= force; return; }
  if (!force && panel.getClientRects().length === 0) return;
  refreshRequested = false;
  refreshing = true;
  const revision = controlRevision;
  try {
    const results = await Promise.allSettled([
      apiGet("/api/cognition/state"),
      apiGet("/api/cognition/memory"),
      apiGet("/api/cognition/world-model"),
      apiGet("/api/cognition/predictions?limit=20"),
    ]);
    // A poll started before a control write must not restore stale data.
    if (revision !== controlRevision || writing) return;
    const [state, memory, model, predictions] = results;
    if (state.status === "fulfilled") renderState(panel, state.value);
    else {
      panel.querySelector("[data-state]").textContent = "Zustand nicht verfügbar.";
      panel.querySelector("#cognition-state-badge").textContent = "unavailable";
    }
    if (memory.status === "fulfilled" && !writing) renderMemory(panel, memory.value);
    else if (memory.status !== "fulfilled") panel.querySelector("[data-memory]").textContent = unavailableReason(null);
    renderWorld(panel, model.status === "fulfilled" ? model.value : null, predictions.status === "fulfilled" ? predictions.value : null);
  } finally {
    refreshing = false;
    if (refreshRequested) { refreshRequested = false; void refresh(true); }
  }
}

export function initCognition() {
  if (timer !== null) return;
  ensurePanel();
  refresh(true);
  timer = window.setInterval(refresh, 5000);
}
