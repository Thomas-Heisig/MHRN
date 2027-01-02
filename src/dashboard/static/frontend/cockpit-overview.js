/** Read-only overview: reuses existing status event and fixed server projections. */
import { ciPresentation } from "./core/ci-presentation.js";
import { projectRuntime } from "../runtime-status.js";
const UNKNOWN = "Nicht verfügbar";
const TTL = 60_000;
let lastLoaded = 0;
let loading = false;
let questions = null;
let hypotheses = null;
let lastStatusAt = 0;
let samples = [];
let sampleGeneration = null;
let page = 0;
const byId = (id) => document.getElementById(id);
const display = (value) => value === undefined || value === null || value === "" ? UNKNOWN : String(value);
const number = (value) => typeof value === "number" && Number.isFinite(value) ? String(value) : UNKNOWN;
function text(id, value) { const el=byId(id); if (el && el.textContent !== value) el.textContent=value; }
function linkButton(area, route, label) { return `<button type="button" data-cockpit-jump="${area}/${route}">${label}</button>`; }

function mount(selectRoute) {
  const dashboard = document.querySelector('[data-area-overview="dashboard"]');
  if (!dashboard || byId("cockpit-summary")) return;
  const section = document.createElement("section"); section.id="cockpit-summary";
  section.innerHTML = `<header class="cockpit-intro">
    <div><span class="workspace-kicker">MHRN / RESEARCH CONTROL CENTER</span><h2>Forschungscockpit</h2><p>Eine Umgebung für neuronale Simulation, Experimente, Review und Betrieb.</p><div class="cockpit-intro-actions">${linkButton("science","experiments","Experiment-Labor öffnen")}${linkButton("science","overview","Forschungsprogramm")}</div></div>
    <div class="cockpit-hero-art"><svg viewBox="0 0 360 170" role="img" aria-label="Schematic illustration, not measurement data"><defs><radialGradient id="hero-halo"><stop stop-color="currentColor" stop-opacity=".24"/><stop offset="1" stop-color="currentColor" stop-opacity="0"/></radialGradient></defs><circle cx="185" cy="85" r="85" fill="url(#hero-halo)"/><g fill="none" stroke="currentColor" stroke-opacity=".48" stroke-width="1.25"><path d="M25 42 100 80 185 85 260 30 330 65M25 125 100 80 155 145 185 85 260 133 330 65M25 42 155 145M100 80 260 30M155 145 260 133M260 30 260 133"/><circle cx="185" cy="85" r="46" stroke-dasharray="3 7"/><circle cx="185" cy="85" r="69" stroke-dasharray="2 10"/></g><g fill="currentColor"><circle cx="25" cy="42" r="4"/><circle cx="25" cy="125" r="4"/><circle cx="100" cy="80" r="7"/><circle cx="155" cy="145" r="5"/><circle cx="185" cy="85" r="11"/><circle cx="260" cy="30" r="5"/><circle cx="260" cy="133" r="6"/><circle cx="330" cy="65" r="5"/></g></svg><span>SCHEMATISCHE ILLUSTRATION · KEINE MESSDATEN</span></div>
    <div class="cockpit-refresh-box"><span id="cockpit-runtime-freshness">Noch kein beobachteter Stand</span><button type="button" id="cockpit-refresh">↻ Status aktualisieren</button></div>
  </header>
  <section class="cockpit-workspaces" aria-label="Arbeitsumgebung"><header><div><span class="workspace-kicker">ARBEITSBEREICHE</span><h3>Vom Modell zum überprüfbaren Befund</h3><p>Die Kacheln öffnen bestehende Funktionen. Sie lösen keine Experimente aus.</p></div><span class="cockpit-quiet-label">6 Wege · 1 Forschungsumgebung</span></header>
    <div class="cockpit-path-grid">
      <button type="button" data-cockpit-jump="old/science-network"><span class="path-icon" aria-hidden="true">⌁</span><strong>Simulation & Lernen</strong><small>Netzwerk, Zellmodelle, Plastizität</small><span class="path-arrow" aria-hidden="true">→</span></button>
      <button type="button" data-cockpit-jump="wesen/overview"><span class="path-icon" aria-hidden="true">◎</span><strong>Körper & Umwelt</strong><small>Sensorik, Signale, Kognition</small><span class="path-arrow" aria-hidden="true">→</span></button>
      <button type="button" data-cockpit-jump="science/overview"><span class="path-icon" aria-hidden="true">◉</span><strong>Forschung</strong><small>Fragen, Protokolle, Experimente</small><span class="path-arrow" aria-hidden="true">→</span></button>
      <button type="button" data-cockpit-jump="review/overview"><span class="path-icon" aria-hidden="true">✓</span><strong>Prüfung & Grenzen</strong><small>Review, Evidenz, Gates</small><span class="path-arrow" aria-hidden="true">→</span></button>
      <button type="button" data-cockpit-jump="playground/overview" class="path-sandbox"><span class="path-icon" aria-hidden="true">◇</span><strong>Werkstatt</strong><small>PAN, Feedback, explorative Modelle</small><span class="path-arrow" aria-hidden="true">→</span></button>
      <button type="button" data-cockpit-jump="control/overview"><span class="path-icon" aria-hidden="true">⚙</span><strong>Betrieb & Bestand</strong><small>Steuerung, Daten, Profile, Dateien</small><span class="path-arrow" aria-hidden="true">→</span></button>
    </div><p class="cockpit-method-note">Technischer Betrieb ≠ wissenschaftliche Evidenz. Ergebnisse, Freigaben und Interpretationen bleiben getrennt.</p>
  </section>
  <div class="cockpit-summary-grid">
    <article class="cockpit-metric" data-kind="runtime"><div class="cockpit-label"><span class="cockpit-metric-icon" aria-hidden="true">⌁</span> Runtime</div><h3 id="cockpit-runtime-state">${UNKNOWN}</h3><dl><dt>Tick</dt><dd id="cockpit-tick">-</dd><dt>Neuronen</dt><dd id="cockpit-neurons">-</dd><dt>Spikes im letzten Tick</dt><dd id="cockpit-spikes">-</dd><dt>Wandzeit, Ticks/s</dt><dd id="cockpit-hz">-</dd><dt>Simulations-dt</dt><dd id="cockpit-dt">-</dd><dt>Betriebsmodus</dt><dd id="cockpit-mode">-</dd></dl><small>Quelle: /api/status · Abrufzeit, keine Sensorzeit</small>${linkButton("old","control-runtime","Runtime-Steuerung →")}</article>
    <article class="cockpit-metric" data-kind="research"><div class="cockpit-label"><span class="cockpit-metric-icon" aria-hidden="true">◉</span> Forschung</div><h3 id="cockpit-rq-count">${UNKNOWN}</h3><dl><dt>RQs mit abgeschlossenen Laufdatensätzen</dt><dd id="cockpit-data-count">-</dd><dt>Mit EVID-Verweisen</dt><dd id="cockpit-evid-count">-</dd><dt>Manifest-Scan</dt><dd id="cockpit-scan">-</dd></dl><div class="cockpit-progress"><label for="cockpit-rq-progress">Laufabdeckung (nicht EVID)</label><progress id="cockpit-rq-progress" max="1"></progress><span id="cockpit-rq-progress-label">Unbekannt</span></div><small>Quelle: Workflow-Katalog. EVID-Verweis ≠ bestätigte Evidenz.</small>${linkButton("science","overview","Alle Forschungsfragen →")}</article>
    <article class="cockpit-metric" data-kind="review"><div class="cockpit-label"><span class="cockpit-metric-icon" aria-hidden="true">✓</span> Review</div><h3 id="cockpit-review-count">${UNKNOWN}</h3><p>Offene menschliche Prüfungen; AI-Ausgaben bleiben Interpretationen.</p><p id="cockpit-local-review-count">Lokale DATA-Reviews: unbekannt</p><small>Quelle: /api/research/reviews</small>${linkButton("review","inbox","Review Inbox →")}</article>
    <article class="cockpit-metric" data-kind="gate"><div class="cockpit-label"><span class="cockpit-metric-icon" aria-hidden="true">◇</span> Research & Veröffentlichung</div><h3 id="cockpit-research-ready">${UNKNOWN}</h3><dl><dt>Lokale Gates</dt><dd id="cockpit-local-gates">-</dd><dt>Lokale Tests</dt><dd id="cockpit-local-tests">-</dd><dt>Quellbaum</dt><dd id="cockpit-tree-match">-</dd><dt>Öffentlicher Release</dt><dd id="cockpit-gate">-</dd><dt>Quell-CI extern</dt><dd id="cockpit-source-ci">-</dd><dt>CI am aktuellen SHA</dt><dd id="cockpit-ci">-</dd><dt>Aktueller SHA</dt><dd id="cockpit-sha">-</dd><dt>Geprüfter SHA</dt><dd id="cockpit-tested-sha">-</dd><dt>Release-Register</dt><dd id="cockpit-release">-</dd></dl><small id="cockpit-release-source">Quelle: Gate + releases/current.json</small>${linkButton("release","gate","Gate und Blocker →")}</article>
  </div>
  <div class="cockpit-work-grid">
    <article class="cockpit-activity"><header><div><span class="workspace-kicker">LIVE / BEOBACHTUNG</span><h3>Neuronale Aktivität</h3></div>${linkButton("old","science-dynamics","Dynamik öffnen →")}</header><p>Spikes je letzter Tick · nur neue, tatsächlich gelieferte Samples in dieser Ansicht.</p><div class="cockpit-chart-frame"><svg id="cockpit-chart" viewBox="0 0 300 110" role="img" aria-label="Noch nicht genug beobachtete Messpunkte"><g class="cockpit-chart-grid" stroke="currentColor" stroke-width=".4"><path d="M0 10H300M0 40H300M0 70H300M0 100H300M50 0V110M100 0V110M150 0V110M200 0V110M250 0V110" fill="none"/></g><polyline fill="none" stroke="currentColor" stroke-width="2" points="" /></svg><span id="cockpit-chart-empty">Keine ausreichende Live-Messreihe</span></div><p id="cockpit-chart-caption">Noch keine Messreihe.</p></article>
    <article class="cockpit-actions"><header><span class="workspace-kicker">ENTSCHEIDUNGEN</span><h3>Nächste legitime Schritte</h3></header><ul id="cockpit-next"><li>Gate und Review öffnen, sobald Daten verfügbar sind.</li></ul><div class="cockpit-action-links">${linkButton("science","experiments","Experiment-Labor")}${linkButton("files","browse","Datei-Explorer")}${linkButton("playground","overview","Werkstatt")}</div><a class="cockpit-api-link" href="/openapi.json" target="_blank" rel="noopener">OpenAPI ↗ <span>Maschinenlesbarer Lesevertrag</span></a></article>
  </div>
`;
  dashboard.prepend(section);
  section.addEventListener("click", (event) => {const button=event.target.closest("[data-cockpit-jump]"); if (button) selectRoute(...button.dataset.cockpitJump.split("/"));});
  byId("cockpit-refresh").addEventListener("click", () => {lastLoaded=0; refreshSources();});
}
function mountMatrix(selectRoute) {
  const science=document.querySelector('[data-area-overview="science"]');
  if (!science || byId("cockpit-rq-matrix")) return;
  const section=document.createElement("section");section.id="cockpit-rq-matrix";
  section.innerHTML=`<header><h2>Forschungsfragen · operativer Registry-Katalog</h2><p>Alle Fragen des operativen Workflow-Katalogs. Abgeschlossene Laufdatensätze, EVID-Verweise, Ausführbarkeit und wissenschaftliches Urteil sind getrennte Felder.</p><p><strong>Philosophische Forschungsfragen:</strong> eigenständiges Quellenregister außerhalb des operativen Auswahlkatalogs, keine ausführbaren Versuche und keine Bewusstseinsbehauptung. <button type="button" data-review-file="registry/philosophical_questions_claims.yaml">Philosophisches Register im Datei-Explorer öffnen</button></p></header><div class="cockpit-matrix-controls"><label>Suche <input type="search" id="cockpit-rq-query" placeholder="RQ-ID, Frage oder Domäne"></label><label>Domäne <select id="cockpit-rq-domain"><option value="">Alle</option></select></label><label>Status <select id="cockpit-rq-state"><option value="">Alle</option></select></label></div><p id="cockpit-rq-results" role="status">Katalog wird geladen …</p><div class="cockpit-table-scroll" tabindex="0" role="region" aria-label="Forschungsfragen Tabelle"><table><caption>Registry-Katalog, keine Evidenzbewertung</caption><thead><tr><th scope="col">RQ / Frage</th><th scope="col">Domäne / Status</th><th scope="col">Hypothesen</th><th scope="col">Experimentfortschritt</th><th scope="col">EVID-Verweise</th><th scope="col">Ausführungsgrenze</th></tr></thead><tbody id="cockpit-rq-rows"></tbody></table></div><div class="cockpit-pagination"><button type="button" id="cockpit-rq-prev">Zurück</button><span id="cockpit-rq-page">—</span><button type="button" id="cockpit-rq-next">Weiter</button>${linkButton("old","science-registry","Original-Registry")}${linkButton("science","experiments","Experiment-Labor")}</div><small>Quelle: /api/experiment/workflow/catalog. Manifest-Status ist keine Aussage über Bestätigung oder Ablehnung einer Hypothese. Bei unvollständigem Scan ist die Auswertung vorläufig.</small>`;
  science.prepend(section);
  section.addEventListener("click", e=>{const target=e.target.closest("[data-cockpit-jump]");if(target)selectRoute(...target.dataset.cockpitJump.split("/"));});
  ["cockpit-rq-query","cockpit-rq-domain","cockpit-rq-state"].forEach(id=>byId(id).addEventListener("input",()=>{page=0;renderMatrix();}));
  byId("cockpit-rq-prev").addEventListener("click",()=>{page=Math.max(0,page-1);renderMatrix();});
  byId("cockpit-rq-next").addEventListener("click",()=>{page++;renderMatrix();});
}
function fillOptions(id, options) {
  const select=byId(id);if(!select)return;const value=select.value;
  select.replaceChildren(new Option("Alle",""),...options.map(item=>new Option(item,item)));
  if(options.includes(value))select.value=value;
}
function renderMatrix() {
  if (!questions || !byId("cockpit-rq-rows")) return;
  const query=(byId("cockpit-rq-query")?.value || "").toLowerCase();const domain=byId("cockpit-rq-domain")?.value;const state=byId("cockpit-rq-state")?.value;
  const filtered=questions.filter(q=>(!domain||q.domain===domain)&&(!state||q.status===state)&&`${q.id} ${q.label} ${q.domain}`.toLowerCase().includes(query));
  const pages=Math.max(1,Math.ceil(filtered.length/20));page=Math.min(page,pages-1);
  const rows=filtered.slice(page*20,page*20+20).map(q=>{
    const tr=document.createElement("tr");
    const linked=Array.isArray(hypotheses)?hypotheses.filter(h=>h.question_id===q.id):null;
    const fields=[`${display(q.id)} · ${display(q.label)}`,`${display(q.domain)} · ${display(q.status)}`,linked?`${linked.length} · ${linked.map(h=>h.id).join(", ") || "keine Verweise"}`:UNKNOWN,`${({data_available:"Abgeschlossene Laufdatensätze", running:"Laufend", incomplete:"Nicht abgeschlossen",not_run:"Keine Laufdatensätze"})[q.experiment_progress] || UNKNOWN}${q.manifest_scan_complete===false?" · Teilscan":""}`,Array.isArray(q.evidence_ids)?`${q.evidence_ids.length} · ${q.evidence_ids.join(", ") || "keine Verweise"}`:UNKNOWN,display(q.execution_status)];
    fields.forEach((value,i)=>{const cell=document.createElement(i===0?"th":"td");if(i===0)cell.scope="row";cell.textContent=value;tr.append(cell);});return tr;
  });
  byId("cockpit-rq-rows").replaceChildren(...rows);text("cockpit-rq-results",`${filtered.length} von ${questions.length} registrierten Fragen`);text("cockpit-rq-page",`Seite ${page+1} / ${pages}`);byId("cockpit-rq-prev").disabled=page===0;byId("cockpit-rq-next").disabled=page>=pages-1;
}
async function read(path) { const response=await fetch(path,{cache:"no-store",headers:{Accept:"application/json"}});if(!response.ok)throw Error(`HTTP ${response.status}`);return response.json(); }
async function refreshSources() {
  if (loading || document.hidden || Date.now()-lastLoaded<TTL) return;
  loading=true;lastLoaded=Date.now();
  const [catalog,review,release]=await Promise.allSettled([read("/api/experiment/workflow/catalog"),read("/api/research/reviews"),read("/api/releases/current")]);
  if(catalog.status==="fulfilled"&&Array.isArray(catalog.value.questions)){
    questions=catalog.value.questions.filter(q=>q&&typeof q.id==="string");hypotheses=Array.isArray(catalog.value.hypotheses)?catalog.value.hypotheses.filter(h=>h&&typeof h.id==="string"&&typeof h.question_id==="string"):null;text("cockpit-rq-count",`${questions.length} operative RQs`);
    text("cockpit-data-count",String(questions.filter(q=>Number.isInteger(q.completed_manifest_count) ? q.completed_manifest_count>0 : q.experiment_progress==="data_available").length));text("cockpit-evid-count",String(questions.filter(q=>Array.isArray(q.evidence_ids)&&q.evidence_ids.length>0).length));text("cockpit-scan",questions.every(q=>q.manifest_scan_complete===true)?"vollständig":"teilweise / unbekannt");
    const progress=byId("cockpit-rq-progress");const completed=questions.filter(q=>Number.isInteger(q.completed_manifest_count)?q.completed_manifest_count>0:q.experiment_progress==="data_available").length;
    if(progress){progress.max=Math.max(1,questions.length);if(questions.every(q=>q.manifest_scan_complete===true)&&questions.length){progress.value=completed;}else{progress.removeAttribute("value");}}
    text("cockpit-rq-progress-label",questions.every(q=>q.manifest_scan_complete===true)&&questions.length?`${completed} / ${questions.length} RQs`:"Teilscan / unbekannt");
    fillOptions("cockpit-rq-domain",[...new Set(questions.map(q=>q.domain).filter(v=>typeof v==="string"))].sort());fillOptions("cockpit-rq-state",[...new Set(questions.map(q=>q.status).filter(v=>typeof v==="string"))].sort());renderMatrix();
  } else {questions=null;hypotheses=null;byId("cockpit-rq-progress")?.removeAttribute("value");text("cockpit-rq-progress-label",UNKNOWN);byId("cockpit-rq-rows")?.replaceChildren();text("cockpit-rq-results",UNKNOWN);["cockpit-rq-count","cockpit-data-count","cockpit-evid-count","cockpit-scan"].forEach(id=>text(id,UNKNOWN));}
  text("cockpit-review-count",review.status==="fulfilled"&&typeof review.value.open==="number"?`${review.value.open} kanonisch offen`:UNKNOWN);
  const localReview=review.status==="fulfilled"?review.value.local_data_reviews:null;
  text("cockpit-local-review-count",localReview?.status==="verified"?`Lokale DATA-Reviews: ${localReview.owner_decisions}/${localReview.candidate_count} entschieden; ${localReview.pending_owner_count} offen (kein EVID)`:"Lokale DATA-Reviews: nicht bestätigt");
  const rec=release.status==="fulfilled"?release.value:null;
  text("cockpit-release",rec?`${display(rec.version)} · ${display(rec.status)}`:UNKNOWN);text("cockpit-release-source",rec?`Release-Register · ${display(rec.as_of)} · Freeze ${display(rec.source_freeze_commit || rec.commit)}`:"Release-Register nicht verfügbar");
  loading=false;
}
function renderLive({detail}) {
  const status=detail?.status;const runtime=status?.runtime;const system=status?.system;
  const projected = projectRuntime(status);
  const runtimeState = projected.state;
  const hasRuntime = runtimeState !== "unknown";
  const generation = runtime?.observation_generation ?? null;
  if (generation !== sampleGeneration) { samples = []; sampleGeneration = generation; }
  lastStatusAt = status && Number.isFinite(detail?.statusObservedAt) ? detail.statusObservedAt : 0;
  text("cockpit-runtime-freshness", lastStatusAt ? `Backend-Abruf ${new Date(lastStatusAt).toLocaleTimeString("de-DE")}${hasRuntime ? "" : " · Runtime unbekannt"}` : "Abrufzeit nicht ausgewiesen");
  text("cockpit-runtime-state",hasRuntime?display(runtimeState):UNKNOWN);
  text("cockpit-tick",number(projected.tick));text("cockpit-neurons",hasRuntime?number(system?.neurons):UNKNOWN);text("cockpit-spikes",hasRuntime?number(system?.spikes_last_tick):UNKNOWN);text("cockpit-hz",hasRuntime?number(runtime?.ticks_per_second):UNKNOWN);text("cockpit-dt",hasRuntime?number(runtime?.dt_ms??status?.parameters?.["simulation.dt_ms"]?.value):UNKNOWN);text("cockpit-mode",display(detail?.mode?.current_mode));
  if(hasRuntime&&typeof system?.tick==="number"&&Number.isFinite(system.tick)&&typeof system.spikes_last_tick==="number"&&Number.isFinite(system.spikes_last_tick)){
    if(samples.length&&system.tick<samples[samples.length-1].tick)samples=[];
    if(!samples.length||system.tick!==samples[samples.length-1].tick)samples=[...samples,{tick:system.tick,spikes:system.spikes_last_tick}].slice(-30);
  }else {samples=[];}
  const emptyChart=byId("cockpit-chart-empty");if(emptyChart)emptyChart.hidden=samples.length>=2; const chart=byId("cockpit-chart");if(chart){const actualMax=samples.length?Math.max(...samples.map(s=>s.spikes)):null;const max=Math.max(1,actualMax??0);const first=samples[0]?.tick;const span=Math.max(1,(samples[samples.length-1]?.tick||0)-(first||0));chart.querySelector("polyline")?.setAttribute("points",samples.map(s=>`${(s.tick-first)/span*300},${105-(s.spikes/max)*95}`).join(" "));chart.setAttribute("aria-label",samples.length>=2?`${samples.length} beobachtete Punkte, letzte ${samples.at(-1).spikes} Spikes`:"Noch nicht genug beobachtete Messpunkte");text("cockpit-chart-caption",samples.length>=2?`${samples.length} Samples · letzte ${samples.at(-1).spikes} Spikes · Maximum ${actualMax}`:"Noch keine ausreichende Messreihe.");}
  const gate=detail?.gate;const freeze=gate?.source_freeze;const ci=ciPresentation(gate);const current=freeze?.current_commit;const tested=freeze?.tested_commit;
  const local=gate?.research_execution; const qa=gate?.local_verification;
  const localReady=local?.classification==="local_research_technical_readiness" && local.ready===true;
  text("cockpit-research-ready",localReady?"Lokale Prüfung bestanden":local?.status==="local_not_ready"?"Lokale Prüfung offen":UNKNOWN);
  const localHeading=byId("cockpit-research-ready"); if(localHeading)localHeading.dataset.state=localReady?"passed":"pending";
  text("cockpit-local-gates",local? `A ${display(local.gate_a_passed)}/${display(local.gate_a_total)} · B ${display(local.gate_b_passed)}/${display(local.gate_b_total)} · C ${display(local.gate_c_passed)}/${display(local.gate_c_total)}`:UNKNOWN);
  text("cockpit-local-tests",qa?.status==="local_verified"&&qa.current_tree_matches===true?`${number(qa.passed)} bestanden · ${number(qa.skipped)} übersprungen`:UNKNOWN);
  text("cockpit-tree-match",qa?.current_tree_matches===true?"Geprüfter Quellbaum stimmt überein":qa?.status==="stale"?"Veraltet":UNKNOWN);
  text("cockpit-gate",gate?.release_readiness?.ready===true?"ready":gate?.release_readiness?.overall==="not_ready"?"not_ready (nur Veröffentlichung)":UNKNOWN);text("cockpit-sha",display(current));text("cockpit-tested-sha",display(tested));
  text("cockpit-source-ci",display(ci.sourceStatus));text("cockpit-ci",display(ci.headStatus));
  const next=byId("cockpit-next");if(next){const blockers=Array.isArray(gate?.release_readiness?.blockers)?gate.release_readiness.blockers:[];const items=blockers.map(String);if(freeze?.stale_reason)items.push(`Source-Freeze: ${freeze.stale_reason}`);if(!items.length)items.push(gate?"Gate-Details und menschliche Prüfungen öffnen.":"Gate nicht verfügbar.");next.replaceChildren(...items.map(value=>{const li=document.createElement("li");li.textContent=value;return li;}));}
}
export function initCockpitOverview(selectRoute) {
  mount(selectRoute);mountMatrix(selectRoute);
  window.addEventListener("mhrn:global-status",renderLive);
  window.addEventListener("mhrn:route",e=>{if(["dashboard","science"].includes(e.detail.area))refreshSources();});
  document.addEventListener("visibilitychange",()=>{if(!document.hidden){if(lastStatusAt&&Date.now()-lastStatusAt>30000)text("cockpit-runtime-freshness","Veraltet · warte auf Backend-Abruf");if(["dashboard","science"].includes(document.body.dataset.currentArea))refreshSources();}});
  refreshSources();
}

// Search indexes only the currently loaded canonical catalog, never private files or review data.
export function cockpitQuestionEntries() {
  if (!questions) return [];
  return questions.map(q=>({id:q.id,label:typeof q.label==="string"?q.label:q.id,keywords:(hypotheses||[]).filter(h=>h.question_id===q.id).map(h=>h.id).join(" ")}));
}
export function focusCockpitQuestion(id) {
  if (!questions?.some(q=>q.id===id)) return;
  window.MHRNWorkspaceArchitecture?.selectRoute("science","overview");
  const query=byId("cockpit-rq-query");
  if (!query) return;
  byId("cockpit-rq-domain").value="";byId("cockpit-rq-state").value="";query.value=id;page=0;renderMatrix();
  requestAnimationFrame(()=>query.focus());
}
