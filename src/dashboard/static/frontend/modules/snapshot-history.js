import { visiblePoll } from "../core/polling-governor.js";
"use strict";
import { apiGet } from "../core/api.js";

let refreshTimer = null;
let selectedSnapshotName = null;

function escapeHtml(s) {
  const div = document.createElement("div");
  div.textContent = s;
  return div.innerHTML;
}

function ensurePanel() {
  let panel = document.getElementById("mhrn-snapshot-history");
  if (panel) return panel;
  const snapshotPanel = document.querySelector('.overview-subpanel[data-subpanel="snapshot"]');
  if (!snapshotPanel) return null;
  panel = document.createElement("section");
  panel.id = "mhrn-snapshot-history";
  panel.className = "mhrn-snapshot-history card";
  panel.innerHTML = `
    <header>
      <div>
        <span class="workspace-kicker">SNAPSHOT-ARCHIV</span>
        <h2>Snapshot-Historie</h2>
        <p>Gespeicherte Snapshots und ihre B5D-Header prüfen. Die Auswahl hier ändert den aktiven Snapshot nicht.</p>
      </div>
      <span id="snapshot-history-count" class="maturity-state pending">lade …</span>
    </header>
    <div class="snapshot-history-toolbar">
      <button type="button" id="snapshot-history-refresh" class="btn-small">🔄 Aktualisieren</button>
      <span id="snapshot-history-status" class="snapshot-history-status">—</span>
    </div>
    <div id="snapshot-history-table-wrap" class="snapshot-history-table-wrap">
      <table class="snapshots-table">
        <thead>
          <tr>
            <th>ID</th>
            <th>Tick</th>
            <th>Erstellt</th>
            <th>Größe</th>
            <th>Aktion</th>
          </tr>
        </thead>
        <tbody id="snapshot-history-body">
          <tr><td colspan="5">Lade Snapshots …</td></tr>
        </tbody>
      </table>
    </div>
    <div id="snapshot-history-detail" class="snapshot-history-detail" hidden>
      <h3>Snapshot-Details</h3>
      <div id="snapshot-history-detail-body"></div>
    </div>`;
  snapshotPanel.append(panel);
  panel.querySelector("#snapshot-history-refresh")?.addEventListener("click", () => refresh());
  return panel;
}

function renderSnapshots(data) {
  const el = document.getElementById("snapshot-history-body");
  const count = document.getElementById("snapshot-history-count");
  const status = document.getElementById("snapshot-history-status");
  if (!el) return;
  const snapshots = Array.isArray(data) ? data : (data?.snapshots || []);
  if (!snapshots.length) {
    el.innerHTML = '<tr><td colspan="5">Keine Snapshots vorhanden.</td></tr>';
    if (count) count.textContent = "0";
    if (status) status.textContent = "Keine Snapshots";
    return;
  }
  if (count) count.textContent = `${snapshots.length} Snapshot(s)`;
  if (status) status.textContent = `${snapshots.length} Einträge`;
  el.innerHTML = snapshots.map((s) => {
    const id = s.name ?? s.id ?? s.snapshot_id ?? null;
    const tick = s.tick ?? "—";
    const created = s.created_at || s.date || "—";
    const size = Number.isSafeInteger(s.size_bytes) && s.size_bytes >= 0 ? `${s.size_bytes.toLocaleString("de-DE")} Bytes` : "—";
    return `<tr>
      <td><code>${escapeHtml(id ?? "Unbekannt")}</code></td>
      <td>${escapeHtml(tick)}</td>
      <td>${escapeHtml(created)}</td>
      <td>${escapeHtml(size)}</td>
      <td><button type="button" class="btn-small" data-snapshot-id="${id === null ? "" : encodeURIComponent(id)}" ${id === null ? "disabled" : ""} title="Snapshot-Metadaten auswählen">Auswählen</button></td>
    </tr>`;
  }).join("");
  // Click handler for selection
  el.querySelectorAll("[data-snapshot-id]").forEach((btn) => {
    btn.addEventListener("click", () => selectSnapshot(decodeURIComponent(btn.dataset.snapshotId), snapshots));
  });
  if (selectedSnapshotName !== null) selectSnapshot(selectedSnapshotName, snapshots);
}

function selectSnapshot(id, allSnapshots) {
  const detail = document.getElementById("snapshot-history-detail");
  const body = document.getElementById("snapshot-history-detail-body");
  const status = document.getElementById("snapshot-history-status");
  if (!detail || !body) return;
  const snapshot = allSnapshots.find((s) => (s.name ?? s.id ?? s.snapshot_id) === id);
  if (!snapshot) {
    selectedSnapshotName = null;
    body.innerHTML = "<p>Snapshot nicht gefunden.</p>";
    detail.hidden = false;
    return;
  }
  selectedSnapshotName = id;
  if (status) status.textContent = `Ausgewählt: ${id}`;
  // Mark selected row
  document.querySelectorAll("#snapshot-history-body tr").forEach((row) => row.classList.remove("selected"));
  const btn = document.querySelector(`[data-snapshot-id="${CSS.escape(encodeURIComponent(id))}"]`);
  if (btn) btn.closest("tr")?.classList.add("selected");
  // Show details
  body.innerHTML = `<dl class="snapshot-detail-grid">
    ${Object.entries(snapshot).map(([k, v]) => {
      const val = v === null || v === undefined ? "nicht verfügbar" : typeof v === "object" ? JSON.stringify(v, null, 2) : String(v);
      return `<dt>${escapeHtml(k)}</dt><dd>${escapeHtml(val)}</dd>`;
    }).join("")}
  </dl>`;
  detail.hidden = false;
}

async function refresh() {
  const panel = ensurePanel();
  if (!panel || panel.hidden) return;
  try {
    const data = await apiGet("/api/snapshots");
    renderSnapshots(data);
  } catch (error) {
    const el = document.getElementById("snapshot-history-body");
    if (el) el.innerHTML = `<tr><td colspan="5">Fehler: ${escapeHtml(error.message)}</td></tr>`;
  }
}

const visibleRefresh = visiblePoll(refresh, "#mhrn-snapshot-history");
export function initSnapshotHistory() {
  ensurePanel();
  visibleRefresh();
  if (refreshTimer) clearInterval(refreshTimer);
  refreshTimer = setInterval(visibleRefresh, 10000);
}
