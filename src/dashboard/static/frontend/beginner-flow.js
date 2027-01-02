"use strict";

// Read existing status and I/O polling events only. There is deliberately no
// second network request, simulated activity, or per-edge causality inference.
const MOTION_KEY = "mhrn-beginner-flow-motion-v1";
const MAX_SAMPLE_AGE_MS = 30_000;
const words = Object.freeze({
  title: ["Ein Blick ins lebende Netzwerk", "A look inside the live network"],
  intro: ["Leuchtende Knoten zeigen neu beobachtete Aktivität. Die Pfeile sind ein Schema, keine gemessenen Signalwege. Ohne neue Werte bleibt alles still.", "Glowing nodes indicate newly observed activity. Arrows are illustrative, not measured signal paths. Without new values, everything stays still."],
  input: ["Eingang", "Input"], neurons: ["Neuronen", "Neurons"], synapses: ["Synapsen", "Synapses"], learning: ["Lernen", "Learning"], output: ["Ausgang", "Output"],
  deltaSpikes: ["Spikes seit Stichprobe", "Spikes since sample"], lastTick: ["Spikes im letzten Tick", "Spikes in last tick"], inventory: ["Verbindungen (Bestand)", "Connections (inventory)"], deltaWeights: ["Gewichtsänderungen seit Stichprobe", "Weight updates since sample"], cells: ["Zellen", "Cells"],
  measurement: ["Messung", "Measurement"], coreTick: ["Kern-Tick", "Core tick"], ioTick: ["I/O-Tick", "I/O tick"],
  unknown: ["Nicht verfügbar / keine neue Stichprobe", "Unavailable / no new sample"],
  motion: ["Animation", "Animation"], reduced: ["Reduzierte Bewegung ist systemweit aktiviert.", "Reduced motion is enabled in your system."],
  paused: ["Keine laufende Runtime oder keine neue Aktivität. Keine Bewegung.", "No running runtime or new activity. No motion."],
  unbound: ["Die aktuelle Messquelle ist noch nicht bestätigt. Keine Bewegung über einen Neustart oder eine Wiederherstellung hinweg.", "The current measurement source is not confirmed yet. No animation across restart or restore."],
  note: ["I/O: beobachtete Spikes von Eingangs- und Ausgangszellen zwischen zwei Abrufen. Lernen: Änderungen der STDP- und Reward-Zähler bei angeschlossenem Lernmodul. Das beweist weder Signalkausalität noch erfolgreiches Lernen. Synapsen zeigen nur den Bestand; einzelne Kantenereignisse liegen hier nicht vor.", "I/O: spikes of input and output populations observed between two fetches. Learning: differences in STDP and reward counters when the learning engine is attached. This proves neither causal signal flow nor successful learning. Synapses show inventory only; individual edge events are not available here."],
});
const labels = () => document.documentElement.lang === "de" ? 0 : 1;
const t = key => words[key][labels()];
const finiteCount = value => Number.isSafeInteger(value) && value >= 0 ? value : null;
const fresh = sample => sample && Number.isFinite(sample.at) && sample.at > 0 && Date.now() >= sample.at && Date.now() - sample.at <= MAX_SAMPLE_AGE_MS;
const delta = (a, b) => a !== null && b !== null && b >= a ? b - a : null;
const number = value => value === null ? "—" : new Intl.NumberFormat(labels() === 0 ? "de-DE" : "en-US").format(value);
const generation = value => typeof value === "string" && /^[a-f0-9]{32}$/.test(value) ? value : null;
const coreGeneration = status => generation(status?.runtime?.observation_generation);
const ioGeneration = data => generation(data?.observation_generation);
const runtimeState = status => status?.runtime && Object.hasOwn(status.runtime,"observation_controller_state")
  ? status.runtime.observation_controller_state : status?.runtime?.controller_state || status?.runtime?.state || status?.status;
const readMotion = () => { try { return localStorage.getItem(MOTION_KEY) !== "off"; } catch (_) { return true; } };
const nodeKeys = ["input", "neurons", "synapses", "learning", "output"];
const captions = {input:"deltaSpikes", neurons:"lastTick", synapses:"inventory", learning:"deltaWeights", output:"deltaSpikes"};

export function initBeginnerFlow() {
  const root = document.getElementById("mhrn-beginner-flow");
  if (!root || root.dataset.flowInitialized) return;
  root.dataset.flowInitialized = "true";
  root.innerHTML = `<header class="mhrn-beginner-flow-heading"><h3 id="mhrn-beginner-flow-title" data-flow-word="title"></h3><button type="button" id="mhrn-beginner-motion" data-flow-word="motion" aria-pressed="true"></button></header>
    <p data-flow-word="intro"></p><p id="mhrn-beginner-flow-time"></p>
    <ol class="mhrn-beginner-flow-grid">${nodeKeys.map((key, index) => `<li data-flow-node="${key}" class="mhrn-beginner-flow-node"><span class="mhrn-flow-orb mhrn-flow-orb-${key}" aria-hidden="true"><span>${["↦", "∴", "⋈", "✧", "↦"][index]}</span></span><strong data-flow-word="${key}"></strong><strong class="mhrn-flow-value" data-flow-value>—</strong><small data-flow-word="${captions[key]}"></small><small data-flow-extra></small></li>`).join("")}</ol>
    <p id="mhrn-beginner-flow-motion-note" class="mhrn-flow-note"></p><p class="mhrn-flow-note" data-flow-word="note"></p>`;
  const nodes = Object.fromEntries([...root.querySelectorAll("[data-flow-node]")].map(node => [node.dataset.flowNode,node]));
  const motionButton = root.querySelector("#mhrn-beginner-motion");
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  let motion = readMotion();
  let core = null;
  let io = null;
  let lastCoreDelta = null;
  let lastIODeltas = [null, null];
  const visible = () => document.body.dataset.beginnerHome === "true" && !document.hidden;
  const canPulse = () => visible() && motion && !reduced.matches && fresh(core) && coreGeneration(core.status) !== null && runtimeState(core.status) === "running";
  const clearPulse = node => { delete node.dataset.livePulse; };
  const clearAll = () => Object.values(nodes).forEach(clearPulse);
  function pulse(key, value) {
    const node = nodes[key];
    if (!canPulse() || value === null || value <= 0) { clearPulse(node); return; }
    node.dataset.livePulse = "true";
    // Poll cadence exceeds this bounded one-shot pulse. Keep a cleanup fallback
    // when the tab changes or reduced-motion cancels the animation.
    window.setTimeout(() => clearPulse(node), 1200);
  }
  function setText(node, value) { if (node.textContent !== value) node.textContent = value; }
  function setValue(key, value, count = null) {
    const node = nodes[key];
    setText(node.querySelector("[data-flow-value]"), number(value));
    setText(node.querySelector("[data-flow-extra]"), count === null ? "" : `${number(count)} ${t("cells")}`);
  }
  function paint() {
    if (!visible()) { clearAll(); return; }
    motionButton.setAttribute("aria-pressed", String(motion));
    const status = fresh(core) ? core.status : null;
    const data = fresh(io) ? io.data : null;
    const system = status?.system;
    const boundIO = data && coreGeneration(status) !== null && coreGeneration(status) === ioGeneration(data);
    setValue("input", boundIO ? lastIODeltas[0] : null, finiteCount(data?.input_count));
    setValue("neurons", finiteCount(system?.spikes_last_tick), finiteCount(system?.neurons));
    setValue("synapses", finiteCount(system?.synapses));
    setValue("learning", coreGeneration(status) !== null && status?.learning?.engine_attached === true ? lastCoreDelta : null);
    setValue("output", boundIO ? lastIODeltas[1] : null, finiteCount(data?.output_count));
    const coreTick = finiteCount(system?.tick);
    const ioTick = finiteCount(data?.current_tick);
    const detail = coreTick === null && ioTick === null ? t("unknown") : `${t("measurement")}: ${t("coreTick")} ${number(coreTick)} · ${t("ioTick")} ${number(ioTick)}`;
    setText(root.querySelector("#mhrn-beginner-flow-time"), detail);
    setText(root.querySelector("#mhrn-beginner-flow-motion-note"), reduced.matches ? t("reduced") : coreGeneration(status) === null ? t("unbound") : runtimeState(status) !== "running" ? t("paused") : "");
    if (!canPulse()) clearAll();
    if (!boundIO) { clearPulse(nodes.input); clearPulse(nodes.output); }
  }
  function localize() {
    root.querySelectorAll("[data-flow-word]").forEach(element => setText(element,t(element.dataset.flowWord)));
    motionButton.setAttribute("aria-label",t("motion"));
    paint();
  }
  function learningDelta(previous, current) {
    const before = previous?.learning;
    const after = current?.learning;
    if (before?.engine_attached !== true || after?.engine_attached !== true) return null;
    const stdp = delta(finiteCount(before.stdp_updates), finiteCount(after.stdp_updates));
    const reward = delta(finiteCount(before.reward_updates), finiteCount(after.reward_updates));
    // Do not let an increase in one counter hide a reset in the other.
    return stdp !== null && reward !== null ? finiteCount(stdp + reward) : null;
  }
  window.addEventListener("mhrn:global-status", ({detail}) => {
    const stamp = detail?.statusObservedAt;
    const status = Number.isFinite(stamp) && stamp > 0 && Date.now() >= stamp && Date.now()-stamp <= MAX_SAMPLE_AGE_MS ? detail?.status || null : null;
    // Gate-only updates often republish the same receipt: do not recreate or
    // refresh neural activity from those unrelated events.
    if (status && core?.at === stamp && core.status === status) {paint();return;}
    const previous = fresh(core) ? core.status : null;
    const tick = finiteCount(status?.system?.tick);
    const prevTick = finiteCount(previous?.system?.tick);
    const epoch = coreGeneration(status);
    const sameGeneration = epoch !== null && epoch === coreGeneration(previous);
    const newTick = sameGeneration && runtimeState(previous) === "running" && tick !== null && prevTick !== null && tick > prevTick;
    core = status ? {status, at:stamp} : null;
    if (!sameGeneration) {
      clearAll();
      lastIODeltas = [null, null];
      if (epoch === null || ioGeneration(io?.data) !== epoch) io = null;
    }
    lastCoreDelta = newTick ? learningDelta(previous, status) : null;
    paint();
    if (newTick) {
      pulse("neurons", finiteCount(status?.system?.spikes_last_tick));
      pulse("learning", lastCoreDelta);
    } else { clearPulse(nodes.neurons); clearPulse(nodes.learning); }
  });
  window.addEventListener("mhrn:io-flow", ({detail}) => {
    const data = detail?.source === "live_runtime" ? detail : null;
    const previous = fresh(io) ? io.data : null;
    const tick = finiteCount(data?.current_tick);
    const prevTick = finiteCount(previous?.current_tick);
    const epoch = ioGeneration(data);
    const sameGeneration = epoch !== null && epoch === ioGeneration(previous);
    const boundCore = epoch !== null && fresh(core) && epoch === coreGeneration(core.status);
    const newTick = sameGeneration && boundCore && tick !== null && prevTick !== null && tick > prevTick;
    io = data ? {data, at:Date.now()} : null;
    lastIODeltas = newTick ? [delta(finiteCount(previous.total_input_spikes), finiteCount(data.total_input_spikes)), delta(finiteCount(previous.total_output_spikes), finiteCount(data.total_output_spikes))] : [null, null];
    paint();
    const running = data?.observation_controller_state === "running";
    pulse("input", running ? lastIODeltas[0] : null);
    pulse("output", running ? lastIODeltas[1] : null);
  });
  motionButton.addEventListener("click", () => {
    motion = !motion;
    try { localStorage.setItem(MOTION_KEY, motion ? "on" : "off"); } catch (_) {}
    paint();
  });
  reduced.addEventListener?.("change", paint);
  document.addEventListener("mhrn:language-change", localize);
  window.addEventListener("mhrn:beginner-presentation", paint);
  document.addEventListener("visibilitychange", paint);
  const timer = setInterval(paint, 5000);
  window.addEventListener("beforeunload", () => clearInterval(timer), {once:true});
  localize();
}
