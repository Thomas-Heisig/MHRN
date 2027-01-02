"use strict";

import { initBeginnerFlow } from "./beginner-flow.js";

// A presentation preference, not the operator/experiment mode or an authorization.
const STORAGE_KEY = "mhrn-dashboard-view-v1";
const FRESH_MS = 30_000;
const STRINGS = Object.freeze({
  mode: ["Dashboard-Ansicht", "Dashboard view"],
  beginner: ["Einsteiger", "Beginner"],
  expert: ["Experte", "Expert"],
  navigation: ["Einstiegsnavigation", "Beginner navigation"],
  start: ["Start", "Start"],
  read: ["Einfach erklärt", "Plain-language guide"],
  research: ["Forschungsstand", "Research progress"],
  software: ["Software & Prüfungen", "Software & checks"],
  title: ["MHRN verstehen – Schritt für Schritt", "Understand MHRN, step by step"],
  intro: ["MHRN ist eine Forschungssoftware für simulierte neuronale Netze. Hier erfährst du, was das Modell macht, wie Versuche aufgebaut werden und welche Ergebnisse tatsächlich belegt sind.", "MHRN is research software for simulated neural networks. Learn what the model does, how experiments are designed and which results are actually supported."],
  boundary: ["Diese Einstiegsansicht ändert nur die Darstellung. Das Tutorial startet keinen Versuch, ändert keine Parameter und erteilt keine Freigabe. Alle bisherigen Werkzeuge findest du jederzeit in der Expertenansicht.", "This beginner view only changes presentation. The tutorial starts no experiment, changes no parameters and grants no authorization. All existing tools remain available in expert view."],
  status: ["Aktueller Systemstatus", "Current system status"],
  statusWaiting: ["Warte auf Werte vom laufenden System.", "Waiting for values from the running system."],
  statusStale: ["Letzte Werte veraltet oder nicht verfügbar. Keine Freigabe ableiten.", "Last values are stale or unavailable. Do not infer authorization."],
  statusTime: ["Letzter Runtime-Abruf", "Last runtime fetch"],
  gateTime: ["Letzter Gate-Abruf", "Last gate fetch"],
  runtime: ["Laufzustand", "Runtime state"],
  ci: ["Softwareprüfungen (CI)", "Software checks (CI)"],
  gate: ["Wissenschaftliches Gate", "Scientific gate"],
  release: ["Veröffentlichungsreife", "Release readiness"],
  gateDetails: ["Prüfungen im Detail", "Check details"],
  replay: ["Gespeicherte Messdaten ansehen", "Explore recorded measurements"],
  replayHint: ["Die Live-Ansicht oben bleibt ohne neue Messwerte still. Hier kannst du den vorhandenen Experiment-Player öffnen und tatsächlich gespeicherte Laufdatensätze auswählen und wiedergeben. Das startet keinen Versuch; die Wiedergabe belegt weder Lernen noch wissenschaftliche Evidenz.", "The live view above remains still without new samples. Open the existing experiment player here to select and replay genuinely recorded run records. This starts no experiment and does not establish learning or scientific evidence."],
  tutorial: ["Dein Einstieg in drei Schritten", "Your introduction in three steps"],
  first: ["MHRN verstehen", "Understand MHRN"],
  firstText: ["Ein Neuron ist hier ein Rechenmodell. Ein Spike ist ein kurzes Signal. Verbindungen geben Signale weiter; Rückkopplung kann sie länger im Netzwerk halten. Eine geregelte Aktivität ist noch kein Nachweis von Lernen oder Bewusstsein.", "A neuron here is a computational model. A spike is a brief signal. Connections pass signals onwards; feedback can keep them circulating. Regulated activity does not establish learning or consciousness."],
  second: ["Erster Versuch – als Lesebeispiel", "First experiment — a walkthrough"],
  secondText: ["Die Frage: Erreicht ein kurzer Impuls weitere Neuronen? Vergleiche einen Lauf mit und einen Lauf ohne Rückkopplung. Halte Startzustand, Eingangssignal, Dauer und Zufallsstartwerte gleich. Beobachte Anzahl der Spikes und Zeitpunkt der Antwort. Dieses Beispiel ist eine Anleitung, kein aktueller Versuch und kein Messwert.", "The question: does a brief impulse reach other neurons? Compare a run with feedback to one without it. Keep starting state, input, duration and random seeds the same. Observe spike counts and response timing. This is a walkthrough, not a current experiment or measured result."],
  third: ["Ergebnisse verstehen", "Understand results"],
  thirdText: ["Ein Lauf liefert Rohdaten (DATA). Prüfe zuerst Methode, Kontrollgruppe und mögliche Fehler. Erst ein eigener Review bewertet die Aussagekraft; DATA oder eine KI-Zusammenfassung allein sind kein Evidenznachweis. Bestandene Softwaretests zeigen technische Eigenschaften, nicht eigenständiges Lernen.", "A run produces raw data (DATA). First inspect the method, control group and potential errors. Only a separate review assesses the strength of the result; DATA or an AI summary alone are not evidence. Passing software tests shows technical properties, not autonomous learning."],
  previous: ["Zurück", "Previous"],
  next: ["Weiter", "Next"],
  step: ["Schritt", "Step"],
  of: ["von", "of"],
  expertLab: ["Im Expertenmodus zum Experiment-Labor", "Open experiment lab in expert view"],
  expertLabHint: ["Öffnet nur das vorhandene Labor. Starte dort nichts, bevor Protokoll und Freigaben geklärt sind.", "Only opens the existing lab. Do not start anything there until the protocol and authorizations are settled."],
  paths: ["Drei geführte Lesewege", "Three guided reading paths"],
  pathScience: ["Ich möchte die Forschung verstehen", "I want to understand the research"],
  pathScienceText: ["Beginne mit der einfachen Erklärung, lies dann die Arbeit und prüfe den aktuellen Forschungsstand.", "Start with the plain-language guide, then read the work and check research progress."],
  manuscript: ["Wissenschaftliche Arbeit", "Scientific work"],
  pathSoftware: ["Ich möchte die Software verstehen", "I want to understand the software"],
  pathSoftwareText: ["Hier findest du den Systemzustand, die technische Entwicklung und den aktuellen Prüfstand. Das ist getrennt von wissenschaftlichen Ergebnissen.", "Here you find system information, engineering progress and current checks, separate from scientific results."],
  system: ["Systeminformationen", "System information"],
  development: ["Entwicklungsstand", "Development progress"],
  pathLimits: ["Ich möchte die Grenzen verstehen", "I want to understand the limitations"],
  pathLimitsText: ["Prüfe Methoden, Ethik und Evidenzgrenzen. Offene Forschungsfragen und negative Befunde sind wichtige Ergebnisse der Arbeit; technische Reife ist kein wissenschaftlicher Durchbruch.", "Review methods, ethics and the limits of evidence. Open research questions and negative findings matter; technical maturity is not a scientific breakthrough."],
  method: ["Methoden & Ethik", "Methods & ethics"],
  scientific: ["Wissenschaftlicher Prüfstand", "Scientific verification"],
  detailed: ["Du siehst eine vorhandene Fachansicht. Mit Start gelangst du zum Tutorial; Experte zeigt wieder alle Menüs.", "This is an existing detailed view. Start returns to the tutorial; Expert restores all menus."],
});
const STATES = Object.freeze({
  unknown: ["Unbekannt", "Unknown"], idle: ["Inaktiv", "Idle"], running: ["Läuft", "Running"],
  paused: ["Pausiert", "Paused"], stopped: ["Gestoppt", "Stopped"],
  passed: ["Bestanden", "Passed"], failed: ["Fehlgeschlagen", "Failed"], error: ["Fehler", "Error"],
  stale: ["Nicht aktuell bestätigt", "Not confirmed for current source"],
  pending: ["Ausstehend", "Pending"], blocked: ["Blockiert", "Blocked"],
  ready: ["Bereit", "Ready"], not_ready: ["Nicht bereit", "Not ready"],
});
let initialized = false;
let mode = "expert";
let currentStep = 0;
let lastStatus = null;
let statusAt = 0;
const steps = ["first", "second", "third"];
const byId = id => document.getElementById(id);
const language = () => document.documentElement.lang === "de" ? 0 : 1;
const word = key => STRINGS[key]?.[language()] ?? key;
const badge = value => STATES[String(value ?? "unknown").toLowerCase()]?.[language()] ?? STATES.unknown[language()];
const copy = (key, tag = "span") => `<${tag} data-beginner-text="${key}"></${tag}>`;
const route = (key, target) => `<button type="button" data-beginner-route="${target}">${copy(key)}</button>`;
const renderText = root => {
  root.querySelectorAll("[data-beginner-text]").forEach(node => { node.textContent = word(node.dataset.beginnerText); });
  root.querySelectorAll("[data-beginner-label]").forEach(node => { node.setAttribute("aria-label", word(node.dataset.beginnerLabel)); });
};

function restoreMode() {
  try { return localStorage.getItem(STORAGE_KEY) === "beginner" ? "beginner" : "expert"; }
  catch (_) { return "expert"; }
}
function onHub() {
  return document.body.dataset.currentArea === "dashboard" && document.body.dataset.currentRoute === "overview";
}
function refreshPresentation() {
  const active = mode === "beginner";
  const home = active && onHub();
  document.body.dataset.dashboardView = mode;
  document.body.dataset.beginnerHome = String(home);
  byId("mhrn-beginner-nav").hidden = !active;
  byId("mhrn-beginner-hub").hidden = !home;
  byId("mhrn-beginner-detail-note").hidden = !active || home;
  byId("mhrn-view-mode").querySelectorAll("[data-dashboard-view-choice]").forEach(button => {
    button.setAttribute("aria-pressed", String(button.dataset.dashboardViewChoice === mode));
  });
  byId("mhrn-beginner-nav").querySelectorAll("[data-beginner-route]").forEach(button => {
    const current = `${document.body.dataset.currentArea}/${document.body.dataset.currentRoute}` === button.dataset.beginnerRoute;
    if (current) button.setAttribute("aria-current", "page");
    else button.removeAttribute("aria-current");
  });
  paintStatus();
  window.dispatchEvent(new CustomEvent("mhrn:beginner-presentation"));
}

function paintStep({ focus = false } = {}) {
  byId("mhrn-beginner-step-count").textContent = `${word("step")} ${currentStep + 1} ${word("of")} ${steps.length}`;
  byId("mhrn-beginner-previous").disabled = currentStep === 0;
  byId("mhrn-beginner-next").disabled = currentStep === steps.length - 1;
  byId("mhrn-beginner-hub").querySelectorAll("[data-beginner-step]").forEach((panel, i) => { panel.hidden = i !== currentStep; });
  byId("mhrn-beginner-hub").querySelectorAll("[data-beginner-step-choice]").forEach((button, i) => {
    if (i === currentStep) button.setAttribute("aria-current", "step");
    else button.removeAttribute("aria-current");
  });
  if (focus) byId(`mhrn-beginner-step-${currentStep}`).querySelector("h3").focus();
}

function paintStatus() {
  if (!byId("mhrn-beginner-status-time")) return;
  const fresh = lastStatus && statusAt > 0 && Date.now() >= statusAt && Date.now() - statusAt <= FRESH_MS;
  const status = fresh ? lastStatus.status : null;
  const gateObservedAt = lastStatus?.gateObservedAt;
  const gateFresh = Number.isFinite(gateObservedAt) && gateObservedAt > 0 && Date.now() >= gateObservedAt && Date.now() - gateObservedAt <= FRESH_MS;
  const gate = gateFresh ? lastStatus.gate : null;
  const freeze = gate?.source_freeze;
  const ci = gate?.ci_status;
  const exact = Boolean(freeze?.current_commit && freeze.tested_commit === freeze.current_commit && ci?.head_sha === freeze.current_commit && !freeze.stale_reason && freeze.expected_tree_digest && freeze.expected_tree_digest === freeze.current_tree_digest);
  // Reuse the status bar's source-binding condition; never treat old CI as current.
  const values = {
    runtime: status?.runtime && Object.hasOwn(status.runtime,"observation_controller_state")
      ? status.runtime.observation_controller_state : status?.runtime?.controller_state || status?.runtime?.state || status?.status,
    ci: exact ? ci.status : ci?.head_sha ? "stale" : "unknown",
    gate: freeze?.stale_reason ? "stale" : gate?.scientific_gate?.overall,
    release: gate?.release_readiness?.overall,
  };
  for (const [key, value] of Object.entries(values)) {
    const node = byId(`mhrn-beginner-status-${key}`);
    node.textContent = badge(value);
  }
  const stamp = at => new Date(at).toLocaleTimeString(language() === 0 ? "de-DE" : "en-US");
  const runtimeText = fresh
    ? `${word("statusTime")}: ${stamp(statusAt)}`
    : `${word("statusTime")}: ${word(statusAt ? "statusStale" : "statusWaiting")}`;
  const gateText = `${word("gateTime")}: ${gateFresh ? stamp(gateObservedAt) : word(gateObservedAt ? "statusStale" : "statusWaiting")}`;
  byId("mhrn-beginner-status-time").textContent = `${runtimeText} · ${gateText}`;
}

function renderLanguage() {
  renderText(byId("mhrn-view-mode"));
  renderText(byId("mhrn-beginner-nav"));
  renderText(byId("mhrn-beginner-hub"));
  byId("mhrn-beginner-detail-note").textContent = word("detailed");
  paintStep();
  paintStatus();
}

export function initBeginnerMode(selectRoute) {
  if (initialized) return;
  const tools = document.querySelector(".topbar-right");
  const main = document.querySelector("main");
  if (!tools || !main) return;
  initialized = true;
  mode = restoreMode();
  tools.insertAdjacentHTML("afterbegin", `<div id="mhrn-view-mode" role="group" data-i18n-skip data-beginner-label="mode"><button type="button" data-dashboard-view-choice="beginner" aria-pressed="false">${copy("beginner")}</button><button type="button" data-dashboard-view-choice="expert" aria-pressed="true">${copy("expert")}</button></div>`);
  main.insertAdjacentHTML("afterbegin", `<nav id="mhrn-beginner-nav" data-i18n-skip data-beginner-label="navigation" hidden>${route("start", "dashboard/overview")}${route("read", "publication/overview")}${route("research", "science/overview")}${route("software", "release/overview")}</nav><p id="mhrn-beginner-detail-note" data-i18n-skip hidden></p>
  <section id="mhrn-beginner-hub" data-i18n-skip aria-labelledby="mhrn-beginner-title" hidden>
    <header><h2 id="mhrn-beginner-title" tabindex="-1">${copy("title")}</h2><p>${copy("intro")}</p></header>
    <p class="mhrn-beginner-boundary">${copy("boundary")}</p>
    <section aria-labelledby="mhrn-beginner-status-title" class="mhrn-beginner-panel">
      <h3 id="mhrn-beginner-status-title">${copy("status")}</h3><p id="mhrn-beginner-status-time"></p>
      <dl class="mhrn-beginner-status-grid">${["runtime", "ci", "gate", "release"].map(key => `<div><dt>${copy(key)}</dt><dd id="mhrn-beginner-status-${key}"></dd></div>`).join("")}</dl>
      ${route("gateDetails", "release/gate")}
    </section>
    <section id="mhrn-beginner-flow" aria-labelledby="mhrn-beginner-flow-title" class="mhrn-beginner-panel"></section>
    <section aria-labelledby="mhrn-beginner-tutorial-title" class="mhrn-beginner-panel">
      <h3 id="mhrn-beginner-tutorial-title">${copy("tutorial")}</h3><p id="mhrn-beginner-step-count" aria-live="polite"></p>
      <ol class="mhrn-beginner-step-list">${steps.map((key, index) => `<li><button type="button" data-beginner-step-choice="${index}" aria-controls="mhrn-beginner-step-${index}">${copy(key)}</button></li>`).join("")}</ol>
      ${steps.map((key, index) => `<article id="mhrn-beginner-step-${index}" data-beginner-step hidden><h3 tabindex="-1">${copy(key)}</h3><p>${copy(`${key}Text`)}</p></article>`).join("")}
      <div class="mhrn-beginner-actions"><button id="mhrn-beginner-previous" type="button">${copy("previous")}</button><button id="mhrn-beginner-next" type="button">${copy("next")}</button></div>
      <div class="mhrn-beginner-lab"><p>${copy("expertLabHint")}</p><button id="mhrn-beginner-expert-lab" type="button">${copy("expertLab")}</button></div>
    </section>
    <details id="mhrn-beginner-replay" class="mhrn-beginner-panel"><summary>${copy("replay")}</summary><p>${copy("replayHint")}</p><div id="mhrn-beginner-replay-mount"></div></details>
    <section aria-labelledby="mhrn-beginner-path-title">
      <h3 id="mhrn-beginner-path-title">${copy("paths")}</h3>
      <div class="mhrn-beginner-paths">
        <article class="mhrn-beginner-panel"><h4>${copy("pathScience")}</h4><p>${copy("pathScienceText")}</p><ol><li>${route("read", "publication/overview")}</li><li>${route("manuscript", "publication/reader")}</li><li>${route("research", "science/overview")}</li></ol></article>
        <article class="mhrn-beginner-panel"><h4>${copy("pathSoftware")}</h4><p>${copy("pathSoftwareText")}</p><ol><li>${route("system", "dashboard/sysinfo")}</li><li>${route("development", "release/development")}</li><li>${route("gateDetails", "release/gate")}</li></ol></article>
        <article class="mhrn-beginner-panel"><h4>${copy("pathLimits")}</h4><p>${copy("pathLimitsText")}</p><ol><li>${route("method", "review/method")}</li><li>${route("scientific", "release/science")}</li></ol></article>
      </div>
    </section>
  </section>`);

  // User-triggered view/navigation changes reset the scroll position after the layout
  // and focus a real heading, never a hidden expert control. Polls do not scroll.
  function beginAtTop(focusTarget) {
    requestAnimationFrame(() => {
      window.scrollTo({top: 0, left: 0, behavior: "instant"});
      const target = focusTarget?.();
      if (target && target.getClientRects().length) target.focus({preventScroll: true});
    });
  }
  function setMode(next) {
    if (next !== "beginner" && next !== "expert") return;
    mode = next;
    try { localStorage.setItem(STORAGE_KEY, next); } catch (_) {}
    refreshPresentation();
  }
  byId("mhrn-view-mode").addEventListener("click", event => {
    const button = event.target.closest("[data-dashboard-view-choice]");
    if (!button || button.dataset.dashboardViewChoice === mode) return;
    setMode(button.dataset.dashboardViewChoice);
    if (mode === "beginner") {
      selectRoute("dashboard", "overview");
      // Closing the old mobile menu is presentation-only; never toggle runtime controls.
      document.querySelector(".brain5d-primary-nav")?.classList.remove("cockpit-menu-open");
      byId("mhrn-menu-toggle")?.setAttribute("aria-expanded", "false");
      beginAtTop(() => byId("mhrn-beginner-title"));
    } else {
      beginAtTop(() => byId("mhrn-view-mode").querySelector('[data-dashboard-view-choice="expert"]'));
    }
  });
  for (const host of [byId("mhrn-beginner-nav"), byId("mhrn-beginner-hub")]) {
    host.addEventListener("click", event => {
      const button = event.target.closest("[data-beginner-route]");
      if (!button) return;
      const [area, target] = button.dataset.beginnerRoute.split("/");
      selectRoute(area, target);
      // A reading-path button in the hub will disappear on navigation. Keep focus
      // at a stable beginner navigation control instead of a hidden element.
      if (area === "dashboard" && target === "overview") beginAtTop(() => byId("mhrn-beginner-title"));
      else beginAtTop(() => byId("mhrn-beginner-nav").querySelector("button[aria-current=page]") || byId("mhrn-beginner-nav").querySelector("button"));
    });
  }
  const choose = index => { currentStep = Math.max(0, Math.min(steps.length - 1, index)); paintStep({ focus: true }); };
  byId("mhrn-beginner-previous").addEventListener("click", () => choose(currentStep - 1));
  byId("mhrn-beginner-next").addEventListener("click", () => choose(currentStep + 1));
  byId("mhrn-beginner-hub").querySelectorAll("[data-beginner-step-choice]").forEach(button => button.addEventListener("click", () => choose(Number(button.dataset.beginnerStepChoice))));
  byId("mhrn-beginner-expert-lab").addEventListener("click", () => {
    setMode("expert");
    selectRoute("science", "experiments");
    beginAtTop(() => byId("mhrn-view-mode").querySelector('[data-dashboard-view-choice="expert"]'));
  });
  window.addEventListener("mhrn:route", refreshPresentation);
  document.addEventListener("mhrn:language-change", renderLanguage);
  window.addEventListener("mhrn:global-status", ({ detail }) => {
    lastStatus = detail || null;
    statusAt = Number.isFinite(lastStatus?.statusObservedAt) && lastStatus.statusObservedAt > 0 ? lastStatus.statusObservedAt : 0;
    if (mode === "beginner") paintStatus();
  });
  const timer = setInterval(() => { if (mode === "beginner" && !document.hidden) paintStatus(); }, 5000);
  document.addEventListener("visibilitychange", () => { if (mode === "beginner" && !document.hidden) paintStatus(); });
  window.addEventListener("beforeunload", () => clearInterval(timer), { once: true });
  initBeginnerFlow();
  renderLanguage();
  refreshPresentation();
}
