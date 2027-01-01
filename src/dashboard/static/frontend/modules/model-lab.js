"use strict";

import { apiGet, apiPost } from "../core/api.js";

const ENDPOINT = "/api/model-lab/";
const INPUTS = 192;
const OUTPUTS = 4;
const range = (n, start = 0) => Array.from({ length: n }, (_, i) => i + start);
const STATUS = { unique: "Eindeutig", multiple: "Mehrdeutig – keine Entscheidung", silent: "Still – keine Entscheidung" };

export function initModelLab(host) {
  if (!host || host.dataset.initialized) return;
  host.dataset.initialized = "true";
  host.innerHTML = `
    <div class="model-lab-header"><div><span class="model-lab-kicker">NATIVE CPU · MODELL-PRAXIS</span><h2>Modell-Labor</h2><p>Wähle Eingangszellen, lerne mit echten synaptischen Änderungen und beobachte die resultierenden Spikes. Der Modellversuch ist von der registrierten Forschung getrennt.</p></div><span class="model-lab-badge">Keine EVID</span></div>
    <div class="model-lab-actions"><button type="button" data-ml-action="palette" aria-pressed="false">Labor-Farbwelt für gesamte Anwendung erproben</button><small>Reversible Vorschau · normaler Stil wird nicht gespeichert oder ersetzt.</small></div>
    <div class="model-lab-stats" aria-label="Aktuelle Modelldaten">
      <div><small>Eingänge</small><strong>192</strong></div><div><small>Ausgänge</small><strong>4</strong></div><div><small>Synapsen</small><strong>768</strong></div><div><small>Trainingsschritte</small><strong data-ml-stat="episodes">—</strong></div>
    </div>
    <div class="model-lab-work">
      <section class="model-lab-card"><h3>1 · Modell & Eingabe</h3>
        <p data-ml-reference role="status">Referenz wird beim Öffnen geprüft.</p>
        <div class="model-lab-actions"><button type="button" data-ml-action="refresh">Status aktualisieren</button><button type="button" data-ml-action="new" class="model-lab-primary">Neue Praxis starten</button></div>
        <fieldset><legend>Freie Eingabe · Gruppen aus je 48 Zellen</legend><div class="model-lab-actions" data-ml-presets>${range(4).map(i => `<button type="button" data-ml-group="${i}">Gruppe ${i + 1}</button>`).join("")}<button type="button" data-ml-action="clear">Leeren</button></div></fieldset>
        <fieldset data-ml-reference-patterns hidden><legend>Verifizierte Referenzmuster · Eingabehilfe, keine Auswertung</legend><div class="model-lab-actions">${range(4).map(i => `<button type="button" data-ml-pattern="${i}">Muster ${i + 1}</button>`).join("")}</div></fieldset>
        <label for="ml-mask">Aktive Eingangs-IDs (0–191, Komma getrennt)</label><div class="model-lab-mask-row"><input id="ml-mask" type="text" inputmode="numeric" placeholder="0,1,2,…" autocomplete="off"><button type="button" data-ml-action="apply">Übernehmen</button></div>
        <p class="model-lab-note" data-ml-selected>0 aktiv</p>
        <div class="model-lab-inputs" role="group" aria-label="192 Eingabeneuronen, mit Pfeiltasten wählen und Leertaste umschalten">${range(INPUTS).map(i => `<button type="button" data-ml-neuron="${i}" tabindex="${i === 0 ? 0 : -1}" aria-label="Eingang ${i}" aria-pressed="false">${i}</button>`).join("")}</div>
      </section>
      <section class="model-lab-card"><h3>2 · Lernen oder Prüfen</h3><p data-ml-practice>Keine Praxis aktiv. Starte eine neue native CPU-Praxis oder lade einen lokalen Übungsstand.</p>
        <fieldset><legend>Training · Lehrsignal nur während des Trainings</legend><label>Lehrklasse<select data-ml-teacher>${range(4).map(i => `<option value="${i}">Klasse ${i + 1}</option>`).join("")}</select></label><label>Kontrolle<select data-ml-condition><option value="on">Lernen an</option><option value="off">Lernen aus</option><option value="sham">Sham · Spuren zurücksetzen</option></select></label><label>Wiederholungen<select data-ml-repeats><option value="1">1 Episode</option><option value="6">6 Episoden</option><option value="24">24 Episoden</option></select></label><button type="button" data-ml-action="train" class="model-lab-training" disabled>Trainieren</button></fieldset>
        <fieldset><legend>Prüfen · ohne Lehrsignal und Reward</legend><div class="model-lab-actions"><button type="button" data-ml-action="predict" class="model-lab-primary" disabled>Praxis prüfen</button><button type="button" data-ml-action="reference" disabled>Lokale V84-Referenz prüfen</button></div><small>Die Referenz bleibt unverändert. Mehrere aktive Ausgänge oder Stille ergeben keine Klassifikation.</small></fieldset>
        <fieldset><legend>Praxisstand · ausdrücklich lokal speichern</legend><div class="model-lab-actions"><button type="button" data-ml-action="save" disabled>Speichern</button><button type="button" data-ml-action="reset" disabled>Neu initialisieren</button><button type="button" data-ml-action="close" disabled>Praxis schließen</button></div><label>Lokale Übungsstände<select data-ml-checkpoints><option value="">Keine Auswahl</option></select></label><button type="button" data-ml-action="load" disabled>Laden</button><p class="model-lab-note">Speichern erstellt einen neuen, gehashten lokalen Übungsstand. Keine Überschreibung, keine Registry-/Evidenzänderung.</p></fieldset>
        <p class="model-lab-status" data-ml-status role="status" aria-live="polite">Bereit zur Auswahl.</p>
      </section>
    </div>
    <section class="model-lab-card model-lab-results"><h3>3 · Tatsächliche Ausgabe</h3><p data-ml-result>Noch keine Prüfung durchgeführt.</p><div class="model-lab-output" aria-label="Vier Ausgangsneuronen">${range(OUTPUTS).map(i => `<div data-ml-output="${i}"><span class="model-lab-output-dot" aria-hidden="true">${i + 1}</span><small>Ausgang ${i + 1}</small><strong>—</strong></div>`).join("")}</div><div class="model-lab-trace" aria-label="Native Zeitschritte" data-ml-trace></div><p data-ml-weight class="model-lab-note">Gewichtsdigest wird erst nach realer Ausführung angezeigt.</p></section>
    <aside class="model-lab-boundary"><strong>Wissenschaftliche Trennung</strong><p>Praxisdaten sind keine registrierten Experimente. Die V84-Referenz wird nur aus exakt verifiziertem lokalem Artefakt und eingefrorenem Quellstand gelesen. Das alte eigenständige Referenzlabor bleibt separat erreichbar, wenn es lokal läuft.</p><a href="http://127.0.0.1:52441/" target="_blank" rel="noopener noreferrer">Eigenständiges lokales Referenzlabor öffnen</a></aside>`;
  const $ = (selector) => host.querySelector(selector);
  const $$ = (selector) => [...host.querySelectorAll(selector)];
  const action = (name) => $(`[data-ml-action="${name}"]`);
  const text = (selector, value) => { $(selector).textContent = String(value); };
  let mask = new Set();
  let session = null;
  let reference = null;
  let busy = false;

  function setPalette(enabled) {
    const button = action("palette");
    const existing = document.getElementById("model-lab-palette-reset");
    if (enabled) {
      document.body.dataset.labPalette = "teal";
      if (!existing) {
        const reset = document.createElement("button");
        reset.type = "button"; reset.id = "model-lab-palette-reset";
        reset.textContent = "Originaldesign wiederherstellen";
        reset.addEventListener("click", () => setPalette(false));
        document.body.append(reset);
      }
    } else { delete document.body.dataset.labPalette; existing?.remove(); }
    button.setAttribute("aria-pressed", String(enabled));
    button.textContent = enabled ? "Ursprüngliche Farbwelt wiederherstellen" : "Labor-Farbwelt für gesamte Anwendung erproben";
  }
  function renderMask() {
    const selected = [...mask].sort((a,b) => a-b);
    $("#ml-mask").value = selected.join(",");
    text("[data-ml-selected]", `${selected.length} von ${INPUTS} aktiv`);
    for (const button of $$('[data-ml-neuron]')) button.setAttribute("aria-pressed", String(mask.has(Number(button.dataset.mlNeuron))));
  }
  function readMask() {
    const raw = $("#ml-mask").value.trim();
    const parts = raw ? raw.split(",").map(p => p.trim()) : [];
    if (parts.some(p => !/^\d{1,3}$/.test(p) || Number(p) >= INPUTS)) throw new Error("Nur eindeutige ganze Eingangs-IDs 0–191 verwenden.");
    const ids = parts.map(Number);
    if (new Set(ids).size !== ids.length) throw new Error("Eingangs-IDs dürfen sich nicht wiederholen.");
    mask = new Set(ids); renderMask(); return ids;
  }
  function updateButtons() {
    for (const name of ["train","predict","save","reset","close"]) action(name).disabled = busy || !session;
    action("new").disabled = busy || Boolean(session);
    action("load").disabled = busy || Boolean(session) || !$("[data-ml-checkpoints]").value;
    action("reference").disabled = busy || !reference?.available;
    for (const name of ["refresh","clear","apply"]) action(name).disabled = busy;
    for (const input of $$("[data-ml-neuron],[data-ml-group],[data-ml-pattern],[data-ml-teacher],[data-ml-condition],[data-ml-repeats],#ml-mask,[data-ml-checkpoints]")) input.disabled = busy;
  }
  function renderModel(model) {
    text("[data-ml-stat=episodes]", model.training_episodes_since_creation ?? "—");
    text("[data-ml-practice]", `Aktive Praxis · ${model.changed_from_initial_weights} geänderte Gewichte · ${model.reward_weight_updates_since_creation} native Reward-Updates. Keine Evidenz.`);
    text("[data-ml-weight]", `Aktueller Gewichtsdigest: ${model.weights_sha256}`);
  }
  function renderProbe(probe, isReference) {
    if (probe.available === false) throw new Error(probe.error || "Referenz nicht verfügbar");
    const known = Object.hasOwn(STATUS, probe.status);
    if (!known || !Array.isArray(probe.output_spikes_by_tick) || probe.output_spikes_by_tick.length !== 6) throw new Error("Ungültige native Prüfausgabe");
    text("[data-ml-result]", `${isReference ? "V84-Referenz (eingefroren)" : "Aktuelle Praxis"} · ${STATUS[probe.status]}${probe.status === "unique" ? ` · Klasse ${Number(probe.predicted_class) + 1}` : ""}`);
    const rows = probe.output_spikes_by_tick;
    for (const el of $$('[data-ml-output]')) {
      const index = Number(el.dataset.mlOutput);
      const count = rows.filter(row => row.includes(index)).length;
      el.classList.toggle("is-active", count > 0);
      el.querySelector("strong").textContent = `${count} Spike-Ticks`;
    }
    const trace = $("[data-ml-trace]"); trace.replaceChildren();
    rows.forEach((row, tick) => { const el = document.createElement("div"); const title = document.createElement("strong"); title.textContent = `Tick ${tick}`; const data = document.createElement("span"); data.textContent = row.length ? `Ausgänge: ${row.map(i => Number(i)+1).join(", ")}` : "Kein Ausgangsspike"; el.append(title,data); trace.append(el); });
    text("[data-ml-weight]", `Unveränderter Gewichtsdigest während der Auswertung: ${probe.weights_sha256}`);
  }
  function clearResult(message) {
    text("[data-ml-result]", message);
    $("[data-ml-trace]").replaceChildren();
    for (const el of $$('[data-ml-output]')) { el.classList.remove("is-active"); el.querySelector("strong").textContent = "—"; }
  }
  async function refresh() {
    const result = await apiGet(ENDPOINT + "status"); reference = result.reference;
    text("[data-ml-reference]", reference?.available ? `Verifizierte, unveränderliche V84-Referenz · Seed ${reference.training_seed} · ${reference.shared_active_inputs}/48 gemeinsame Inputs` : `V84-Referenz nicht verfügbar: ${reference?.error || "keine lokale Referenz"}`);
    $("[data-ml-reference-patterns]").hidden = !reference?.available || !Array.isArray(reference.training_patterns);
    const select = $("[data-ml-checkpoints]"); select.replaceChildren(new Option("Keine Auswahl", ""));
    for (const key of result.checkpoints || []) select.append(new Option(key,key));
  }
  async function run(name) {
    if (busy) return;
    busy = true; updateButtons(); text("[data-ml-status]", "Lokale Aktion läuft …");
    try {
      if (name === "refresh") await refresh();
      else if (name === "new" || name === "load") {
        const result = await apiPost(ENDPOINT + `practice/${name}`, name === "load" ? {checkpoint: $("[data-ml-checkpoints]").value} : {});
        session = result.id; renderModel(result.model); clearResult("Praxis bereit. Wähle eine Eingabe und prüfe oder trainiere.");
      } else if (name === "train") {
        const result = await apiPost(ENDPOINT + "practice/train", {id:session, indices:readMask(), teacher_class:Number($("[data-ml-teacher]").value), condition:$("[data-ml-condition]").value, repeats:Number($("[data-ml-repeats]").value)});
        renderModel(result.model); clearResult(`${result.training.presentations} Lehr-Episoden abgeschlossen · ${result.training.total_reward_weight_updates} native Reward-Updates. Training ist keine Prüfaussage; jetzt separat prüfen.`);
      } else if (name === "predict" || name === "reference") {
        const isReference = name === "reference";
        clearResult("Prüfung läuft …");
        const result = await apiPost(ENDPOINT + (isReference ? "reference/predict" : "practice/predict"), isReference ? {indices:readMask()} : {id:session,indices:readMask()});
        renderProbe(result.probe,isReference);
      } else if (name === "reset") {
        const result = await apiPost(ENDPOINT + "practice/reset", {id:session});renderModel(result.model);clearResult("Praxis neu initialisiert. Die V84-Referenz und gespeicherten Übungsstände bleiben unverändert.");
      } else if (name === "save") {
        const result = await apiPost(ENDPOINT + "practice/save", {id:session}); await refresh();text("[data-ml-status]", `Lokal gespeichert: ${result.checkpoint} · SHA-256 ${result.sha256}`);return;
      } else if (name === "close") {
        await apiPost(ENDPOINT + "practice/close", {id:session});session = null;text("[data-ml-stat=episodes]","—");text("[data-ml-practice]","Praxis geschlossen.");clearResult("Keine Praxis aktiv.");text("[data-ml-weight]","Kein aktiver Übungsstand.");
      }
      text("[data-ml-status]", "Aktion abgeschlossen. Keine wissenschaftliche Veröffentlichung.");
    } catch (error) {if (name === "refresh") { reference = null; text("[data-ml-reference]", `V84-Referenz nicht verfügbar: ${error.message}`); $("[data-ml-reference-patterns]").hidden = true; } text("[data-ml-status]", `Nicht abgeschlossen: ${error.message}`);}
    finally {busy = false;updateButtons();}
  }
  host.addEventListener("click", event => {
    const button = event.target.closest("button"); if (!button) return;
    const name = button.dataset.mlAction;
    // Purely presentational palette remains usable during a pending status request.
    if (name === "palette") { setPalette(document.body.dataset.labPalette !== "teal"); return; }
    if (busy) return;
    try {
      if (button.dataset.mlNeuron !== undefined) { const i = Number(button.dataset.mlNeuron); for (const cell of $$("[data-ml-neuron]")) cell.tabIndex = cell === button ? 0 : -1; mask.has(i)?mask.delete(i):mask.add(i);renderMask(); }
      else if (button.dataset.mlGroup !== undefined) {mask = new Set(range(48, Number(button.dataset.mlGroup)*48));renderMask();}
      else if (button.dataset.mlPattern !== undefined) {mask = new Set(reference.training_patterns[Number(button.dataset.mlPattern)]);renderMask();}
      else if (name === "clear") {mask.clear();renderMask();}
      else if (name === "apply") readMask();
      else if (name) void run(name);
    } catch (error) {text("[data-ml-status]", error.message);}
  });
  $("[data-ml-checkpoints]").addEventListener("change", updateButtons);
  $(".model-lab-inputs").addEventListener("keydown", event => {
    const button = event.target.closest('[data-ml-neuron]');if(!button || busy) return;
    const i = Number(button.dataset.mlNeuron); const columns = getComputedStyle($(".model-lab-inputs")).gridTemplateColumns.split(" ").length;
    const step = {ArrowLeft:-1,ArrowRight:1,ArrowUp:-columns,ArrowDown:columns}[event.key];
    if(step === undefined && event.key !== "Home" && event.key !== "End") return;
    const next = event.key === "Home" ? 0 : event.key === "End" ? INPUTS-1 : (i+step+INPUTS)%INPUTS;
    event.preventDefault();button.tabIndex=-1;const target=$(`[data-ml-neuron="${next}"]`);target.tabIndex=0;target.focus();
  });
  updateButtons();void run("refresh");
}
