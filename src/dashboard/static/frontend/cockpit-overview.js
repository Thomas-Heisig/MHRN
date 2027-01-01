/** Read-only overview: reuses existing status event and fixed server projections. */
const UNKNOWN = "Nicht verfügbar";
const TTL = 60_000;
let lastLoaded = 0;
let loading = false;
let questions = null;
let hypotheses = null;
let lastStatusAt = 0;
let samples = [];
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
  section.innerHTML = `<header class="cockpit-intro"><div><span class="workspace-kicker">MHRN · ARBEITSÜBERSICHT</span><h2>Forschungscockpit</h2><p>Beobachten, betreiben, forschen und prüfen. Technischer Betrieb ist keine wissenschaftliche Evidenz.</p></div><div><span id="cockpit-runtime-freshness">Noch kein beobachteter Stand</span><button type="button" id="cockpit-refresh">Status aktualisieren</button></div></header>
  <div class="cockpit-summary-grid">
    <article><span class="cockpit-label">01 · Runtime</span><h3 id="cockpit-runtime-state">${UNKNOWN}</h3><dl><dt>Tick</dt><dd id="cockpit-tick">—</dd><dt>Neuronen</dt><dd id="cockpit-neurons">—</dd><dt>Spikes im letzten Tick</dt><dd id="cockpit-spikes">—</dd><dt>Wandzeit, Ticks/s</dt><dd id="cockpit-hz">—</dd><dt>Simulations-dt</dt><dd id="cockpit-dt">—</dd><dt>Betriebsmodus</dt><dd id="cockpit-mode">—</dd></dl><small>Quelle: /api/status · Abrufzeit, keine Sensorzeit</small>${linkButton("old","control-runtime","Runtime-Steuerung")}</article>
    <article><span class="cockpit-label">02 · Forschung</span><h3 id="cockpit-rq-count">${UNKNOWN}</h3><dl><dt>RQs mit abgeschlossenen Laufdatensätzen</dt><dd id="cockpit-data-count">—</dd><dt>Mit EVID-Verweisen</dt><dd id="cockpit-evid-count">—</dd><dt>Manifest-Scan</dt><dd id="cockpit-scan">—</dd></dl><small>Quelle: Workflow-Katalog. EVID-Verweis ≠ bestätigte Evidenz.</small>${linkButton("science","overview","Alle Forschungsfragen")}</article>
    <article><span class="cockpit-label">03 · Review</span><h3 id="cockpit-review-count">${UNKNOWN}</h3><p>Offene menschliche Prüfungen; AI-Ausgaben bleiben Interpretationen.</p><small>Quelle: /api/research/reviews</small>${linkButton("review","inbox","Review Inbox")}</article>
    <article><span class="cockpit-label">04 · Release & Gate</span><h3 id="cockpit-gate">${UNKNOWN}</h3><dl><dt>CI am aktuellen SHA</dt><dd id="cockpit-ci">—</dd><dt>Aktueller SHA</dt><dd id="cockpit-sha">—</dd><dt>Geprüfter SHA</dt><dd id="cockpit-tested-sha">—</dd><dt>Release-Register</dt><dd id="cockpit-release">—</dd></dl><small id="cockpit-release-source">Quelle: Gate + releases/current.json</small>${linkButton("release","gate","Gate und Blocker")}</article>
  </div>
  <div class="cockpit-work-grid"><article><h3>Beobachtete Aktivität</h3><p>Spikes je letzter Tick · nur neue, tatsächlich gelieferte Samples in dieser Ansicht.</p><svg id="cockpit-chart" viewBox="0 0 300 110" role="img" aria-label="Noch nicht genug beobachtete Messpunkte"><polyline fill="none" stroke="currentColor" stroke-width="2" points="" /></svg><p id="cockpit-chart-caption">Noch keine Messreihe.</p></article><article><h3>Nächste legitime Schritte</h3><ul id="cockpit-next"><li>Gate und Review öffnen, sobald Daten verfügbar sind.</li></ul>${linkButton("science","experiments","Experiment-Labor")}${linkButton("files","browse","Datei-Explorer")}${linkButton("playground","overview","Experimentierlabor")}</article></div>`;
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
    fillOptions("cockpit-rq-domain",[...new Set(questions.map(q=>q.domain).filter(v=>typeof v==="string"))].sort());fillOptions("cockpit-rq-state",[...new Set(questions.map(q=>q.status).filter(v=>typeof v==="string"))].sort());renderMatrix();
  } else {questions=null;hypotheses=null;byId("cockpit-rq-rows")?.replaceChildren();text("cockpit-rq-results",UNKNOWN);["cockpit-rq-count","cockpit-data-count","cockpit-evid-count","cockpit-scan"].forEach(id=>text(id,UNKNOWN));}
  text("cockpit-review-count",review.status==="fulfilled"&&typeof review.value.open==="number"?`${review.value.open} offen`:UNKNOWN);
  const rec=release.status==="fulfilled"?release.value:null;
  text("cockpit-release",rec?`${display(rec.version)} · ${display(rec.status)}`:UNKNOWN);text("cockpit-release-source",rec?`Release-Register · ${display(rec.as_of)} · Freeze ${display(rec.source_freeze_commit || rec.commit)}`:"Release-Register nicht verfügbar");
  loading=false;
}
function renderLive({detail}) {
  const status=detail?.status;const runtime=status?.runtime;const system=status?.system;const hasRuntime=Boolean(runtime && (runtime.controller_state||runtime.state));
  lastStatusAt=status?Date.now():0;text("cockpit-runtime-freshness",status?`Backend-Abruf ${new Date(lastStatusAt).toLocaleTimeString("de-DE")}${hasRuntime?"":" · Runtime unbekannt"}`:UNKNOWN);
  text("cockpit-runtime-state",hasRuntime?display(runtime.controller_state||runtime.state):UNKNOWN);
  text("cockpit-tick",hasRuntime?number(system?.tick):UNKNOWN);text("cockpit-neurons",hasRuntime?number(system?.neurons):UNKNOWN);text("cockpit-spikes",hasRuntime?number(system?.spikes_last_tick):UNKNOWN);text("cockpit-hz",hasRuntime?number(runtime.ticks_per_second):UNKNOWN);text("cockpit-dt",hasRuntime?number(runtime.dt_ms):UNKNOWN);text("cockpit-mode",display(detail?.mode?.current_mode));
  if(hasRuntime&&typeof system?.tick==="number"&&Number.isFinite(system.tick)&&typeof system.spikes_last_tick==="number"&&Number.isFinite(system.spikes_last_tick)){
    if(samples.length&&system.tick<samples[samples.length-1].tick)samples=[];
    if(!samples.length||system.tick!==samples[samples.length-1].tick)samples=[...samples,{tick:system.tick,spikes:system.spikes_last_tick}].slice(-30);
  }else if(!status){samples=[];}
  const chart=byId("cockpit-chart");if(chart){const actualMax=samples.length?Math.max(...samples.map(s=>s.spikes)):null;const max=Math.max(1,actualMax??0);const first=samples[0]?.tick;const span=Math.max(1,(samples[samples.length-1]?.tick||0)-(first||0));chart.querySelector("polyline")?.setAttribute("points",samples.map(s=>`${(s.tick-first)/span*300},${105-(s.spikes/max)*95}`).join(" "));chart.setAttribute("aria-label",samples.length>=2?`${samples.length} beobachtete Punkte, letzte ${samples.at(-1).spikes} Spikes`:"Noch nicht genug beobachtete Messpunkte");text("cockpit-chart-caption",samples.length>=2?`${samples.length} Samples · letzte ${samples.at(-1).spikes} Spikes · Maximum ${actualMax}`:"Noch keine ausreichende Messreihe.");}
  const gate=detail?.gate;const freeze=gate?.source_freeze;const ci=gate?.ci_status;const current=freeze?.current_commit;const tested=freeze?.tested_commit;
  text("cockpit-gate",display(gate?.release_readiness?.overall));text("cockpit-sha",display(current));text("cockpit-tested-sha",display(tested));
  const exact=Boolean(current&&tested&&ci?.head_sha===current&&tested===current&&!freeze?.stale_reason&&freeze?.expected_tree_digest&&freeze.expected_tree_digest===freeze.current_tree_digest);
  text("cockpit-ci",exact?display(ci?.status):ci?.head_sha?"Nicht für aktuellen SHA bestätigt":UNKNOWN);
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
