import { visiblePoll } from "../core/polling-governor.js";
"use strict";
import { apiGet } from "../core/api.js";

let refreshTimer = null;

function ensurePanel() {
  let panel = document.getElementById("mhrn-structural-inspector");
  if (panel) return panel;
  // The existing Structure & Learning route owns this single read-only panel.
  const workspace = document.getElementById("tab-control");
  if (!workspace) return null;
  panel = document.createElement("section");
  panel.id = "mhrn-structural-inspector";
  panel.className = "mhrn-structural-inspector card";
  panel.dataset.mhrnRoute = "control:structural";
  panel.hidden = true;
  panel.innerHTML = `
    <header>
      <div>
        <span class="workspace-kicker">STRUCTURAL HEATMAP · HISTORY · CONFIG</span>
        <h2>Strukturelle Analyse</h2>
        <p>Heatmap der strukturellen Aktivität, Verlaufshistorie und Konfiguration.</p>
      </div>
      <span id="structural-badge" class="maturity-state pending">lade …</span>
    </header>
    <div class="structural-grid">
      <div class="structural-section">
        <h3>Heatmap</h3>
        <label for="structural-heatmap-kind">Ereignistyp</label>
        <select id="structural-heatmap-kind">
          <option value="total_structural_activity">Alle Strukturereignisse</option>
          <option value="neuron_additions">Neuron hinzugefügt</option>
          <option value="neuron_removals">Neuron entfernt</option>
          <option value="synapse_additions">Synapse hinzugefügt</option>
          <option value="synapse_removals">Synapse entfernt</option>
        </select>
        <button type="button" id="structural-refresh">Aktualisieren</button>
        <div id="structural-heatmap" class="structural-heatmap">lade …</div>
      </div>
      <div class="structural-section">
        <h3>Verlaufshistorie</h3>
        <div id="structural-history" class="structural-history">lade …</div>
      </div>
      <div class="structural-section">
        <h3>Konfiguration</h3>
        <div id="structural-config" class="structural-config">lade …</div>
      </div>
    </div>`;
  const anchor = workspace.querySelector(":scope > header");
  if (anchor) anchor.insertAdjacentElement("afterend", panel);
  else workspace.prepend(panel);
  panel.querySelector("#structural-heatmap-kind").addEventListener("change", refresh);
  panel.querySelector("#structural-refresh").addEventListener("click", refresh);
  return panel;
}

function renderHeatmap(data) {
  const el = document.getElementById("structural-heatmap");
  if (!el) return;
  el.replaceChildren();
  if (!data || data.available === false) {
    el.textContent = data?.reason === "structural_subsystem_not_attached"
      ? "Struktur-Subsystem nicht angebunden. Prüfe self_organization.enabled im verwendeten Runtime-Profil; Änderungen nur bewusst und separat übernehmen."
      : "Heatmap nicht verfügbar. Die fünf echten Netzwerkdimensionen und das Strukturjournal müssen angebunden sein.";
    return;
  }
  const matrix = data.values;
  // Backend is X-major: one inner array contains Y values for one X position.
  if (!Array.isArray(matrix) || !matrix.length || matrix.length > 256 ||
      !Array.isArray(matrix[0]) || !matrix[0].length || matrix[0].length > 256 ||
      !matrix.every(column => Array.isArray(column) && column.length === matrix[0].length &&
        column.every(value => Number.isFinite(value) && value >= 0))) {
    el.textContent = "Keine gültige X/Y-Matrix vom Struktur-Backend geliefert.";
    return;
  }
  const width = matrix.length, height = matrix[0].length;
  const maxVal = Number.isFinite(data.max_value) ? data.max_value : Math.max(...matrix.map(col => Math.max(...col)));
  const label = document.createElement("p");
  label.textContent = `X/Y-Projektion · ${width} × ${height} Zellen · Quelle: ${data.source ?? "unbekannt"} · letzte bis zu ${data.window_limit ?? "–"} Journal-Ereignisse · Tick ${data.tick_from ?? "–"} bis ${data.tick_to ?? "–"} · ${data.projected_count ?? "–"} kartiert, ${data.unlocated_count ?? "–"} ohne gültige Koordinate. Synapsen werden einmal am Ausgangsneuron gezählt.`;
  el.append(label);
  if (data.projected_count === 0) {
    const empty = document.createElement("p");
    empty.textContent = data.history_count === 0 ? "Das angebundene Journal enthält noch keine Strukturereignisse. Keine Messung erfunden."
      : data.matching_count === 0 ? "Keine Ereignisse dieses Typs im aktuellen Journalfenster." : "Keine passenden Ereignisse mit gültiger Position im Journalfenster.";
    el.append(empty);
    return;
  }
  const canvas = document.createElement("canvas");
  canvas.width = width; canvas.height = height;
  canvas.style.width = "100%";
  canvas.style.maxWidth = "320px";
  canvas.style.height = "auto";
  canvas.style.imageRendering = "pixelated";
  canvas.setAttribute("role", "img");
  canvas.setAttribute("aria-label", `Strukturereignisse nach X- und Y-Position. ${data.populated_cells ?? "Unbekannt"} belegte Zellen; Wertebereich 0 bis ${maxVal}.`);
  const ctx = canvas.getContext("2d");
  if (!ctx) { el.append("Canvas nicht verfügbar."); return; }
  for (let x = 0; x < width; x++) for (let y = 0; y < height; y++) {
    const value = matrix[x][y];
    ctx.fillStyle = value > 0 ? `rgba(70,150,240,${maxVal > 0 ? Math.max(0.18, value / maxVal) : 0})` : "rgba(128,128,128,0.12)";
    ctx.fillRect(x, y, 1, 1);
  }
  el.append(canvas);
  const legend = document.createElement("div");
  legend.className = "heatmap-legend";
  legend.innerHTML = `<span>0</span><div class="heatmap-gradient"></div><span>${escapeHtml(String(maxVal))} Ereignisse</span>`;
  el.append(legend);
  const cell = document.createElement("p");
  cell.setAttribute("aria-live", "polite");
  cell.textContent = "Zeiger auf eine Zelle richten, um die exakte Anzahl zu sehen.";
  canvas.addEventListener("pointermove", event => {
    const rect = canvas.getBoundingClientRect();
    const x = Math.min(width - 1, Math.max(0, Math.floor((event.clientX - rect.left) / rect.width * width)));
    const y = Math.min(height - 1, Math.max(0, Math.floor((event.clientY - rect.top) / rect.height * height)));
    cell.textContent = `X ${x} / Y ${y}: ${matrix[x][y]} Ereignisse`;
  });
  el.append(cell);
}

function renderHistory(data) {
  const el = document.getElementById("structural-history");
  if (!el) return;
  if (!data || data.available === false) { el.textContent = "Historie nicht verfügbar."; return; }
  const entries = data.history || data.entries || [];
  if (!entries.length) { el.textContent = "Keine Journal-Einträge im gelieferten Fenster."; return; }
  el.innerHTML = `<table class="structural-history-table"><thead><tr><th>Tick</th><th>Ereignis</th><th>Änderung</th></tr></thead><tbody>
    ${entries.slice(0, 20).map(e => `<tr><td>${e.tick ?? "—"}</td><td>${escapeHtml(e.kind || e.event || e.type || "—")}</td><td>${escapeHtml(e.reason || e.change || e.delta || "—")}</td></tr>`).join("")}
  </tbody></table>`;
}

function renderConfig(data) {
  const el = document.getElementById("structural-config");
  if (!el) return;
  if (!data || data.available === false || data.configured === false) {
    el.textContent = "Strukturkonfiguration nicht angebunden. Prüfe das aktive Profil und die Freigabepolitik.";
    const badge = document.getElementById("structural-badge");
    if (badge) badge.textContent = "nicht konfiguriert";
    return;
  }
  const entries = Object.entries(data).filter(([, v]) => v !== null && v !== undefined);
  el.innerHTML = `<dl>${entries.map(([k, v]) => `<dt>${escapeHtml(k)}</dt><dd>${escapeHtml(typeof v === "object" ? JSON.stringify(v) : String(v))}</dd>`).join("")}</dl>`;
  const badge = document.getElementById("structural-badge");
  if (badge) badge.textContent = data.enabled === true ? "konfiguriert · aktiviert" : data.enabled === false ? "konfiguriert · deaktiviert" : "Konfiguration ohne Status";
}

async function refresh() {
  const panel = ensurePanel();
  if (!panel || panel.hidden || panel.closest('.tab-content')?.hidden) return;
  const kind = panel.querySelector("#structural-heatmap-kind").value;
  const [heatmap, history, config] = await Promise.allSettled([
    apiGet(`/api/structural/heatmap?kind=${encodeURIComponent(kind)}`),
    apiGet("/api/structural/history"),
    apiGet("/api/structural/config"),
  ]);
  if (kind === panel.querySelector("#structural-heatmap-kind").value) {
    if (heatmap.status === "fulfilled") renderHeatmap(heatmap.value);
    else document.getElementById("structural-heatmap").textContent = `Heatmap nicht abrufbar: ${heatmap.reason.message}. Runtime- und Strukturverbindung prüfen.`;
  }
  if (history.status === "fulfilled") renderHistory(history.value);
  else document.getElementById("structural-history").textContent = `Fehler: ${history.reason.message}`;
  if (config.status === "fulfilled") renderConfig(config.value);
  else {
    document.getElementById("structural-config").textContent = `Konfiguration nicht abrufbar: ${config.reason.message}`;
    document.getElementById("structural-badge").textContent = "unbekannt";
  }
}

function escapeHtml(s) {
  const div = document.createElement("div");
  div.textContent = s;
  return div.innerHTML;
}
const visibleRefresh = visiblePoll(refresh, "#mhrn-structural-inspector");
export function initStructuralInspector() {
  ensurePanel();
  visibleRefresh();
  if (refreshTimer) clearInterval(refreshTimer);
  refreshTimer = setInterval(visibleRefresh, 5000);
}
