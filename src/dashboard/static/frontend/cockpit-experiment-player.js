/** Read-only replay of already persisted experiment records, never a simulation. */
const ROOT_ID = "cockpit-experiment-player";
const MAX_RECORDS = 10000;
const MAX_DATA_BYTES = 8 * 1024 * 1024;
const API = "/api/research/experiments";
const isObject = x => x !== null && typeof x === "object" && !Array.isArray(x);
const safePath = path => typeof path === "string" && !path.includes("\\") &&
  path.split("/").every(part => part && ![".", ".."].includes(part));
const dateValue = value => Number.isFinite(Date.parse(value)) ? Date.parse(value) : -Infinity;

export function experimentChoices(active, archive, local = []) {
  const entries = new Map();
  for (const [items, archived] of [[active, false], [archive, true]]) {
    for (const item of Array.isArray(items) ? items : []) {
      if (!isObject(item?.manifest) || item.archive_type === "series" || item.available === false) continue;
      const manifest = item.manifest;
      const id = item.id || item.experiment_id;
      const canonical = item.path || item.canonical_path;
      const path = item.archive_mode === "legacy_moved" ? "archive/" + canonical : canonical;
      if (typeof id !== "string" || !id || !safePath(path) ||
          !/^(?:experiments|archive\/experiments)\//.test(path) || entries.has(id)) continue;
      const date = manifest.completed_at || manifest.finished_at || item.created_at ||
        manifest.created_at || manifest.timestamp || manifest.timestamp_utc;
      entries.set(id, {id, path, date, archived, manifest});
    }
  }
  for (const item of Array.isArray(local) ? local : []) {
    if (typeof item?.experiment_id !== "string" || entries.has(item.experiment_id)) continue;
    entries.set(item.experiment_id,{id:item.experiment_id,date:item.registered_at,local:true,archived:true,path:item.candidate_path,manifest:{experiment_status:"Lokales DATA-Original"},replayPath:item.replay_path,replayFormat:item.replay_format});
  }
  return [...entries.values()].sort((a, b) => dateValue(b.date) - dateValue(a.date) || a.id.localeCompare(b.id));
}

export function recordDataPath(entry) {
  if (entry.local) return safePath(entry.replayPath) && entry.replayPath.startsWith("reports/") && entry.replayPath.endsWith(".json") ? entry.replayPath : null;
  const artifacts = entry.manifest.artifacts;
  const relative = [artifacts?.data, artifacts?.raw_data].find(path => safePath(path) && path.endsWith(".json"));
  return safePath(relative) && relative.endsWith(".json") ? entry.path + "/" + relative : null;
}

export function experimentRecords(payload, format) {
  if(format === "v12_recount_scores" && Array.isArray(payload?.scores) && payload.scores.length <= MAX_RECORDS) return payload.scores.filter(x=>isObject(x)&&[x.correct,x.covered,x.silent,x.trials,x.seed].every(Number.isFinite)).map(x=>({seed:x.seed,condition:`${x.calibration} / ${x.arm} / ${x.split}`,metrics:{correct:x.correct,covered:x.covered,silent:x.silent,trials:x.trials}}));
  if(format === "flut004_recount_phases" && Array.isArray(payload?.results) && payload.results.length <= MAX_RECORDS) return payload.results.filter(x=>isObject(x)&&Number.isFinite(x.seed)&&Array.isArray(x.phases)&&x.phases.length===3&&x.phases.every(p=>Number.isFinite(p.true_credit)&&Number.isFinite(p.false_credit)&&typeof p.truth_exact==="boolean")).map(x=>({seed:x.seed,condition:`${x.arm} / Delay ${x.delay}`,metrics:{true_credit_by_phase:x.phases.map(p=>p.true_credit),false_credit_by_phase:x.phases.map(p=>p.false_credit),truth_phase1:x.phases[0].truth_exact,truth_phase2:x.phases[1].truth_exact,truth_phase3:x.phases[2].truth_exact}}));
  // A run record is an explicitly recorded object, not a synthesized time point.
  const source = Array.isArray(payload) ? payload :
    Array.isArray(payload?.runs) ? payload.runs :
    Array.isArray(payload?.results) ? payload.results : null;
  if (!source || source.length > MAX_RECORDS ||
      !source.every(item => isObject(item) && (isObject(item.metrics) || isObject(item.results)))) return [];
  return source;
}

export function measuredSequence(metrics) {
  // A bounded projection has a known omitted middle: never connect the two segments.
  const key = ["window_spike_counts", "spike_counts", "window_mean_v", "true_credit_by_phase"].find(name =>
    Array.isArray(metrics[name]) || metrics[name]?._projection === "bounded_sequence");
  if (!key) return null;
  const value = metrics[key];
  const finite = part => Array.isArray(part) && part.length > 0 && part.length <= MAX_RECORDS &&
    part.every(item => typeof item === "number" && Number.isFinite(item));
  if (finite(value)) return {key, length: value.length, parts: [{offset: 0, values: value}]};
  if (value?._projection === "bounded_sequence" && finite(value.head) && finite(value.tail) &&
      Number.isSafeInteger(value.item_count) && value.item_count > value.head.length + value.tail.length) {
    return {key, length: value.item_count, parts: [
      {offset: 0, values: value.head},
      {offset: value.item_count - value.tail.length, values: value.tail}
    ]};
  }
  return null;
}

export function initCockpitExperimentPlayer(selectRoute) {
  const cockpit = document.getElementById("cockpit-summary");
  if (!cockpit || document.getElementById(ROOT_ID)) return;
  const panel = document.createElement("article");
  panel.id = ROOT_ID;
  panel.className = "cockpit-experiment-player cockpit-activity";
  panel.setAttribute("data-i18n-skip", "");
  const l = (de, en) => document.documentElement.lang === "de" ? de : en;
  panel.innerHTML = `<header><div><span class="workspace-kicker"><span data-player-word="archive"></span></span><h3 data-player-word="title"></h3></div><button type="button" data-player-refresh data-player-word="refresh"></button></header>
    <p data-player-word="intro"></p>
    <div class="experiment-player-picker"><label><span data-player-word="experiment"></span> <select data-player-select></select></label><button type="button" data-player-latest data-player-word="latest"></button></div>
    <p data-player-status role="status"></p>
    <p data-player-identity></p>
    <div data-player-controls hidden><p data-player-word="walkthrough"></p>
      <div class="experiment-player-picker"><button type="button" data-player-play></button><button type="button" data-player-back data-player-word="back"></button><button type="button" data-player-next data-player-word="next"></button><label><span data-player-word="record"></span> <input type="range" min="0" max="0" value="0" data-player-position></label></div>
      <p data-player-frame></p><p data-player-trace-label></p><svg data-player-trace viewBox="0 0 300 108" role="img" aria-label="Gespeicherte Messreihe" hidden></svg><dl data-player-metrics></dl></div>
    <p><button type="button" data-player-lab data-player-word="lab"></button></p>`;
  cockpit.append(panel);
  const el = key => panel.querySelector("[data-player-" + key + "]");
  const select = el("select");
  let choices = [], records = [], position = 0, selected = "", followLatest = true;
  let timer = null, loading = false, generation = 0, partial = false;
  const words = {
    archive: ["ARCHIV / WIEDERGABE", "ARCHIVE / REPLAY"], title: ["Experiment-Player", "Experiment player"],
    refresh: ["Liste aktualisieren", "Refresh list"], experiment: ["Experiment", "Experiment"],
    latest: ["Zum neuesten Experiment", "Go to latest experiment"],
    intro: ["Standard: jüngster verfügbarer Experimentstand nach registriertem Datum. Nur bereits gespeicherte Messdatensätze; keine erneute Simulation.", "Default: the latest available experiment by recorded date. Recorded measurements only; no new simulation."],
    walkthrough: ["Wiedergabe der einzelnen gespeicherten Laufdatensätze in Dateireihenfolge (keine Echtzeit oder interpolierte Spike-Zeitreihe).", "Replay of recorded run records in file order (not real time or an interpolated spike time series)."],
    back: ["Zurück", "Previous"], next: ["Weiter", "Next"], record: ["Laufdatensatz", "Run record"],
    lab: ["Experiment-Labor öffnen", "Open experiment lab"],
  };
  let statusMessage = ["Experimentliste wird geladen …", "Loading experiment list …"];
  const setStatus = (de, en = de) => {statusMessage = [de,en]; el("status").textContent = l(...statusMessage);};
  function localize() {
    panel.querySelectorAll("[data-player-word]").forEach(node => {node.textContent = l(...words[node.dataset.playerWord]);});
    select.setAttribute("aria-label", l("Experiment auswählen", "Select experiment"));
    el("play").textContent = timer === null ? l("Abspielen", "Play") : l("Pause", "Pause");
    el("status").textContent = l(...statusMessage);
    if (records.length) frame();
  }
  function stop() {
    if (timer !== null) clearInterval(timer);
    timer = null;
    el("play").textContent = l("Abspielen", "Play");
  }
  function frame() {
    const record = records[position];
    if (!record) return;
    el("position").value = String(position);
    el("back").disabled = position === 0;
    el("next").disabled = position === records.length - 1;
    el("frame").textContent = `${position + 1} / ${records.length} · ${record.condition ?? record.run_id ?? l("Laufdatensatz", "Run record")} · Seed ${record.seed ?? l("unbekannt", "unknown")}`;
    const metrics = record.metrics || record.results;
    const seq = measuredSequence(metrics);
    const trace = el("trace");
    trace.replaceChildren();
    trace.hidden = !seq;
    el("trace-label").textContent = seq ? seq.key + (seq.parts.length > 1 ?
      l(" · gespeicherte Randpunkte; Mittelteil fehlt in der Projektion", " · recorded endpoints; middle omitted from projection") : l(" · vollständig gespeicherte Werte", " · all recorded values")) :
      l("Für diesen Datensatz ist keine unterstützte Messreihe gespeichert.", "No supported recorded measurement series for this record.");
    if (seq) {
      const values = seq.parts.flatMap(part => part.values);
      const min = Math.min(...values), max = Math.max(...values);
      const x = index => 6 + 288 * index / Math.max(1, seq.length - 1);
      const y = value => max === min ? 54 : 100 - 92 * (value - min) / (max - min);
      for (const part of seq.parts) {
        const line = document.createElementNS("http://www.w3.org/2000/svg", "polyline");
        line.setAttribute("fill", "none");
        line.setAttribute("stroke", "currentColor");
        line.setAttribute("stroke-width", "2");
        line.setAttribute("points", part.values.map((value, i) => x(part.offset + i) + "," + y(value)).join(" "));
        trace.append(line);
      }
      trace.setAttribute("aria-label", seq.key + ": " + values.length + l(" gespeicherte Werte; Minimum ", " recorded values; minimum ") + min + l(", Maximum ", ", maximum ") + max);
      el("trace-label").textContent += " · Min " + min + " / Max " + max;
    }
    const entries = Object.entries(metrics).filter(([, value]) => value === null ||
      typeof value === "boolean" || typeof value === "number" || typeof value === "string").slice(0, 40);
    el("metrics").replaceChildren(...entries.flatMap(([key, value]) => {
      const dt = document.createElement("dt"), dd = document.createElement("dd");
      dt.textContent = key; dd.textContent = value === null ? "–" : String(value);
      return [dt, dd];
    }));
  }
  async function get(path) {
    const response = await fetch(path, {cache: "no-store", headers: {Accept: "application/json"}, signal: AbortSignal.timeout(15000)});
    if (!response.ok) throw Error("HTTP " + response.status);
    return response.json();
  }
  async function load(entry) {
    const request = ++generation;
    stop(); records = []; position = 0; el("controls").hidden = true;
    el("metrics").replaceChildren();
    selected = entry?.id || "";
    if (!entry) {
      el("identity").textContent = "";
      setStatus(partial ? "Experimentliste unvollständig / nicht verfügbar." : "Keine gespeicherten Experimente vorhanden.", partial ? "Experiment list incomplete / unavailable." : "No recorded experiments available.");
      return;
    }
    const manifest = entry.manifest;
    el("identity").textContent = `${entry.id} · ${entry.date || "Zeitpunkt unbekannt"} · ${manifest.experiment_status || manifest.status || "Status unbekannt"}${entry.archived ? " · Archiv" : ""}`;
    const path = recordDataPath(entry);
    if (!path) {
      setStatus("Keine unterstützten gespeicherten JSON-Laufdatensätze für dieses Experiment. Keine Wiedergabe erfunden.", "No supported recorded JSON run records for this experiment. No replay invented.");
      return;
    }
    setStatus("Gespeicherte Daten werden gelesen …", "Reading recorded data …");
    try {
      const data = await get("/api/research-files/" + path.split("/").map(encodeURIComponent).join("/"));
      if (request !== generation) return;
      if (typeof data.content !== "string" || typeof data.size_bytes !== "number" ||
          data.size_bytes > MAX_DATA_BYTES || data.content.length > MAX_DATA_BYTES)
        throw Error("Datendatei fehlt oder überschreitet das Wiedergabelimit");
      records = experimentRecords(JSON.parse(data.content), entry.replayFormat);
      if (!records.length) {
        setStatus("Datei verfügbar, aber kein unterstütztes Format vollständiger Laufdatensätze. Keine Wiedergabe erfunden.", "File available, but not a supported complete run-record format. No replay invented.");
        return;
      }
      el("position").max = String(records.length - 1);
      el("play").disabled = records.length < 2;
      el("controls").hidden = false;
      setStatus(`${records.length} gespeicherte Datensätze · ${path}${partial ? " · Experimentliste teilweise verfügbar" : ""}`, `${records.length} recorded run records · ${path}${partial ? " · experiment list partially available" : ""}`);
      frame();
    } catch (error) {
      if (request === generation) setStatus("Keine Wiedergabe möglich: " + error.message, "Replay unavailable: " + error.message);
    }
  }
  async function refresh(force = false) {
    if (loading || document.hidden) return;
    loading = true;
    try {
      const results = await Promise.allSettled([get(API), get(API + "/archive"), get("/api/research/reviews")]);
      partial = results.slice(0,2).some(result => result.status !== "fulfilled" || !Array.isArray(result.value.experiments)) || results[2].status!=="fulfilled";
      const items = results.slice(0,2).map(result => result.status === "fulfilled" ? result.value.experiments : []);
      const local = results[2].status==="fulfilled" && results[2].value.local_data_reviews?.status==="verified" ? results[2].value.local_data_reviews.items : [];
      if (results.every(result => result.status === "rejected")) {
        choices = []; select.replaceChildren(); select.disabled = true;
        await load(null); return;
      }
      choices = experimentChoices(...items, local);
      select.replaceChildren(...choices.map(choice => new Option(
        `${choice.id} · ${choice.date || "Datum unbekannt"}${choice.archived ? " · Archiv" : ""}`, choice.id
      )));
      select.disabled = choices.length === 0;
      const target = followLatest ? choices[0] : choices.find(choice => choice.id === selected);
      if (target) select.value = target.id;
      if (!target && !followLatest) {
        select.selectedIndex = -1;
        await load(null);
        setStatus("Gewähltes Experiment momentan nicht in der Liste. Zum neuesten Experiment wechseln oder Liste aktualisieren.", "Selected experiment not currently listed. Choose the latest experiment or refresh the list.");
      } else {
        if (force || target?.id !== selected || !records.length) await load(target);
      }
    } finally {loading = false;}
  }
  select.addEventListener("change", () => {
    followLatest = false; load(choices.find(choice => choice.id === select.value));
  });
  el("latest").addEventListener("click", () => {
    followLatest = true; if (choices[0]) {select.value = choices[0].id; load(choices[0]);} else refresh();
  });
  el("refresh").addEventListener("click", () => refresh(true));
  el("lab").addEventListener("click", () => selectRoute("science", "experiments"));
  el("position").addEventListener("input", () => {stop(); position = Number(el("position").value); frame();});
  el("back").addEventListener("click", () => {stop(); position = Math.max(0, position - 1); frame();});
  el("next").addEventListener("click", () => {stop(); position = Math.min(records.length - 1, position + 1); frame();});
  el("play").addEventListener("click", () => {
    if (timer !== null) {stop(); return;}
    if (records.length < 2) return;
    if (position === records.length - 1) {position = 0; frame();}
    el("play").textContent = l("Pause", "Pause");
    timer = setInterval(() => {
      position += 1; frame();
      if (position >= records.length - 1 || document.hidden) stop();
    }, 750);
  });
  // Preserve one actual archival player. In beginner view it is available on
  // demand in a disclosure; it never duplicates the player or manufactures data.
  const replay = document.getElementById("mhrn-beginner-replay");
  const mount = document.getElementById("mhrn-beginner-replay-mount");
  function visible() {
    return !document.hidden && !panel.closest("[hidden], details:not([open])") && panel.getClientRects().length > 0;
  }
  function syncPlacement() {
    const target = mount && document.body.dataset.beginnerHome === "true" ? mount : cockpit;
    if (panel.parentElement !== target) {stop(); target.append(panel);}
    if (visible()) refresh(); else stop();
  }
  replay?.addEventListener("toggle", () => {if (visible()) refresh(); else stop();});
  window.addEventListener("mhrn:beginner-presentation", syncPlacement);
  window.addEventListener("mhrn:route", event => {
    stop();
    if (event.detail?.area === "dashboard" && event.detail?.route === "overview") syncPlacement();
  });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) stop();
    else if (visible()) refresh();
  });
  const refreshTimer = setInterval(() => {
    if (followLatest && timer === null && visible()) refresh();
  }, 60000);
  window.addEventListener("beforeunload", () => {stop(); clearInterval(refreshTimer);}, {once: true});
  document.addEventListener("mhrn:language-change", localize);
  localize();
  syncPlacement();
}
