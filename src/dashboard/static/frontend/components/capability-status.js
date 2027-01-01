import { apiGet } from "../core/api.js";
import { ciPresentation } from "../core/ci-presentation.js";
import { registerEvidenceBadge } from "./evidence-badge.js";

const ROOT = "capability-status";
const SOURCES = ["/api/embodiment/sensors", "/api/embodiment/gateways", "/api/cognition/status"];
let installed = false, inFlight = false, seenAt = 0;
const byId = id => document.getElementById(id);
const badge = (node, status, source) => { node.setAttribute("status", status); node.setAttribute("source", source); };
const text = (id, value) => { const element = byId(id); if (element) element.textContent = value; };
const readableState = value => typeof value === "string" && value ? value : "unbekannt";

export function summarizeCapabilities(sensors, gateways, cognition) {
  const s = Array.isArray(sensors?.sensors) ? sensors.sensors : null;
  const g = Array.isArray(gateways?.gateways) ? gateways.gateways : null;
  const count = s && s.every(item => typeof item?.enabled === "boolean") ? s.filter(item => item.enabled).length : null;
  return {
    sensors: s ? `${count === null ? "unbekannt" : count} / ${s.length} aktiviert` : "Nicht verfügbar",
    gateways: g ? (g.length ? g.map(item => readableState(item.state)).join(", ") : "Keine registriert") : "Nicht verfügbar",
    cognition: cognition?.available === true ? "Verfügbar (laut Backend)" : cognition?.available === false ? "Nicht verfügbar" : "Unbekannt",
    observed: [s !== null, g !== null, typeof cognition?.available === "boolean"],
  };
}

function visibility() {
  const group = document.body.dataset.currentGroup;
  const panel = byId(ROOT), sandbox = byId("capability-sandbox");
  if (panel) panel.hidden = group !== "being";
  if (sandbox) sandbox.hidden = group !== "playground";
  if (group === "being" && Date.now() - seenAt > 30000) refresh().catch(() => {});
}

async function refresh(force = false) {
  if (inFlight || document.hidden || document.body.dataset.currentGroup !== "being" || (!force && Date.now()-seenAt < 30000)) return;
  inFlight = true;
  try {
    const results = await Promise.allSettled(SOURCES.map(apiGet));
    const result = summarizeCapabilities(...results.map(r => r.status === "fulfilled" ? r.value : null));
    text("capability-sensors",result.sensors);text("capability-gateways",result.gateways);text("capability-cognition",result.cognition);
    result.observed.forEach((observed,i)=>badge(byId(`capability-badge-${i}`),observed?"live":"unknown",SOURCES[i]));
    text("capability-observed-at",`Letzter Abruf: ${new Date().toLocaleTimeString("de-DE")}. Verfügbarkeit ist keine Autorisierung oder Evidenz.`);
    seenAt=Date.now();
  } finally { inFlight=false; }
}

function provenance(event) {
  const gate = event.detail?.gate;
  const ci = ciPresentation(gate);
  const current = gate?.source_freeze?.current_commit;
  const tested = ci.testedCommit;
  text("capability-current-commit", typeof current === "string" && /^[a-f0-9]{40}$/i.test(current) ? current.slice(0,12) : "unbekannt");
  text("capability-tested-commit", typeof tested === "string" && /^[a-f0-9]{40}$/i.test(tested) ? tested.slice(0,12) : "unbekannt");
  badge(byId("capability-ci"), ci.sourceStatus === "passed" ? "gate-pass" : ci.sourceStatus === "stale" ? "stale" : "unknown", "/api/gate/status (Quell-CI, nicht Release)");
  text("capability-release", gate?.release_readiness?.ready === true && gate?.release_readiness?.overall === "ready" ? "Release-Reife gemeldet (keine Veröffentlichung)" : gate?.release_readiness ? "Release nicht freigegeben" : "Release-Reife unbekannt");
  text("capability-gate-observed", Number.isFinite(event.detail?.gateObservedAt) && event.detail.gateObservedAt > 0 ? new Date(event.detail.gateObservedAt).toLocaleTimeString("de-DE") : "Abrufzeit unbekannt");
}

export function initCapabilityStatus(selectRoute) {
  if (installed) return;
  const main=document.querySelector("main"); const nav=byId("mhrn-cockpit-context");
  if (!main || !nav) return;
  installed=true;registerEvidenceBadge();
  nav.insertAdjacentHTML("afterend",`<aside class="provenance-bar" id="capability-provenance" aria-label="Quellstand und Freigabe"><span class="provenance-bar__item">HEAD <span class="commit-pin" id="capability-current-commit">unbekannt</span></span><span class="provenance-bar__item">Geprüft <span class="commit-pin" id="capability-tested-commit">unbekannt</span></span><x-evidence-badge id="capability-ci" status="unknown" source="/api/gate/status"></x-evidence-badge><span id="capability-release">Release-Reife unbekannt</span><span id="capability-gate-observed">Abrufzeit unbekannt</span></aside>
  <aside class="sandbox-frame" id="capability-sandbox" hidden><x-evidence-badge status="not-evid" source="Playground-Vertrag"></x-evidence-badge><p>Werkstatt: Explorative Beobachtungen sind keine wissenschaftliche Evidenz. Registrierte Forschung bleibt getrennt.</p><button type="button" id="capability-model-jump">Modell-Praxis öffnen</button></aside>
  <section class="section-card" id="capability-status" hidden aria-label="Körper und Umwelt Status"><header class="section-card__header"><h2 class="section-card__title">Verfügbarkeit: Körper, Sinne, Kognition</h2><button type="button" id="capability-refresh">Aktualisieren</button></header><div class="section-card__body"><article class="stat-tile"><span class="stat-tile__label">Sensoren</span><strong class="stat-tile__value" id="capability-sensors">Unbekannt</strong><x-evidence-badge id="capability-badge-0" status="unknown"></x-evidence-badge><a href="#mhrn/old/wesen-connections">Sensoren & Verbindungen</a></article><article class="stat-tile"><span class="stat-tile__label">Neuronale Gateways</span><strong class="stat-tile__value" id="capability-gateways">Unbekannt</strong><x-evidence-badge id="capability-badge-1" status="unknown"></x-evidence-badge><a href="#mhrn/old/wesen-gateways">Gateway-Details</a></article><article class="stat-tile"><span class="stat-tile__label">Kognition</span><strong class="stat-tile__value" id="capability-cognition">Unbekannt</strong><x-evidence-badge id="capability-badge-2" status="unknown"></x-evidence-badge><a href="#mhrn/old/wesen-cognition">Kognitionsstatus</a></article></div><footer class="provenance-bar" id="capability-observed-at">Backend-Status noch nicht abgerufen.</footer></section>`);
  byId("capability-refresh").addEventListener("click",()=>refresh(true).catch(()=>{}));
  byId("capability-model-jump").addEventListener("click",()=>{
    // This is a view-only shortcut to the existing combined registered/practice workspace.
    selectRoute("science","experiments");
    requestAnimationFrame(()=>requestAnimationFrame(()=>{
      if(document.body.dataset.currentArea==="science"&&document.body.dataset.currentRoute==="experiments") document.querySelector('[data-lab-mode="model"]')?.click();
    }));
  });
  window.addEventListener("mhrn:route",visibility);
  window.addEventListener("mhrn:global-status",provenance);
  document.addEventListener("visibilitychange",visibility);
  setInterval(()=>{
    if(document.body.dataset.currentGroup!=="being"||document.hidden)return;
    if(seenAt&&Date.now()-seenAt>60000)SOURCES.forEach((source,i)=>badge(byId(`capability-badge-${i}`),"stale",source));
    if(Date.now()-seenAt>30000)refresh().catch(()=>{});
  },5000);
  visibility();
}
