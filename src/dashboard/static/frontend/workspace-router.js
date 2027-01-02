"use strict";

import { COCKPIT_LAYOUT, buildCockpitRegistry, routeHash, parseRouteHash } from "./cockpit-navigation.js";
import { initCapabilityStatus } from "./components/capability-status.js";
import { initBeginnerMode } from "./beginner-mode.js";
import { renderReportOwnerDecisions } from "./report-owner-decisions.js";
import { renderLocalDataReviews } from "./local-data-reviews.js";
import { initCockpitOverview, cockpitQuestionEntries, focusCockpitQuestion } from "./cockpit-overview.js";
import { initCentralResearch } from "./central-research.js";

import { initCockpitExperimentPlayer } from "./cockpit-experiment-player.js";

const STORAGE_KEY = "mhrn-workspace-router-v1";
const ROUTED_CLASS = "mhrn-routed-local-tabs";
const HIDDEN_CLASS = "mhrn-route-hidden";

// â”€â”€ Central visibility controller â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
// Every visibility change goes through this function.
function setRouteElementVisibility(element, visible) {
  if (!element) return;
  element.hidden = !visible;
  element.classList.toggle(HIDDEN_CLASS, !visible);
  element.classList.toggle("mhrn-route-focus-hidden", !visible);
  element.setAttribute("aria-hidden", String(!visible));
  element.style.display = visible ? "" : "none";
  if (!visible && !element.hasAttribute("inert")) {
    element.inert = true;
  } else if (visible && element.inert) {
    element.inert = false;
  }
}

function isPersistent(element) {
  return element.matches && element.matches("[data-mhrn-persistent]");
}
// â”€â”€ Route configuration â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
const CAPABILITY_ICONS = {
  cockpit: '<path d="M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z"/>',
  simulation: '<path d="M2 12h4l3-7 5 14 3-7h5"/>',
  being: '<circle cx="12" cy="5" r="2"/><path d="M12 7v7m-6-4 6 2 6-2m-6 4-4 7m4-7 4 7"/>',
  research: '<circle cx="10" cy="10" r="6"/><path d="m15 15 6 6M7 10h6m-3-3v6"/>',
  review: '<path d="m12 2 8 4v6c0 5-8 10-8 10S4 17 4 12V6zM8 12l3 3 5-6"/>',
  playground: '<path d="M9 3h6m-5 0v7l-6 9a1 1 0 0 0 1 2h14a1 1 0 0 0 1-2l-6-9V3m-6 12h8"/>',
  system: '<rect x="3" y="4" width="18" height="6" rx="2"/><rect x="3" y="14" width="18" height="6" rx="2"/><path d="M7 7h1m-1 10h1m9-10h1m-1 10h1"/>',
};
function capabilityIcon(group) {
  return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">${CAPABILITY_ICONS[group] || CAPABILITY_ICONS.system}</svg>`;
}

const AREAS = Object.freeze({
  dashboard: {
    number: "01", label: "Dashboard", subtitle: "System & Betrieb", owner: "overview",
    purpose: "Kompakte System- und Betriebsübersicht. Detailkarten liegen in ihren fachlichen Arbeitsbereichen.",
    howto: ["Übersicht für den Systemzustand nutzen.", "System Info für technische Basisdaten öffnen.", "Vitals, Snapshots und System Info liegen unter Betrieb & Bestand."],
    contracts: ["/api/status", "/api/integration/status", "/api/snapshot-info"],
    routes: [
      ["overview", "Übersicht", "overview"],
      ["sysinfo", "System Info", "overview", "overview", "sysinfo"],
    ],
  },
  science: {
    number: "02", label: "Wissenschaft", subtitle: "Evidenz & Analyse", owner: "research",
    purpose: "Evidenz-, Beobachtungs- und Experimentarbeitsfläche mit expliziter Trennung von Engineering, DATA und EVID.",
    howto: ["Übersicht für den Forschungsstatus nutzen.", "Observatory für Messwerte und UNKNOWN-Zustände verwenden.", "Experimente nur über den registrierten Workflow ausführen."],
    contracts: ["/api/science/metrics", "/api/research", "/api/research/analysis-jobs"],
    routes: [
      ["overview", "Übersicht", "research"],
      ["observatory", "Observatory", "research", "focus", "#mhrn-scientific-metrics"],
      ["experiments", "Experimente", "research", "research", "experiments"],
    ],
  },
  wesen: {
    number: "03", label: "Körper & Umwelt", subtitle: "Körper & Verhalten", owner: "embodiment",
    purpose: "Kompakte Einstiegsfläche für Runtime, Körpergrenze und Verhalten. Detailansichten sind in Körper & Umwelt eingeordnet.",
    howto: ["Übersicht als Einstiegspunkt verwenden.", "Technische Detailansichten in den Rubriken Körper, Netzwerk und Kognition öffnen.", "Verfügbarkeit niemals mit Autorisierung gleichsetzen."],
    contracts: ["/api/embodiment/state", "/api/cognition/state", "/api/embodiment/gateways"],
    routes: [
      ["overview", "Übersicht", "embodiment"],
    ],
  },
  control: {
    number: "04", label: "Steuerung", subtitle: "Steuerung & Parameter", owner: "control",
    purpose: "Operatorsteuerung mit Konsole sowie strukturellen Lern- und Freigabefunktionen.",
    howto: ["Übersicht für den Kontrollstatus nutzen.", "Konsole für Nachweise und Systemereignisse öffnen.", "Struktur & Lernen nur über vorhandene Approval-Grenzen verwenden."],
    contracts: ["/api/control", "/api/parameters", "/api/structural/status"],
    routes: [
      ["overview", "Übersicht", "control"],
      ["console", "Konsole", "control", "focusOnly", "#operator-console"],
      ["structural", "Struktur & Lernen", "control", "focusOnly", "#structural-live-strip,#mhrn-learning-prep,#mhrn-structural-inspector"],
    ],
  },
  release: {
    number: "05", label: "Release", subtitle: "Gate & Reife", owner: "gate",
    purpose: "Engineering-Reife, CI, Scientific Gate, Roadmap und veröffentlichte Releases getrennt bewerten.",
    howto: ["Gate und Blocker zuerst prüfen.", "Engineering-Reife nicht mit wissenschaftlicher Evidenz gleichsetzen.", "Release nur aus einem verifizierten Source-Freeze ableiten."],
    contracts: ["/api/gate/status", "/api/releases", "/api/releases/current"],
    routes: [
      ["overview", "Übersicht", "gate"],
      ["gate", "Gate", "gate", "release", "gate"],
      ["releases", "Releases", "gate", "release", "releases"],
      ["preview", "Vorschau", "gate", "release", "preview"],
      ["timeline", "Timeline", "gate", "release", "timeline"],
      ["development", "Entwicklung", "gate", "release", "development"],
      ["science", "Wissenschaft", "gate", "release", "science"],
      ["publication", "Gesamtarbeit", "gate", "release", "publication"],
      ["documents", "Roadmap", "gate", "release", "documents"],
    ],
  },
  settings: {
    number: "06", label: "Einstellungen", subtitle: "App & Integrationen", owner: "appsettings",
    purpose: "Oberfläche, AI/Chat, Integrationen, Grenzen und die aus Control herausgeführte Parameteransicht.",
    howto: ["Oberfläche und Accessibility hier konfigurieren.", "AI-Provider und Integrationen über ihre bestehenden Verträge verwalten.", "Parameteränderungen weiterhin provenance-aware und als Pending Changes behandeln."],
    contracts: ["/api/research/chat/settings", "/api/research/chat/providers", "/api/integration/status", "/api/parameters"],
    routes: [
      ["overview", "Übersicht", "appsettings"],
      ["appearance", "Oberfläche", "appsettings", "generated", "appearance"],
      ["ai", "AI & Chat", "appsettings", "generated", "ai"],
      ["integrations", "Integrationen", "appsettings", "generated", "integrations"],
      ["boundaries", "Grenzen", "appsettings", "generated", "boundaries"],
      ["network", "Netzwerk", "appsettings", "generated", "network"],
      ["parameters", "Parameter", "settings"],
    ],
  },
  review: {
    number: "07", label: "Review", subtitle: "Human Review & Prüfer", owner: "review",
    purpose: "Human Review, AIRR-Interpretationen, externe Prüfermetadaten und Prüferportal ohne automatische EVID-Promotion.",
    howto: ["Offene Review-Items im Inbox-Untertab prüfen.", "AI-Interpretationen nur als Interpretation akzeptieren oder ablehnen.", "Probandenantworten bleiben außerhalb des Research-AI-Kontexts."],
    contracts: ["/api/research/reviews", "/api/research/external-review", "/api/research/ai-reports"],
    routes: [
      ["overview", "Übersicht", "review"],
      ["inbox", "Review Inbox", "review", "generated", "inbox"],
      ["ai", "AI Reports", "review", "generated", "ai"],
      ["external", "External Review", "review", "generated", "external"],
      ["portal", "Prüferportal", "review", "generated", "portal"],
      ["method", "Methoden & Ethik", "review", "generated", "method"],
    ],
  },
  files: {
    number: "08", label: "Dateien", subtitle: "Datei Viewer & Explorer", owner: "research",
    purpose: "Zentraler Dateibrowser für Research-Artefakte, Dokumente und wissenschaftliche Quellen.",
    howto: ["Übersicht für Dateizugänge nutzen.", "Datei-Explorer für Suche, Vorschau und Bearbeitung öffnen.", "Schreibschutz- und Provenienzgrenzen respektieren."],
    contracts: ["/api/files/statistics", "/api/docs/tree"],
    routes: [
      ["overview", "Übersicht", "research"],
      ["browse", "Datei-Explorer", "research", "research", "files"],
    ],
  },
  publication: {
    number: "09", label: "Publikation", subtitle: "Wissenschaftliche Arbeit", owner: "publication",
    purpose: "Hauptarbeit, eigenständige Papers, Open-Wissenschaft-Zugänge und rechtliche Transparenz.",
    howto: ["Einfach erklärt für den schnellen Einstieg nutzen.", "Publikation für die Gesamtarbeit und Paper für eigenständige Fachtexte verwenden.", "Open Wissenschaft und Impressum getrennt halten."],
    contracts: ["/api/publication/current", "/api/publication/imprint", "Open-Science-Portale"],
    routes: [
      ["overview", "Einfach erklärt", "publication", "publication", "simple"],
      ["reader", "Publikation", "publication", "publication", "reader"],
      ["paper", "Paper", "publication", "publication", "paper"],
      ["openscience", "Open Wissenschaft", "publication", "publication", "openscience"],
      ["imprint", "Impressum & Rechtliches", "publication", "publication", "imprint"],
    ],
  },
  playground: {
    number: "07", label: "Werkstatt", subtitle: "Modelle & funktionelle Versuche", owner: "playground",
    purpose: "Modelle, neuronale Netze, PAN, Rückkopplung und kontrollierte Testläufe konfigurieren, beobachten und vergleichen. Der Laufvertrag entscheidet über die registrierten Ergebnisse.",
    howto: ["Modelle und Bausteine nach der Fragestellung kombinieren.", "PAN sowie offene und geschlossene Rückkopplung mit nachvollziehbaren Kontrollbedingungen vergleichen.", "Für kanonische DATA/EVID-Ergebnisse den registrierten Forschungsworkflow mit Protokoll und Review verwenden."],
    contracts: ["/api/playground/catalog", "/api/playground/sessions"],
    routes: [
      ["overview", "Übersicht", "playground"],
      ["builder", "Modellbaukasten & Versuchsaufbau", "playground", "generated", "builder"],
      ["pan", "PAN, Open Loop & Feedback", "playground", "focus", "#pg-pan-settings"],
      ["cuda", "Rechenbackend & CUDA-Parität", "playground", "focus", "#pg-cuda-controls"],
      ["pan-live", "PAN Live", "playground", "focus", "#pg-pan-live-monitor"],
      ["run", "Lauf & Auswertung", "playground", "generated", "run"],
      ["sessions", "Sessions", "playground", "generated", "sessions"],
      ["catalog", "Modell- und Bausteinkatalog", "playground", "generated", "catalog"],
    ],
  },
  old: {
    number: "", label: "Ansichten & Werkzeuge", subtitle: "Fach- und Detailansichten", owner: "old",
    purpose: "Direkter Zugang zu funktionsfähigen System-, Netzwerk-, Körper-, Lern- und Forschungsansichten. Dieselben Ansichten liegen auch in ihren fachlichen Arbeitsbereichen.",
    howto: ["Ansichten nach ihrem Zweck auswählen oder über die Funktionssuche öffnen.", "Die Übersicht verbindet die vorhandenen Fachansichten; sie erzeugt keine doppelten Bedienflächen.", "Eine Einordnung als wissenschaftliche Evidenz ergibt sich ausschließlich aus dem jeweiligen Protokoll und Review."],
    contracts: [],
    routes: [
      ["overview", "Übersicht", "old"],

      ["dashboard-vitals", "Dashboard · Vitals", "overview", "overview", "vitals"],
      ["dashboard-organs", "Dashboard · Komponenten", "overview", "overview", "organs"],
      ["dashboard-memory", "Dashboard · Gedächtnis", "overview", "overview", "memory"],
      ["dashboard-structure", "Dashboard · Struktur", "overview", "overview", "structure"],
      ["dashboard-snapshot", "Dashboard · Snapshot", "overview", "overview", "snapshot"],

      ["science-network", "Wissenschaft · Netzwerk", "network", "view", "visual"],
      ["science-cellmodel", "Zellmodell · Izhikevich und weitere Modelle", "network", "focus", "#mhrn-neuron-model-science"],
      ["science-dynamics", "Wissenschaft · Dynamik", "network", "view", "dynamics"],
      ["science-inspect", "Wissenschaft · Inspektor", "network", "view", "inspect"],
      ["science-data", "Wissenschaft · Daten", "network", "view", "data"],
      ["science-registry", "Wissenschaft · Registry", "research", "research", "registry"],
      ["science-snn", "Wissenschaft · Kleines SNN", "network", "focus", "#mhrn-small-snn-science"],
      ["science-recurrent", "Wissenschaft · Rekurrentes SNN", "network", "focus", "#mhrn-recurrent-science"],

      ["wesen-live", "Körper & Umwelt · Körper live", "wesen", "focus", ".wesen-layout,#mhrn-runtime-io"],
      ["wesen-anatomy", "Körper & Umwelt · Anatomie", "embodiment", "embodiment", "anatomy"],
      ["wesen-connections", "Körper & Umwelt · Verbindungen", "embodiment", "embodiment", "connections"],
      ["wesen-pipeline", "Sensor-Aktor-Pipeline & Feedback", "embodiment", "embodiment", "pipeline"],
      ["wesen-clock", "Körper & Umwelt · Runtime-Clock", "embodiment", "embodiment", "clock"],
      ["wesen-self", "Körper & Umwelt · Selbstbild", "wesen", "focus", "[data-wesen-panel='self-model']"],
      ["wesen-neuron", "Körper & Umwelt · Neuron", "wesen", "focus", "#mhrn-runtime-neuron"],
      ["wesen-cognition", "Körper & Umwelt · Kognition", "wesen", "focus", "#mhrn-cognition"],
      ["wesen-profile", "Körper & Umwelt · Profil", "wesen", "focus", "#wesen-profile-identity"],
      ["wesen-symbiosis", "Körper & Umwelt · Neural Symbiosis", "wesen", "focus", "#wesen-neural-symbiosis"],
      ["wesen-gateways", "Körper & Umwelt · Gateways", "embodiment", "focus", "#mhrn-gateway-monitor"],
      ["wesen-snn", "Körper & Umwelt · SNN", "wesen", "focus", "#mhrn-runtime-snn"],
      ["wesen-recurrent", "Körper & Umwelt · Rekurrenz", "wesen", "focus", "#mhrn-runtime-recurrent"],

      ["control-runtime", "Control · Runtime", "control", "focusOnly", "#control-causal-flow,#runtime-control-card"],
      ["control-experiments", "Experiment-Modus · Laufsteuerung", "control", "focusOnly", "#experiment-panel"],
      ["control-snn", "Control · SNN-Parameter", "settings", "focus", "#mhrn-small-snn-control"],
      ["control-recurrent", "Control · Rekurrenz", "settings", "focus", "#mhrn-recurrent-control"],
    ],
  },
});

const COCKPIT = buildCockpitRegistry(AREAS);
let routerInitialized = false;
let currentArea = "dashboard";
let currentRoute = "overview";
let refreshTimer = null;
let reconcileDebounceTimer = null;

const byId = (id) => document.getElementById(id);
const rootFor = (workspace) => byId(`tab-${workspace}`);

// â”€â”€ Legacy workspace activation â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
function activateLegacy(workspace) {
  if (workspace === "publication") {
    // Publication tab uses style=display:none (not hidden), so click() won't bubble.
    // Activate it directly.
    requestAnimationFrame(() => {
      document.querySelectorAll(".tab-content[id^='tab-']").forEach((node) => {
        const active = node.id === "tab-publication";
        node.classList.toggle("active", active);
        node.hidden = !active;
      });
      document.querySelectorAll(".tab-btn[data-tab]").forEach((node) => {
        node.classList.toggle("active", node.dataset.tab === "publication");
      });
      document.body.dataset.currentTab = "publication";
    });
    return true;
  }
  const button = document.querySelector(`.tab-nav .tab-btn[data-tab="${workspace}"]`);
  if (!button) return false;
  button.click();
  requestAnimationFrame(() => {
    document.querySelectorAll(".tab-content[id^='tab-']").forEach((node) => {
      const active = node.id === `tab-${workspace}`;
      node.classList.toggle("active", active);
      node.hidden = !active;
    });
    document.querySelectorAll(".tab-btn[data-tab]").forEach((node) => node.classList.toggle("active", node === button));
    document.body.dataset.currentTab = workspace;
  });
  return true;
}
// â”€â”€ Generated workspaces â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
function createGeneratedWorkspace(id, label, kicker) {
  if (rootFor(id)) return rootFor(id);
  const main = document.querySelector("main");
  const section = document.createElement("section");
  section.className = "tab-content mhrn-generated-workspace";
  section.id = `tab-${id}`;
  section.hidden = true;
  section.innerHTML = `<header class="workspace-header"><div><span class="workspace-kicker">${kicker}</span><h2>${label}</h2><p>Strukturierte Arbeitsfläche des MHRN Dashboard.</p></div></header>`;
  main?.append(section);
  const tabs = document.querySelector(".tab-nav");
  if (tabs && !tabs.querySelector(`[data-tab="${id}"]`)) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "tab-btn mhrn-generated-tab";
    button.dataset.tab = id;
    button.hidden = true;
    button.textContent = label;
    tabs.append(button);
  }
  return section;
}

function ensureGeneratedWorkspaces() {
  createGeneratedWorkspace("playground", "Werkstatt", "MODELLE · VERSUCHSAUFBAU");
  createGeneratedWorkspace("old", "Ansichten & Werkzeuge", "FACHANSICHTEN");
  const settings = createGeneratedWorkspace("appsettings", "Settings", "APPLICATION");
  if (settings && !byId("appsettings-content")) settings.insertAdjacentHTML("beforeend", `
    <div id="appsettings-content" class="mhrn-generated-panels">
      <section data-generated-panel="appearance" id="appsettings-appearance"><h3>Oberfläche & Accessibility</h3><p>Theme, Kontrast, Reader Mode, Accessibility und Hilfe bleiben UI-Einstellungen und verändern keine wissenschaftlichen Parameter.</p><div id="appearance-controls" class="appearance-grid"></div></section>
      <section data-generated-panel="ai"><h3>AI & Research Chat</h3><p>Provider, Modell, Kontext und Health über den kanonischen Research-Chat-Vertrag.</p><div id="appsettings-ai-detail" class="mhrn-kv-list">lade …</div><button type="button" id="appsettings-open-chat">Chat Settings öffnen</button></section>
      <section data-generated-panel="integrations"><h3>Integrationen</h3><p>Backend-/Frontend-Integration und verfügbare Komponenten.</p><div id="appsettings-integration-detail" class="mhrn-kv-list">lade …</div></section>
      <section data-generated-panel="boundaries"><h3>Konfigurationsgrenzen</h3><p>App-Settings steuern Darstellung und Integrationen. Die zentrale Parameteransicht liegt jetzt unter <strong>Betrieb & Bestand → Parameter</strong>; ihre Pending-Change-, Provenienz- und Approval-Grenzen bleiben unverändert.</p><button type="button" data-route-jump="settings:parameters">Parameter öffnen</button></section>
      <section data-generated-panel="network" id="appsettings-network"><h3>Netzwerk</h3><p>Dashboard-Host, Port und Erreichbarkeit. Alle Werte werden zentral in <code>src/dashboard/network_settings.py</code> definiert und von Launcher, Server und Startskripten gelesen.</p><div id="appsettings-network-detail" class="mhrn-kv-list">lade …</div></section>
    </div>`);
  const publication = rootFor("publication");
  if (publication && !byId("publication-paper-panel")) {
    publication.insertAdjacentHTML("beforeend", `
      <section id="publication-paper-panel" data-publication-view="paper" hidden>
        <header class="workspace-header"><div><span class="workspace-kicker">PAPER</span><h2>Eigenständige Fachtexte</h2><p>Versionierte Paper-Arbeitsfassungen. Kein Draft wird durch diese Ansicht automatisch zu EVID, Peer Review oder Publikation.</p></div></header>
        <div class="publication-object-grid">
          <article class="publication-object-card"><span class="workspace-kicker">SOFTWARE</span><h4>MHRN Research Software Paper</h4><p>Framework, Architektur und Open-Science-Workflow.</p><button type="button" data-paper-file="publications/papers/2026-09-20_mhrn-research-software_v0.1/PAPER.md">Paper öffnen</button></article>
          <article class="publication-object-card"><span class="workspace-kicker">TOPOLOGY</span><h4>Topology & Propagation Dynamics</h4><p>DATA-basierte Arbeitsfassung zu dimensionaler Einbettung und Ausbreitungsdynamik.</p><button type="button" data-paper-file="publications/papers/2026-09-20_topology-dynamics_v0.1/PAPER.md">Paper öffnen</button></article>
          <article class="publication-object-card"><span class="workspace-kicker">METHODS</span><h4>Recursive Epistemics Methods Paper</h4><p>Methoden- und Protokollpapier zur provenance-getrennten Forschung.</p><button type="button" data-paper-file="publications/papers/2026-09-20_recursive-epistemics-methods_v0.1/PAPER.md">Paper öffnen</button></article>
        </div>
      </section>`);
  }
  const review = createGeneratedWorkspace("review", "Review", "HUMAN REVIEW");
  if (review && !byId("review-content")) review.insertAdjacentHTML("beforeend", `
    <div id="review-content" class="mhrn-generated-panels">
      <section data-generated-panel="inbox"><header><h3>Review Inbox</h3><div><span>offen <strong id="review-open-count">—</strong></span><span>abgeschlossen <strong id="review-completed-count">—</strong></span></div></header><section id="local-data-reviews" aria-label="Lokale DATA-Interpretationen" style="overflow-wrap:anywhere"></section><div id="review-inbox-list">lade …</div><section id="report-owner-decisions" aria-label="Eigentümerentscheidungen zu Berichten" style="overflow-wrap:anywhere"></section></section>
      <section data-generated-panel="ai"><div id="review-ai-tools-mount"></div></section>
      <section data-generated-panel="external"><div id="review-external-mount"></div></section>
      <section data-generated-panel="portal" id="mhrn-review-share" hidden style="display:none"><div><span class="workspace-kicker">EXTERNAL REVIEW</span><strong>Probanden- und Prüferansicht</strong><small>Direkter Link; private Antwortdaten und Prüferidentitäten bleiben außerhalb des Research-AI-Kontexts.</small></div><code id="mhrn-review-url"></code><div class="mhrn-action-row"><button type="button" id="review-copy-link">Link kopieren</button><a class="button-like" href="/review" target="_blank" rel="noopener">/review öffnen</a></div></section>
      <section data-generated-panel="method"><h3>Methoden & Ethik</h3><p>Standardisierte Fragen, Einwilligung, Anonymität, Rücktritt, Auswertungsplan und Trennung von AI-Interpretation und wissenschaftlicher Evidenz.</p><button type="button" data-review-file="external_review/INTEGRATION.md">Methodik im File Viewer</button></section>
    </div>`);
}
// â”€â”€ Overview markup â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
function overviewMarkup(areaId, area) {
  const routes = area.routes.filter(([id]) => id !== "overview");
  return `<section class="mhrn-area-overview" data-area-overview="${areaId}">
    <details class="cockpit-contract-details"><summary>Bedienhinweise & Backend-Verträge</summary><div class="mhrn-area-overview-grid"><article><h3>Bedienhinweise</h3><ol>${area.howto.map((item) => `<li>${item}</li>`).join("")}</ol></article><article><h3>Backend-Verträge</h3><div class="mhrn-contract-list">${area.contracts.map((endpoint) => `<div data-contract="${endpoint}"><code>${endpoint}</code><span>prüfe …</span></div>`).join("")}</div></article></div></details>
    <div class="mhrn-area-route-grid">${routes.map(([id,label], index) => `<button type="button" data-route-card="${id}" title="${label} öffnen"><span>${String(index + 1).padStart(2,"0")}</span><strong>${label}</strong></button>`).join("")}</div>
  </section>`;
}

function ensureOverview(areaId) {
  const area = AREAS[areaId];
  const root = rootFor(area.owner);
  if (!root || root.querySelector(`[data-area-overview="${areaId}"]`)) return;
  const header = root.querySelector(":scope > .workspace-header, :scope > .overview-command-bar, :scope > header");
  const holder = document.createElement("div");
  holder.innerHTML = overviewMarkup(areaId, area);
  const overview = holder.firstElementChild;
  header?.insertAdjacentElement("afterend", overview) || root.prepend(overview);
  overview.querySelectorAll("[data-route-card]").forEach((button) => button.addEventListener("click", () => selectRoute(areaId, button.dataset.routeCard)));
}

function currentEntry() {
  return COCKPIT.entries.find((entry) => entry.area === currentArea && entry.route === currentRoute);
}

function openGroup(groupId) {
  const group = COCKPIT.groups.find((item) => item.id === groupId);
  if (!group) return;
  const [area, route] = group.default.split("/");
  selectRoute(area, route);
}

function ensureNavigation() {
  let nav = document.querySelector(".brain5d-primary-nav");
  if (!nav) {
    nav = document.createElement("nav"); nav.className = "brain5d-primary-nav";
    document.body.prepend(nav);
  }
  if (nav.dataset.router === "cockpit-v3") return;
  nav.dataset.router = "cockpit-v3";
  nav.id = "mhrn-primary-navigation";
  nav.setAttribute("aria-label", "MHRN Hauptnavigation");
  nav.innerHTML = COCKPIT.groups.map((group) => `<button type="button" data-mhrn-group="${group.id}" data-mhrn-area="${group.default.split("/")[0]}" title="${group.label}"><span class="mhrn-nav-icon" aria-hidden="true">${capabilityIcon(group.id)}</span><span class="mhrn-nav-copy"><strong>${group.label}</strong><span>${group.subtitle}</span></span></button>`).join("");
  nav.addEventListener("click", (event) => {
    const button = event.target.closest("[data-mhrn-group]");
    if (button) { openGroup(button.dataset.mhrnGroup); setMobileMenu(false); }
  });
  const tools = document.querySelector(".topbar-right");
  if (tools && !byId("mhrn-cockpit-search")) {
    tools.insertAdjacentHTML("afterbegin", '<button id="mhrn-menu-toggle" class="icon-btn cockpit-mobile-toggle" type="button" aria-label="Menü öffnen" aria-controls="mhrn-primary-navigation" aria-expanded="false">☰</button><button id="mhrn-cockpit-search" class="icon-btn" type="button" data-experience-action="palette" title="Funktionen suchen (Strg+K)" aria-label="Funktionen suchen">⌕</button>');
    byId("mhrn-menu-toggle").addEventListener("click", () => setMobileMenu(!nav.classList.contains("cockpit-menu-open")));
  }
  document.body.dataset.cockpit = "true";
}

function setMobileMenu(open) {
  document.querySelector(".brain5d-primary-nav")?.classList.toggle("cockpit-menu-open", open);
  const button = byId("mhrn-menu-toggle");
  if (button) { button.setAttribute("aria-expanded", String(open)); button.setAttribute("aria-label", open ? "Menü schließen" : "Menü öffnen"); }
}

function syncCockpitContext(entry) {
  if (!entry) return;
  const main = document.querySelector("main");
  if (!main) return;
  let nav = byId("mhrn-cockpit-context");
  if (!nav) {
    nav = document.createElement("nav");
    nav.id = "mhrn-cockpit-context";
    nav.className = "mhrn-cockpit-context";
    nav.setAttribute("aria-label", "Funktionen im aktuellen Bereich");
    main.prepend(nav);
    nav.addEventListener("click", (event) => {
      const button = event.target.closest("[data-cockpit-route]");
      if (!button) return;
      const [area, route] = button.dataset.cockpitRoute.split("/");
      selectRoute(area, route);
    });
  }
  if (nav.dataset.group !== entry.group) {
    const groupEntries = COCKPIT.entries.filter((item) => item.group === entry.group);
    const sections = [...new Set(groupEntries.map((item) => item.section))];
    nav.dataset.group = entry.group;
    nav.innerHTML = sections.map((section) => `<details data-cockpit-section="${escapeHtml(section)}"><summary>${escapeHtml(section)}</summary><div class="cockpit-context-links">${groupEntries.filter((item) => item.section === section).map((item) => `<button type="button" data-cockpit-route="${item.key}">${escapeHtml(item.label)}</button>`).join("")}</div></details>`).join("");
  }
  nav.querySelectorAll("details").forEach((details) => {
    if (details.dataset.cockpitSection === entry.section) details.open = true;
  });
  nav.querySelectorAll("[data-cockpit-route]").forEach((button) => {
    const active = button.dataset.cockpitRoute === entry.key;
    button.classList.toggle("active", active);
    if (active) button.setAttribute("aria-current", "page"); else button.removeAttribute("aria-current");
  });
}

function ensureContextNav(areaId) {
  const area = AREAS[areaId];
  for (const workspace of new Set(area.routes.map((route) => route[2]))) {
    const root = rootFor(workspace); if (!root) continue;
    let nav = root.querySelector(`:scope > .mhrn-context-nav[data-area="${areaId}"]`);
    if (nav) continue;
    nav = document.createElement("nav"); nav.className = "mhrn-context-nav"; nav.dataset.area = areaId; nav.setAttribute("role", "tablist");
    const navRoutes = areaId === "old" ? area.routes.filter(([id, , target]) => id === "overview" || target === workspace) : area.routes;
    nav.innerHTML = navRoutes.map(([id,label]) => `<button type="button" role="tab" data-area-route="${id}" title="${label}">${label}</button>`).join("");
    const anchor = root.querySelector(":scope > .workspace-header, :scope > .overview-command-bar, :scope > header");
    anchor?.insertAdjacentElement("afterend", nav) || root.prepend(nav);
    nav.addEventListener("click", (event) => { const button = event.target.closest("[data-area-route]"); if (button) selectRoute(areaId, button.dataset.areaRoute); });
  }
}

function hideLocalTabs() {
  ["#tab-overview > .overview-subtabs", "#tab-research > .research-subtabs", "#tab-network > .workspace-view-tabs", "#tab-gate > .workspace-view-tabs", "#tab-embodiment > .embodiment-subtabs", ".science-context-nav", ".research-workspace-tabs"].forEach((selector) => document.querySelectorAll(selector).forEach((node) => node.classList.add(ROUTED_CLASS)));
}
// ── Route reconciliation — THE central visibility authority ────
// Called after every navigation. Resets all managed elements in the
// active workspace, then shows only elements belonging to the current route.
// Persistent elements (data-mhrn-persistent) are excluded from hiding.

function resetWorkspaceVisibility(workspace) {
  const root = rootFor(workspace);
  if (!root) return;
  // Undo only sibling hiding owned by the previous focus route. Do not open
  // controls that were already hidden by their own component or safety state.
  root.querySelectorAll("[data-mhrn-focus-sibling]").forEach((node) => {
    setRouteElementVisibility(node, true);
    node.removeAttribute("data-mhrn-focus-sibling");
  });
  // Only hide top-level route-managed panels, not every nested section/article.
  // This prevents hiding content inside panels that should remain visible.
  const routeManaged = root.querySelectorAll(":scope > .overview-subpanel, :scope > .research-subpanel, :scope > .embodiment-subpanel, :scope > [data-generated-panel], :scope > [data-workspace-panel], :scope > [data-release-view], :scope > .mhrn-area-overview, :scope > .mhrn-scientific-metrics, :scope > .mhrn-cognition, :scope > .mhrn-runtime-io, :scope > .mhrn-gateway-monitor, :scope > .wesen-profile-panel, :scope > #wesen-neural-symbiosis, :scope > .mhrn-learning-prep, :scope > .mhrn-structural-inspector, :scope > .operator-console, :scope > .experiment-panel, :scope > .control-card, :scope > .structural-live-card, :scope > .settings-guardrail-grid, :scope > .settings-mode-selector, :scope > .settings-domain-filter, :scope > .settings-note, :scope > .parameter-inspector-card, :scope > .card.heatmap-panel, :scope > .card.io-flow-panel, :scope > .card.population-panel, :scope > .card.raster-panel, :scope > .card.histogram-panel, :scope > .card.panel, :scope > .wesen-layout, :scope > .wesen-stage-card, :scope > .wesen-console, :scope > .wesen-sidebar, :scope > .embodiment-living-map, :scope > .connection-manager, :scope > .embodiment-system-strip, :scope > .embodiment-loop, :scope > .embodiment-detail-modal, :scope > .wesen-cognition-zone, :scope > .wesen-profile-grid, :scope > .wesen-profile-toolbar, :scope > .wesen-profile-boundary, :scope > .wesen-profile-header, :scope > .mhrn-science-transparency");
  // Auch nested release-view panels verstecken (sie sind in .release-board)
  root.querySelectorAll("[data-release-view]").forEach((node) => {
    if (isPersistent(node)) return;
    setRouteElementVisibility(node, false);
  });
  routeManaged.forEach((node) => {
    if (isPersistent(node)) return;
    setRouteElementVisibility(node, false);
  });
  // Also hide any dynamically injected focus-only content that is a direct child
  root.querySelectorAll(":scope > .mhrn-route-focus-hidden").forEach((node) => {
    setRouteElementVisibility(node, false);
  });
}

function focusRouteTargets(root, selector, routeTag, focusOnly = false) {
  if (!root) return;
  const candidates = [...root.querySelectorAll(`${selector},[data-mhrn-route="${routeTag}"]`)];
  // A whole-panel target includes its descendants. Processing an overlapping
  // nested target again would incorrectly isolate siblings inside that panel.
  const targets = candidates.filter((node) => !candidates.some((other) => other !== node && other.contains(node)));
  const onPath = (node) => targets.some((target) => node === target || node.contains(target));
  for (const target of targets) {
    for (let node = target; node && node !== root; node = node.parentElement) {
      setRouteElementVisibility(node, true);
      if (node instanceof HTMLDetailsElement) node.open = true;
      if (node === target) continue;
      for (const sibling of node.children) {
        if (onPath(sibling) || isPersistent(sibling) || sibling.hidden) continue;
        sibling.setAttribute("data-mhrn-focus-sibling", "");
        setRouteElementVisibility(sibling, false);
      }
    }
  }
  if (focusOnly) {
    for (const node of root.children) {
      if (isPersistent(node) || node.matches(".workspace-header,.mhrn-context-nav,.mhrn-breadcrumb-bar")) continue;
      setRouteElementVisibility(node, onPath(node));
    }
  }
}

function showRouteContent(areaId, route) {
  const [id, label, workspace, action, arg] = route;

  // Publication owns direct reader, plain-language and legal/imprint subviews.
  if (areaId === "publication") {
    const root = rootFor("publication");
    if (!root) return;
    root.querySelectorAll("[data-publication-view]").forEach((panel) => {
      setRouteElementVisibility(panel, panel.dataset.publicationView === (arg || "reader"));
    });
    return;
  }

  // Always show the overview if this is the overview route
  if (id === "overview") {
    const area = AREAS[areaId];
    const root = rootFor(area.owner);
    if (root) {
      const overview = root.querySelector(`[data-area-overview="${areaId}"]`);
      if (overview) setRouteElementVisibility(overview, true);
    }
    return;
  }

  // For "research" action: show the matching research-subpanel
  if (action === "research") {
    const root = rootFor(workspace);
    if (root) {
      root.querySelectorAll(".research-subpanel").forEach((panel) => {
        setRouteElementVisibility(panel, panel.dataset.subpanel === arg);
      });
    }
    return;
  }

  // For "overview" action (dashboard subtabs): show matching overview-subpanel
  if (action === "overview") {
    const root = rootFor(workspace);
    if (root) {
      root.querySelectorAll(".overview-subpanel").forEach((panel) => {
        setRouteElementVisibility(panel, panel.dataset.subpanel === arg);
      });
    }
    return;
  }

  // For "embodiment" action: show matching embodiment-subpanel
  if (action === "embodiment") {
    const root = rootFor(workspace);
    if (root) {
      const panels = [...root.querySelectorAll(".embodiment-subpanel")];
      panels.forEach((panel) => setRouteElementVisibility(panel, panel.dataset.subpanel === arg));
      // These controls are real sections of the existing anatomy panel, not
      // separate duplicated subtabs. Historical route IDs still address them.
      const existingTarget = { connections: ".connection-manager", pipeline: ".embodiment-loop", clock: ".runtime-clock-panel" }[arg];
      if (!panels.some(panel => panel.dataset.subpanel === arg) && existingTarget) {
        focusRouteTargets(root, existingTarget, `${areaId}:${id}`, true);
      }
    }
    return;
  }

  // For "view" action (network/release workspace views): show matching data-workspace-panel
  if (action === "view") {
    const root = rootFor(workspace);
    if (root) {
      root.querySelectorAll("[data-workspace-panel]").forEach((panel) => {
        setRouteElementVisibility(panel, panel.dataset[`${workspace}View`] === arg);
      });
      // Also handle data-network-view panels
      root.querySelectorAll("[data-network-view]").forEach((panel) => {
        setRouteElementVisibility(panel, panel.dataset.networkView === arg);
      });
    }
    return;
  }

  // Focus targets can be nested. Reveal their ancestor paths and isolate
  // sibling branches without globally opening the rest of a workspace.
  if ((action === "focus" || action === "focusOnly") && arg) {
    focusRouteTargets(rootFor(workspace), arg, `${areaId}:${id}`, action === "focusOnly");
    return;
  }

  // For "generated" action: show matching generated panel (any workspace)
  if (action === "generated") {
    rootFor(workspace)?.querySelectorAll("[data-generated-panel]").forEach((node) => {
      setRouteElementVisibility(node, node.dataset.generatedPanel === arg);
    });
    return;
  }

  // For "release" action: show matching release view panel
  if (action === "release") {
    const root = rootFor(workspace);
    if (root) {
      root.querySelectorAll("[data-release-view]").forEach((panel) => {
        setRouteElementVisibility(panel, panel.dataset.releaseView === arg);
      });
    }
    return;
  }

  // Fallback: show all children of workspace (for legacy routes without action)
  const root = rootFor(workspace);
  if (root) {
    [...root.children].forEach((node) => {
      if (isPersistent(node)) return;
      if (node.classList.contains("workspace-header") || node.classList.contains("mhrn-context-nav") || node.classList.contains("overview-command-bar")) return;
      setRouteElementVisibility(node, true);
    });
  }
}

function reconcileRouteVisibility(areaId, routeId) {
  const area = AREAS[areaId] || AREAS.dashboard;
  const route = area.routes.find(([id]) => id === routeId) || area.routes[0];
  const [, , workspace] = route;

  // Reset all managed panels in the active workspace
  resetWorkspaceVisibility(workspace);

  // Also reset in any secondary workspaces this area uses
  const allWorkspaces = new Set(area.routes.map((r) => r[2]));
  allWorkspaces.forEach((ws) => {
    if (ws !== workspace) resetWorkspaceVisibility(ws);
  });

  // Hide all data-mhrn-route elements that don't belong to the current route
  const currentRouteTag = `${areaId}:${routeId}`;
  document.querySelectorAll("[data-mhrn-route]").forEach((node) => {
    if (node.dataset.mhrnRoute === currentRouteTag) return;
    if (isPersistent(node)) return;
    setRouteElementVisibility(node, false);
  });

  // Hide all generated panels that don't belong to the current route
  document.querySelectorAll("[data-generated-panel]").forEach((node) => {
    if (isPersistent(node)) return;
    setRouteElementVisibility(node, false);
  });

  // Show route-specific content
  showRouteContent(areaId, route);

  // Ensure context nav is visible (it is persistent)
  document.querySelectorAll(`.mhrn-context-nav[data-area="${areaId}"]`).forEach((nav) => {
    setRouteElementVisibility(nav, true);
  });
}

function clickMatch(selector, dataName, value) {
  const button = [...document.querySelectorAll(selector)].find((node) => node.dataset[dataName] === value);
  button?.click();
}
function clearFocused(workspace) {
  rootFor(workspace)?.querySelectorAll(".mhrn-route-focus-hidden").forEach((node) => node.classList.remove("mhrn-route-focus-hidden"));
}

function applyRoute(areaId, route) {
  const [id, , workspace, action, arg] = route;
  activateLegacy(workspace);
  requestAnimationFrame(() => {
    if (currentArea !== areaId || currentRoute !== id) return;
    clearFocused(workspace);

    // Legacy click triggers (for modules that listen to these events)
    if (action === "overview") clickMatch(".overview-subtab", "subtab", arg);
    if (action === "research") clickMatch(".research-subtab", "subtab", arg);
    if (action === "embodiment") clickMatch(".embodiment-subtab", "subtab", arg);
    if (action === "view") {
      const name = workspace === "gate" ? "release" : "network";
      clickMatch(`[data-workspace-views="${name}"] [data-workspace-view]`, "workspaceView", arg);
    }

    if (workspace === "settings") {
      const h2 = rootFor("settings")?.querySelector(".workspace-header h2");
      if (h2) h2.textContent = "Parameter & Provenienz";
    }

    if (action === "generated") showGenerated(workspace, arg);

    // Set overview visibility — skip for publication (direct content tab)
    if (areaId !== "publication") {
      setOverview(areaId, id === "overview", workspace);
    }

    // RUN RECONCILIATION — this is the central visibility authority
    reconcileRouteVisibility(areaId, id);

    syncNav();
    // The chosen workspace is reconciled; only now may the modern shell paint.
    document.documentElement.removeAttribute("data-mhrn-boot");
  });
}

// â”€â”€ Legacy helpers (preserved for backward compat) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
function showGenerated(workspace, id) {
  rootFor(workspace)?.querySelectorAll("[data-generated-panel]").forEach((node) => {
    node.hidden = node.dataset.generatedPanel !== id;
  });
}

function setOverview(areaId, visible, workspace) {
  // Compatibility routes can target a different workspace than their area's overview.
  // Clear overview hiding on the actual owner before reconciling its detail panels.
  const root = rootFor(workspace);
  if (!root) return;
  const overview = root.querySelector(`[data-area-overview="${areaId}"]`);
  if (overview) overview.hidden = !visible;
  [...root.children].forEach((node) => {
    if (node === overview || node.classList?.contains("mhrn-context-nav") || node.classList?.contains("workspace-header") || node.classList?.contains("overview-command-bar") || node.classList?.contains("mhrn-breadcrumb-bar")) return;
    if (visible) node.classList.add("mhrn-overview-content-hidden");
    else node.classList.remove("mhrn-overview-content-hidden");
  });
}

function getRouteLabel(areaId, routeId) {
  const area = AREAS[areaId];
  if (!area) return "?";
  const route = area.routes.find(([id]) => id === routeId);
  return route ? route[1] : "?";
}

function ensureBreadcrumbBar(workspace) {
  const root = rootFor(workspace);
  if (!root) return;
  let bar = root.querySelector(":scope > .mhrn-breadcrumb-bar");
  if (bar) return bar;
  bar = document.createElement("div");
  bar.className = "mhrn-breadcrumb-bar";
  const header = root.querySelector(":scope > .workspace-header, :scope > header");
  if (header) header.insertAdjacentElement("afterend", bar);
  else root.prepend(bar);
  return bar;
}

function syncBreadcrumb() {
  const area = AREAS[currentArea];
  if (!area) return;
  const route = area.routes.find(([id]) => id === currentRoute);
  if (!route) return;
  const [, label, workspace] = route;
  const bar = ensureBreadcrumbBar(workspace);
  if (!bar) return;
  const entry = currentEntry();
  const group = COCKPIT.groups.find((item) => item.id === entry?.group);
  bar.setAttribute("aria-label", "Navigationspfad");
  bar.innerHTML = `<span class="mhrn-breadcrumb-area">${escapeHtml(group?.label || area.label)}</span><span class="mhrn-breadcrumb-divider">/</span><span>${escapeHtml(entry?.section || "Übersicht")}</span><span class="mhrn-breadcrumb-divider">/</span><span class="mhrn-breadcrumb-current" aria-current="page">${escapeHtml(entry?.label || label)}</span>`;
}

function syncNav() {
  document.body.dataset.currentArea = currentArea;
  document.body.dataset.currentRoute = currentRoute;
  const entry = currentEntry();
  document.body.dataset.currentGroup = entry?.group || "cockpit";
  document.querySelectorAll("[data-mhrn-group]").forEach((node) => {
    const active = node.dataset.mhrnGroup === entry?.group;
    node.classList.toggle("active", active);
    if (active) node.setAttribute("aria-current", "true"); else node.removeAttribute("aria-current");
  });
  syncCockpitContext(entry);
  initCapabilityStatus(selectRoute);
  document.querySelectorAll(".mhrn-context-nav").forEach((nav) => {
    nav.hidden = nav.dataset.area !== currentArea;
    nav.querySelectorAll("[data-area-route]").forEach((node) => {
      const active = nav.dataset.area === currentArea && node.dataset.areaRoute === currentRoute;
      node.classList.toggle("active", active);
      node.setAttribute("aria-selected", String(active));
    });
  });
  syncBreadcrumb();
  window.dispatchEvent(new CustomEvent("mhrn:route", { detail: { area: currentArea, route: currentRoute, group: entry?.group } }));
}
// â”€â”€ Contract probing and data refresh â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
async function probeContracts(areaId) {
  const area = AREAS[areaId];
  const overview = rootFor(area.owner)?.querySelector(`[data-area-overview="${areaId}"]`);
  if (!overview) return;
  await Promise.all(area.contracts.map(async (endpoint) => {
    const row = [...overview.querySelectorAll("[data-contract]")].find((node) => node.dataset.contract === endpoint);
    if (!row) return;
    try {
      const response = await fetch(endpoint, { cache: "no-store", headers: { Accept: "application/json" } });
      row.dataset.state = response.ok ? "ok" : "failed";
      row.querySelector("span").textContent = `HTTP ${response.status}`;
    } catch (_) {
      row.dataset.state = "offline";
      row.querySelector("span").textContent = "offline";
    }
  }));
}

async function readJson(url) {
  const response = await fetch(url, { cache: "no-store", headers: { Accept: "application/json" } });
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.error || `HTTP ${response.status}`);
  return payload;
}

function escapeHtml(value) {
  const node = document.createElement("div");
  node.textContent = value == null ? "" : String(value);
  return node.innerHTML;
}

function kv(data, limit = 16) {
  return Object.entries(data || {}).filter(([, v]) => v !== null && v !== undefined).slice(0, limit).map(([k, v]) => `<div><span>${k}</span><strong>${typeof v === "object" ? JSON.stringify(v).slice(0, 180) : String(v).slice(0, 180)}</strong></div>`).join("") || "<p>Keine Daten.</p>";
}

async function refreshSettings() {
  if (currentArea !== "settings") return;
  try {
    const [settings, providers, health] = await Promise.all([
      readJson("/api/research/chat/settings"),
      readJson("/api/research/chat/providers"),
      readJson("/api/research/chat/health")
    ]);
    byId("appsettings-ai-detail").innerHTML = kv({
      provider: settings.provider, model: settings.model, endpoint: settings.endpoint,
      vision: settings.vision_enabled, tools: settings.tools_enabled,
      models: providers.models?.length ?? 0, health: health.ok ? "online" : "offline"
    });
  } catch (error) {
    if (byId("appsettings-ai-detail")) byId("appsettings-ai-detail").textContent = `Nicht verfügbar: ${error.message}`;
  }
  try {
    byId("appsettings-integration-detail").innerHTML = kv(await readJson("/api/integration/status"), 24);
  } catch (error) {
    if (byId("appsettings-integration-detail")) byId("appsettings-integration-detail").textContent = `Nicht verfügbar: ${error.message}`;
  }
  try {
    byId("appsettings-network-detail").innerHTML = kv(await readJson("/api/settings/network"));
  } catch (error) {
    if (byId("appsettings-network-detail")) byId("appsettings-network-detail").textContent = `Nicht verfügbar: ${error.message}`;
  }
}

function reviewItem(item, index) {
  const path = item.artifact_path || "";
  const meta = [item.kind, item.experiment_id, item.research_question_id, item.hypothesis_id, item.result_status].filter(Boolean).join(" · ");
  return `<article class="mhrn-review-item" data-review-index="${index}">
    <header><strong>${escapeHtml(item.title || item.report_id || path || "Review")}</strong><span>${escapeHtml(meta)}</span></header>
    <p>${escapeHtml(item.summary || "Human Review erforderlich.")}</p>
    ${path ? `<button type="button" data-review-path="${escapeHtml(path)}">Im File Viewer öffnen</button>` : ""}
    <div class="mhrn-review-decision">
      <label>Reviewer<input type="text" data-review-reviewer autocomplete="name" placeholder="Name der prüfenden Person"></label>
      <label>Begründung<textarea data-review-comments rows="4" placeholder="Prüfung, Befund und Begründung" required></textarea></label>
      <div class="mhrn-action-row">
        <button type="button" data-review-decision="accepted_as_interpretation">Interpretation akzeptieren</button>
        <button type="button" data-review-decision="rejected">Ablehnen</button>
      </div>
      <small>Die Entscheidung erzeugt keine automatische EVID-Promotion.</small>
    </div>
  </article>`;
}

async function submitReview(item, card, button) {
  const reviewer = (card.querySelector("[data-review-reviewer]")?.value || "").trim();
  const comments = (card.querySelector("[data-review-comments]")?.value || "").trim();
  if (!reviewer || !comments) {
    window.alert("Reviewer und Review-Kommentar sind Pflicht.");
    return;
  }
  const review_status = button.dataset.reviewDecision;
  const body = item.kind === "artifact"
    ? { artifact_path: item.artifact_path, reviewer, comments, review_status }
    : { reviewer, comments, review_status };
  button.disabled = true;
  try {
    const response = await fetch(item.review_endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(body),
    });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || payload.message || `HTTP ${response.status}`);
    document.dispatchEvent(new CustomEvent("mhrn:research-review-completed", { detail: payload }));
    await refreshReview();
  } catch (error) {
    window.alert(`Review konnte nicht gespeichert werden: ${error.message || error}`);
  } finally {
    button.disabled = false;
  }
}

async function refreshReview() {
  if (currentArea !== "review") return;
  try {
    const inbox = await readJson("/api/research/reviews");
    renderReportOwnerDecisions(byId("report-owner-decisions"), inbox.report_owner_decisions);
    renderLocalDataReviews(byId("local-data-reviews"), inbox.local_data_reviews);
    byId("review-open-count").textContent = String(inbox.open ?? 0);
    byId("review-completed-count").textContent = String(inbox.completed ?? 0);
    const list = byId("review-inbox-list");
    const items = Array.isArray(inbox.items) ? inbox.items : [];
    list.innerHTML = items.length ? items.map(reviewItem).join("") : "<p>Keine offenen Review-Items.</p>";
    list.querySelectorAll("[data-review-path]").forEach((button) => button.addEventListener("click", () => {
      document.dispatchEvent(new CustomEvent("brain5d:open-file", { detail: { source: "research", path: button.dataset.reviewPath } }));
      selectRoute("files", "browse");
    }));
    list.querySelectorAll("[data-review-decision]").forEach((button) => button.addEventListener("click", () => {
      const card = button.closest("[data-review-index]");
      const item = items[Number(card?.dataset.reviewIndex)];
      if (card && item) submitReview(item, card, button);
    }));
  } catch (error) {
    renderReportOwnerDecisions(byId("report-owner-decisions"), null);
    renderLocalDataReviews(byId("local-data-reviews"), null);
    if (byId("review-inbox-list")) byId("review-inbox-list").textContent = `Nicht verfügbar: ${error.message}`;
  }
}
// â”€â”€ Generated actions â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
function bindGeneratedActions() {
  document.addEventListener("click", (event) => {
    const proxy = event.target.closest("[data-proxy]");
    if (proxy) document.querySelector(proxy.dataset.proxy)?.click();
    const jump = event.target.closest("[data-route-jump]");
    if (jump) {
      const [a, r] = jump.dataset.routeJump.split(":");
      selectRoute(a, r);
    }
    const file = event.target.closest("[data-review-file]");
    if (file) {
      document.dispatchEvent(new CustomEvent("brain5d:open-file", { detail: { source: "research", path: file.dataset.reviewFile } }));
      selectRoute("files", "browse");
    }
    const paper = event.target.closest("[data-paper-file]");
    if (paper) {
      const path = paper.dataset.paperFile;
      // Paper previews are modal, preserving the user's publication workspace.
      document.dispatchEvent(new CustomEvent("brain5d:open-file", { detail: { source: "research", path, popup: true } }));
    }
  });
  byId("appsettings-open-chat")?.addEventListener("click", () => {
    byId("chat-toggle")?.click();
    requestAnimationFrame(() => byId("chat-settings-toggle")?.click());
  });
  byId("review-copy-link")?.addEventListener("click", async (event) => {
    try {
      await navigator.clipboard.writeText(new URL("/review", location.href).href);
      event.currentTarget.textContent = "Kopiert";
    } catch (_) {
      event.currentTarget.textContent = "Kopieren fehlgeschlagen";
    }
  });
}

function addHoverInfo() {
  document.querySelectorAll("button, a, summary, input, select, textarea, [role='button'], [role='tab']").forEach((node) => {
    if (!node.title) {
      const text = (node.getAttribute("aria-label") || node.textContent || node.placeholder || "").trim().replace(/\s+/g, " ");
      if (text) node.title = text.slice(0, 220);
    }
  });
}

// â”€â”€ Public API â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
export function selectRoute(areaId, routeId = "overview", historyMode = "push") {
  const area = AREAS[areaId] || AREAS.dashboard;
  const route = area.routes.find(([id]) => id === routeId) || area.routes[0];
  currentArea = AREAS[areaId] ? areaId : "dashboard";
  currentRoute = route[0];
  const hash = routeHash(currentArea, currentRoute);
  if (historyMode !== "none" && (location.hash !== hash || historyMode === "replace")) {
    const depth = Number.isInteger(history.state?.mhrnDepth) ? history.state.mhrnDepth : 0;
    const method = historyMode === "replace" ? "replaceState" : "pushState";
    history[method]({ mhrnDepth: historyMode === "replace" ? depth : depth + 1 }, "", hash);
  }
  ensureContextNav(currentArea);
  applyRoute(currentArea, route);
  probeContracts(currentArea);
  if (currentArea === "settings") refreshSettings();
  if (currentArea === "review") refreshReview();
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify({ area: currentArea, route: currentRoute }));
  } catch (_) {}
}

function restore() {
  const linked = parseRouteHash(location.hash, AREAS);
  if (linked) return linked;
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "null");
    if (saved && AREAS[saved.area] && AREAS[saved.area].routes.some(([id]) => id === saved.route)) return saved;
  } catch (_) {}
  return { area: "dashboard", route: "overview" };
}

// The canonical router owns measured chrome insets; the retired router is not loaded.
function observeChromeInsets() {
  const topbar = document.querySelector(".topbar");
  const nav = document.querySelector(".brain5d-primary-nav");
  const footer = document.querySelector("#mhrn-global-status");
  const update = () => {
    const height = Math.ceil(topbar?.getBoundingClientRect().height || 0);
    const footerHeight = Math.ceil(footer?.getBoundingClientRect().height || 0);
    const mobile = window.matchMedia("(max-width:720px)").matches;
    const navHeight = mobile ? Math.ceil(nav?.getBoundingClientRect().height || 0) : 0;
    const style = document.documentElement.style;
    style.setProperty("--dashboard-topbar-height", `${height}px`);
    style.setProperty("--mhrn-footer-height", `${footerHeight}px`);
    style.setProperty("--mhrn-sticky-offset", `${height + navHeight + 12}px`);
  };
  update();
  if (typeof ResizeObserver === "function") {
    const observer = new ResizeObserver(update);
    [topbar, nav, footer].filter(Boolean).forEach(node => observer.observe(node));
    window.addEventListener("beforeunload", () => observer.disconnect(), { once: true });
  }
  window.addEventListener("resize", update);
}

export function initWorkspaceRouter() {
  if (routerInitialized) return;
  routerInitialized = true;
  ensureGeneratedWorkspaces();
  ensureNavigation();
  observeChromeInsets();
  Object.keys(AREAS).forEach((id) => {
    if (id !== "publication") {
      ensureOverview(id);
    }
    ensureContextNav(id);
  });
  hideLocalTabs();
  bindGeneratedActions();
  addHoverInfo();

  const saved = restore();
  selectRoute(saved.area, saved.route, "replace");
  const restoreLinkedRoute = () => {
    const linked = parseRouteHash(location.hash, AREAS);
    if (linked && (currentArea !== linked.area || currentRoute !== linked.route)) selectRoute(linked.area, linked.route, "none");
  };
  window.addEventListener("popstate", restoreLinkedRoute);
  window.addEventListener("hashchange", restoreLinkedRoute);
  initBeginnerMode(selectRoute);
  initCockpitOverview(selectRoute);
  initCockpitExperimentPlayer(selectRoute);
  initCentralResearch(selectRoute);

  // MutationObserver: re-apply visibility after DOM changes (e.g. dynamically loaded modules)
  let observerRunning = false;
  const observer = new MutationObserver(() => {
    if (observerRunning) return;
    observerRunning = true;
    requestAnimationFrame(() => {
      hideLocalTabs();
      addHoverInfo();
      Object.keys(AREAS).forEach(ensureContextNav);
      // Reconcile current route visibility — dynamically added panels get hidden if not for this route
      reconcileRouteVisibility(currentArea, currentRoute);
      observerRunning = false;
    });
  });
  observer.observe(document.querySelector("main") || document.body, { childList: true, subtree: true });

  refreshTimer = window.setInterval(() => {
    if (document.hidden) return;
    probeContracts(currentArea);
    if (currentArea === "settings") refreshSettings();
    if (currentArea === "review") refreshReview();
  }, 30000);

  window.addEventListener("beforeunload", () => refreshTimer && clearInterval(refreshTimer), { once: true });

  window.MHRNWorkspaceArchitecture = {
    selectRoute, areas: AREAS, refreshContracts: probeContracts,
    navigationEntries: COCKPIT.entries, groups: COCKPIT.groups, openGroup, cockpitQuestionEntries, focusCockpitQuestion,
    back: () => history.state?.mhrnDepth > 0 ? history.back() : selectRoute("dashboard", "overview", "replace"),
  };
}
