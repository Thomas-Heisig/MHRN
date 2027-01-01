/** Optional navigation and status presentation only; canonical routes keep authority. */
import { ciPresentation } from "./core/ci-presentation.js";
import { createResearchNetworkPanel } from "./research-network-links.js";

const GROUPS = Object.freeze([
  ["overview", "Übersicht", "Overview"],
  ["labor", "Labor", "Lab"],
  ["system", "System", "System"],
  ["research", "Forschung", "Research"],
  ["documentation", "Dokumentation", "Documentation"],
]);
const WORDS = {
  open: ["Arbeitsbereiche", "Workspaces"], close: ["Schließen", "Close"], route: ["Funktionen", "Routes"],
  networks: ["Forschungsnetzwerke & Git", "Research networks & Git"], status: ["Komponentenstatus", "Component status"], all: ["Alle", "All"], favorites: ["Favoriten", "Favorites"],
  recent: ["Zuletzt verwendet", "Recent"], search: ["Funktion oder Route suchen", "Find a function or route"],
  noRoutes: ["Keine passende Route.", "No matching route."], unknown: ["Unbekannt", "Unknown"],
  current: ["Aktuelle Ansicht", "Current view"], favorite: ["Zu Favoriten hinzufügen", "Add to favorites"],
  unfavorite: ["Aus Favoriten entfernen", "Remove from favorites"], local: ["Favoriten und Verlauf bleiben in diesem Browser.", "Favorites and history stay in this browser."],
  statusNote: ["Nur vorhandene Backend-Abrufe. Ein verfügbarer Bestandteil ist nicht automatisch verifiziert oder wissenschaftlich bestätigt.", "Existing backend receipts only. An available component is not automatically verified or scientifically supported."],
  live: ["Laufzeitstatus", "Runtime status"], integration: ["Integrationsprüfung", "Integration check"],
  verification: ["Prüfkriterien A/B/C", "Verification criteria A/B/C"], availability: ["Verfügbarkeit", "Availability"],
  implementation: ["Implementierung (gemeldet)", "Implementation (reported)"], verified: ["Prüfstatus", "Verification status"],
  maturity: ["Reifegrad", "Maturity"], source: ["Quelle / Meldung", "Source / message"], component: ["Komponente", "Component"],
  age: ["Letzter Abruf", "Last observation"], stale: ["Veraltet – erneut beobachten", "Stale — observe again"],
  evidenceBoundary: ["Ein Gate-Reifegrad oder DATA-Verweis ist keine eigenständige wissenschaftliche Evidenzbewertung. EVID und Reviews in Forschung öffnen.", "A gate maturity or DATA reference is not an independent scientific evidence judgment. Open Research for EVID and reviews."],
  ci: ["Quell-CI", "Source CI"], head: ["CI am aktuellen SHA", "CI at current SHA"],
  release: ["Veröffentlichungsreife", "Release readiness"], scientific: ["Wissenschaftliches Gate", "Scientific gate"],
};
const FAVORITES_KEY = "mhrn-quick-favorites-v1";
const RECENT_KEY = "mhrn-quick-recent-v1";
const MAX_RECENT = 12;
const FRESH_MS = 30_000;
const knownMaturity = new Set(["implemented", "integrated", "verified", "evidenced"]);
const lang = () => document.documentElement.lang === "de" ? 0 : 1;
const t = key => WORDS[key]?.[lang()] || key;
const groupLabel = group => GROUPS.find(([id]) => id === group)?.[lang() + 1] || group;
const textValue = value => typeof value === "string" && value.trim() ? value : null;
const printable = value => textValue(value) ?? t("unknown");
const normalize = value => String(value || "").normalize("NFKD").replace(/\p{Diacritic}/gu, "").toLowerCase();
const field = (tag, text, className = "") => {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
};

// Presentation map only. No route is removed; future entries remain searchable.
export function taskGroupFor(entry) {
  const key = entry.key;
  if (entry.group === "cockpit") return "overview";
  if (entry.group === "playground" || key === "science/experiments" || key === "old/control-experiments") return "labor";
  if (entry.group === "system" || entry.group === "being") return "system";
  if (entry.group === "research" || entry.group === "review") return "research";
  if (entry.group === "development" && /^release\/(overview|gate|releases|preview|timeline|development)$/.test(key)) return "system";
  return "documentation";
}

function loadIds(key, allowed, limit = allowed.size) {
  try {
    const parsed = JSON.parse(localStorage.getItem(key) || "[]");
    if (!Array.isArray(parsed)) return [];
    return [...new Set(parsed.filter(id => typeof id === "string" && allowed.has(id)))].slice(0, limit);
  } catch (_) { return []; }
}
function saveIds(key, ids) {
  try { localStorage.setItem(key, JSON.stringify(ids)); } catch (_) { /* memory-only preference */ }
}
function observation(value, observedAt, now) {
  if (!value || !Number.isFinite(observedAt) || observedAt <= 0 || observedAt > now) return null;
  return now - observedAt <= FRESH_MS ? value : null;
}
const LIVE_ROUTES = Object.freeze({bridge:"old/control-runtime", controller:"old/control-runtime", runtime:"old/control-runtime", structural:"control/structural", structural_journal:"control/structural", delta_storage:"old/dashboard-snapshot", research_source:"science/overview"});
const PROBE_ROUTES = Object.freeze({Bridge:"old/control-runtime", Controller:"old/control-runtime", Runtime:"old/control-runtime", Structural:"control/structural", Snapshot:"old/dashboard-snapshot", "Delta Storage":"old/dashboard-snapshot", "Structural Journal":"control/structural", Research:"science/overview", Tests:"release/gate", "Error Visibility":"control/console"});
function tablePanel(heading, headers, rows, timestamp, stale, openRoute) {
  const section = field("section", undefined, "quick-status-panel");
  section.append(field("h3", heading));
  if (!rows.length) {
    section.append(field("p", stale ? t("stale") : t("unknown"), "quick-muted"));
    if (stale && Number.isFinite(timestamp) && timestamp > 0) section.append(field("p", `${t("age")}: ${new Date(timestamp).toLocaleTimeString()}`, "quick-muted"));
    return section;
  }
  section.append(field("p", `${t("age")}: ${new Date(timestamp).toLocaleTimeString()}`, "quick-muted"));
  const scroll = field("div", undefined, "quick-status-scroll");
  const table = field("table");
  const thead = field("thead");
  const header = field("tr");
  for (const name of headers) { const th = field("th", name); th.scope = "col"; header.append(th); }
  thead.append(header); table.append(thead);
  const tbody = field("tbody");
  for (const values of rows) {
    const tr = field("tr");
    values.cells.forEach((value, i) => {
      const cell = field(i === 0 ? "th" : "td", printable(value));
      if (i === 0) {
        cell.scope = "row";
        if (values.route) {
          const link = field("button", printable(value), "quick-status-route"); link.type = "button";
          link.dataset.quickStatusRoute = values.route;
          link.dataset.quickStatusFocus = JSON.stringify([heading, value, values.route]);
          link.addEventListener("click", () => openRoute(values.route));
          cell.replaceChildren(link);
        }
      }
      tr.append(cell);
    });
    tbody.append(tr);
  }
  table.append(tbody); scroll.append(table); section.append(scroll);
  return section;
}

export function initQuickNavigation(architecture = window.MHRNWorkspaceArchitecture) {
  if (!architecture?.navigationEntries?.length || document.getElementById("mhrn-quick-navigation")) return;
  const tools = document.querySelector(".topbar-right");
  if (!tools) return;
  const entries = architecture.navigationEntries.map(entry => ({...entry, taskGroup: taskGroupFor(entry)}));
  const byKey = new Map(entries.map(entry => [entry.key, entry]));
  let favorites = loadIds(FAVORITES_KEY, byKey);
  let recent = loadIds(RECENT_KEY, byKey, MAX_RECENT);
  let current = null;
  let group = "all";
  let page = "routes";
  let integration = null;
  let integrationAt = 0;
  let gate = null;
  let gateAt = 0;
  let expiryTimer = null;
  const button = field("button", "☷", "icon-btn");
  button.type = "button"; button.id = "mhrn-quick-access";
  button.setAttribute("aria-haspopup", "dialog");
  button.setAttribute("aria-controls", "mhrn-quick-navigation");
  button.setAttribute("aria-expanded", "false");
  button.dataset.i18nSkip = "";
  tools.prepend(button);
  const dialog = field("dialog", undefined, "mhrn-quick-navigation");
  dialog.id = "mhrn-quick-navigation";
  dialog.dataset.i18nSkip = "";
  dialog.setAttribute("aria-labelledby", "quick-nav-title");
  // Fixed markup only; dynamic route names and observations always use textContent.
  dialog.innerHTML = `<header><h2 id="quick-nav-title" data-quick-word="open"></h2><button type="button" data-quick-close data-quick-word="close"></button></header>
    <nav class="quick-tabs" aria-label="Workspaces"><button type="button" data-quick-page="routes" data-quick-word="route"></button><button type="button" data-quick-page="status" data-quick-word="status"></button><button type="button" data-quick-page="networks" data-quick-word="networks"></button></nav>
    <section data-quick-route-panel><label for="quick-nav-search" data-quick-word="search"></label><input id="quick-nav-search" type="search" autocomplete="off" />
      <nav class="quick-groups" data-quick-groups aria-label="Groups"></nav><p class="quick-muted" data-quick-word="local"></p><p data-quick-count role="status" aria-live="polite"></p>
      <ul class="quick-routes" data-quick-results></ul></section>
    <section data-quick-status-panel hidden><p data-quick-word="statusNote"></p><div data-quick-status-results></div></section>
    <section data-quick-networks-panel hidden></section>`;
  document.body.append(dialog);
  const $ = selector => dialog.querySelector(selector);
  const search = $("#quick-nav-search");
  const networkPanel = createResearchNetworkPanel($("[data-quick-networks-panel]"), openStatusRoute);
  const filters = $("[data-quick-groups]");
  const filterIds = ["all", ...GROUPS.map(([id]) => id), "favorites", "recent"];
  for (const id of filterIds) {
    const filter = field("button"); filter.type = "button"; filter.dataset.quickGroup = id;
    filters.append(filter);
  }
  function record(key) {
    if (!byKey.has(key)) return;
    if (current === key) return;
    current = key;
    recent = [key, ...recent.filter(id => id !== key)].slice(0, MAX_RECENT);
    saveIds(RECENT_KEY, recent);
  }
  function renderRoutes() {
    const terms = normalize(search.value).trim().split(/\s+/).filter(Boolean);
    const list = group === "favorites" ? favorites.map(id => byKey.get(id)) : group === "recent" ? recent.map(id => byKey.get(id))
      : entries.filter(entry => group === "all" || entry.taskGroup === group);
    const hits = list.filter(entry => {
      const indexed = normalize([entry.label, entry.key, entry.originalArea, entry.section, entry.searchTerms, groupLabel(entry.taskGroup)].join(" "));
      return terms.every(term => indexed.includes(term));
    });
    const root = $("[data-quick-results]"); root.replaceChildren();
    $("[data-quick-count]").textContent = `${hits.length} / ${entries.length}`;
    if (!hits.length) root.append(field("li", t("noRoutes"), "quick-muted"));
    for (const entry of hits) {
      const row = field("li");
      const open = field("button", undefined, "quick-route-open"); open.type = "button";
      open.dataset.quickRoute = entry.key;
      if (current === entry.key) open.setAttribute("aria-current", "page");
      open.append(field("strong", entry.label), field("small", `${groupLabel(entry.taskGroup)} · ${entry.key}`));
      open.addEventListener("click", () => { dialog.close(); architecture.selectRoute(entry.area, entry.route); });
      const pinned = favorites.includes(entry.key);
      const star = field("button", pinned ? "★" : "☆", "quick-favorite"); star.type = "button";
      star.dataset.quickFavorite = entry.key; star.setAttribute("aria-pressed", String(pinned));
      star.setAttribute("aria-label", `${t(pinned ? "unfavorite" : "favorite")}: ${entry.label}`);
      star.title = star.getAttribute("aria-label");
      star.addEventListener("click", () => {
        favorites = pinned ? favorites.filter(id => id !== entry.key) : [...favorites, entry.key];
        saveIds(FAVORITES_KEY, favorites); renderRoutes();
        // Preserve focus if this row remains visible; otherwise focus its filter.
        const next = [...root.querySelectorAll("[data-quick-favorite]")].find(node => node.dataset.quickFavorite === entry.key);
        (next || filters.querySelector(`[data-quick-group="${group}"]`))?.focus();
      });
      row.append(open, star); root.append(row);
    }
    for (const node of filters.querySelectorAll("button")) node.setAttribute("aria-pressed", String(node.dataset.quickGroup === group));
  }
  function openStatusRoute(key) {
    const entry = byKey.get(key);
    if (!entry) return;
    dialog.close(); architecture.selectRoute(entry.area, entry.route);
  }
  function statusRow(cells, route) {
    return {cells, route: byKey.has(route) ? route : null};
  }
  function renderStatus() {
    if (expiryTimer !== null) clearTimeout(expiryTimer);
    expiryTimer = null;
    const now = Date.now();
    const currentGate = observation(gate, gateAt, now);
    const currentIntegration = observation(integration, integrationAt, now);
    const root = $("[data-quick-status-results]");
    const focused = document.activeElement?.dataset.quickStatusFocus;
    root.replaceChildren();
    const ci = ciPresentation(currentGate);
    if (currentGate) {
      const summary = field("p", `${t("ci")}: ${printable(ci.sourceStatus)} · ${t("head")}: ${printable(ci.headStatus)} · ${t("scientific")}: ${printable(currentGate.scientific_gate?.overall)} · ${t("release")}: ${printable(currentGate.release_readiness?.overall)}`);
      root.append(summary);
    }
    const liveRows = Array.isArray(currentGate?.scientific_gate?.live_runtime) ? currentGate.scientific_gate.live_runtime : [];
    root.append(tablePanel(t("live"), [t("component"), t("availability"), t("source")], liveRows.filter(item => item && textValue(item.key)).map(item => statusRow([item.name || item.key, item.live_status, item.message], LIVE_ROUTES[item.key])), gateAt, Boolean(gate && !currentGate), openStatusRoute));
    const probes = Array.isArray(currentIntegration?.items) ? currentIntegration.items : [];
    root.append(tablePanel(t("integration"), [t("component"), t("verified"), t("source")], probes.filter(item => item && textValue(item.name)).map(item => statusRow([item.name, item.status, [textValue(item.source), textValue(item.message)].filter(Boolean).join(" · ")], PROBE_ROUTES[item.name])), integrationAt, Boolean(integration && !currentIntegration), openStatusRoute));
    const criteria = ["gate_a", "gate_b", "gate_c"].flatMap(key => Array.isArray(currentGate?.scientific_gate?.[key]?.items) ? currentGate.scientific_gate[key].items : []);
    root.append(tablePanel(t("verification"), [t("component"), t("availability"), t("implementation"), t("verified"), t("maturity"), t("source")], criteria.filter(item => item && textValue(item.id)).map(item => statusRow([item.label || item.id, item.live_status, textValue(item.implementation_status), item.status, knownMaturity.has(item.maturity) ? item.maturity : null, [textValue(item.source), textValue(item.message)].filter(Boolean).join(" · ")], item.gate === "C" ? "release/science" : "release/gate")), gateAt, Boolean(gate && !currentGate), openStatusRoute));
    const note = field("p", t("evidenceBoundary"), "quick-muted");
    const research = field("button", groupLabel("research")); research.type = "button"; research.dataset.quickStatusRoute = "science/overview";
    research.dataset.quickStatusFocus = "evidence-boundary";
    research.addEventListener("click", () => openStatusRoute("science/overview")); note.append(" ", research); root.append(note);
    // A one-shot UI expiry, not a poll. If delivery stops while the modal
    // is open, a previously fresh receipt cannot remain green indefinitely.
    const expiries = [currentGate ? gateAt + FRESH_MS + 1 : 0, currentIntegration ? integrationAt + FRESH_MS + 1 : 0].filter(at => at > now);
    if (dialog.open && page === "status" && expiries.length) expiryTimer = setTimeout(renderStatus, Math.min(...expiries) - now);
    if (focused) {
      const restored = [...root.querySelectorAll("[data-quick-status-focus]")].find(node => node.dataset.quickStatusFocus === focused);
      (restored || research).focus({preventScroll:true});
    }
  }
  function setPage(value) {
    page = value;
    if (page !== "status" && expiryTimer !== null) {clearTimeout(expiryTimer); expiryTimer = null;}
    $("[data-quick-route-panel]").hidden = value !== "routes";
    $("[data-quick-status-panel]").hidden = value !== "status";
    $("[data-quick-networks-panel]").hidden = value !== "networks";
    if (value !== "networks") networkPanel.hide();
    for (const tab of dialog.querySelectorAll("[data-quick-page]")) tab.setAttribute("aria-pressed", String(tab.dataset.quickPage === page));
    if (page === "routes") renderRoutes(); else if (page === "status") renderStatus(); else networkPanel.show();
  }
  function localize() {
    button.setAttribute("aria-label", t("open")); button.title = t("open");
    for (const node of dialog.querySelectorAll("[data-quick-word]")) node.textContent = t(node.dataset.quickWord);
    for (const node of filters.querySelectorAll("button")) node.textContent = WORDS[node.dataset.quickGroup] ? t(node.dataset.quickGroup) : groupLabel(node.dataset.quickGroup);
    if (dialog.open) setPage(page);
  }
  button.addEventListener("click", () => {
    if (dialog.open) return;
    search.value = ""; group = "all"; dialog.showModal(); button.setAttribute("aria-expanded", "true");
    setPage("routes"); search.focus();
  });
  dialog.addEventListener("close", () => { networkPanel.hide(); if (expiryTimer !== null) clearTimeout(expiryTimer); expiryTimer = null; button.setAttribute("aria-expanded", "false"); button.focus(); });
  $("[data-quick-close]").addEventListener("click", () => dialog.close());
  dialog.querySelectorAll("[data-quick-page]").forEach(tab => tab.addEventListener("click", () => setPage(tab.dataset.quickPage)));
  filters.addEventListener("click", event => { const target = event.target.closest("[data-quick-group]"); if (target) {group = target.dataset.quickGroup; renderRoutes();} });
  search.addEventListener("input", renderRoutes);
  dialog.addEventListener("keydown", event => {
    // Search fields may consume Escape to clear their value instead of closing.
    if (event.key === "Escape") { event.preventDefault(); dialog.close(); }
    event.stopPropagation(); // do not trigger global workspace hotkeys inside dialog
  });
  window.addEventListener("mhrn:route", ({detail}) => { if (!detail) return; record(`${detail.area}/${detail.route}`); if (dialog.open && page === "routes") renderRoutes(); });
  window.addEventListener("mhrn:global-status", ({detail}) => {
    if (detail?.integration?.source === "live_backend") {
      if (integration !== detail.integration) { integration = detail.integration; integrationAt = Date.now(); }
    } else { integration = null; integrationAt = 0; }
    if (detail?.gate?.source === "live_backend" && Number.isFinite(detail.gateObservedAt)) {
      gate = detail.gate; gateAt = detail.gateObservedAt;
    } else {gate = null; gateAt = 0;}
    networkPanel.status(gate, gateAt);
    if (dialog.open && page === "status") renderStatus();
  });
  document.addEventListener("visibilitychange", () => { if (!document.hidden && dialog.open && page === "status") renderStatus(); });
  document.addEventListener("mhrn:language-change", localize);
  record(`${document.body.dataset.currentArea}/${document.body.dataset.currentRoute}`);
  localize();
}
