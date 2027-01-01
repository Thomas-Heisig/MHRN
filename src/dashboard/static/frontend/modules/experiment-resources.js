/** Optional observation of an experiment runner, not scientific evidence. */
import { visiblePoll } from "../core/polling-governor.js";
const id = value => document.getElementById(value);
const finite = value => typeof value === "number" && Number.isFinite(value) && value >= 0;
const fmt = (value, units = "", precision = 1) => finite(value) ? `${value.toLocaleString("de-DE", {maximumFractionDigits:precision})}${units}` : "Nicht erfasst";
const bytes = value => finite(value) ? fmt(value / 1024**3, " GiB", 2) : "Nicht erfasst";
const text = (key, value) => {const node=id(`workflow-resource-${key}`);if(node)node.textContent=value;};

export function resourceMonitoringEnabled() {
  return id("workflow-resource-enabled")?.checked === true;
}

export function resourceRecordText(record) {
  if(!record || typeof record !== "object")return "Nicht erfasst";
  if (record.status === "supervised_condition_samples" || record.status === "incomplete_condition_samples") {
    const conditions = Object.entries(record.conditions || {}).filter(([,value])=>value && typeof value === "object");
    const rows = conditions.map(([name,value])=>`${name}: ${value.status || "unbekannt"} · Wandzeit ${fmt(value.elapsed_seconds," s")} · RSS-Stichprobenmaximum ${bytes(value.peak_sampled_rss > 0 ? value.peak_sampled_rss : null)}`);
    return [record.status === "supervised_condition_samples" ? "Protokollgebundene CPU-Prozessbaum-Supervision" : "Unvollständige Protokoll-Supervision", ...rows, "Keine zusätzliche allgemeine CPU/GPU- oder Arbeitszählerbeobachtung; keine Evidenz"].join(" · ");
  }
  return [`${fmt(record.elapsed_seconds," s")} / ${fmt(record.sample_count," Stichproben",0)}`,`CPU-Maximum ${fmt(record.peak?.host_cpu_percent," %")}`,`RAM-Host-Maximum ${bytes(record.peak?.host_ram_used_bytes)}`,`RSS-Maximum ${bytes(record.peak?.dashboard_tree_rss_bytes)}`,`Runner-Ticks ${fmt(record.workload?.observed_ticks,"",0)}`,`Ticks/Wandsekunde ${fmt(record.workload?.observed_ticks_per_wall_second," /s")}`,`Neuron-Updates ${fmt(record.workload?.neuron_tick_updates,"",0)}`,`Synapsenoperationen ${fmt(record.workload?.synapse_operations,"",0)}`,"Host/Prozessbaum-Stichproben; keine exklusive Zuordnung"].join(" · ");
}

export function renderResourceObservation(record) {
  const latest = record?.latest;
  const peak = record?.peak;
  const work = record?.workload;
  text("status",record ? `${record.experiment_id || "Experiment unbekannt"} · ${record.status === "sampling" ? "Messung läuft" : record.status === "completed_sampling" ? "Messung beendet (kein Versuchsurteil)" : "Messung nicht verfügbar"}` : "Keine Messung aktiv");
  text("age",latest?.captured_at ? `Letzte Stichprobe: ${latest.captured_at}` : "Noch keine Stichprobe");
  text("samples",fmt(record?.sample_count,"",0));
  text("elapsed",fmt(record?.elapsed_seconds," s"));
  text("cpu",fmt(latest?.host_cpu_percent," %"));
  text("cpu-peak",fmt(peak?.host_cpu_percent," %"));
  text("process-cpu",fmt(latest?.dashboard_process_cpu_percent," %"));
  text("process-cpu-peak",fmt(peak?.dashboard_process_cpu_percent," %"));
  text("ram",`${bytes(latest?.host_ram_used_bytes)} / ${bytes(latest?.host_ram_total_bytes)}`);
  text("available",bytes(latest?.host_ram_available_bytes));
  text("ram-peak",bytes(peak?.host_ram_used_bytes));
  text("rss",bytes(latest?.dashboard_tree_rss_bytes));
  text("rss-peak",bytes(peak?.dashboard_tree_rss_bytes));
  text("ticks",fmt(work?.observed_ticks,"",0));
  text("rate",fmt(work?.observed_ticks_per_wall_second," /s"));
  text("neuron-ops",fmt(work?.neuron_tick_updates,"",0));
  text("synapse-ops",fmt(work?.synapse_operations,"",0));
  const gpu = record?.gpu;
  const rows = Array.isArray(gpu?.devices) ? gpu.devices : [];
  const gpuList=id("workflow-resource-gpu");
  if(gpuList){
    const nodes=rows.map(device=>{const li=document.createElement("li");li.textContent=`GPU ${device.physical_index} (${device.name}): ${fmt(device.utilization_percent," %")} · VRAM ${bytes(device.vram_used_bytes)} / ${bytes(device.vram_total_bytes)} · Stichprobenmaximum ${bytes(gpu.sampled_vram_peak_bytes?.[device.physical_index])}`;return li;});
    if(!nodes.length){const li=document.createElement("li");li.textContent="GPU/VRAM nicht erfasst (Provider nicht verfügbar, Abfrage noch offen oder zu kurzer Lauf).";nodes.push(li);}
    gpuList.replaceChildren(...nodes);
  }
  text("gpu-at",gpu?.captured_at ? `Letzte GPU-Abfrage: ${gpu.captured_at}` : "Keine GPU-Stichprobe");
}

export function mountExperimentResources(form) {
  if (!form || id("workflow-resource-monitor")) return;
  const panel=document.createElement("section");panel.id="workflow-resource-monitor";panel.className="research-contract-card";
  const metrics=[['elapsed','Beobachtungsdauer'],['samples','Stichproben'],['cpu','CPU (Host)'],['cpu-peak','CPU Stichprobenmaximum'],['process-cpu','CPU Dashboard-Prozess (mehrkernig >100 %)'],['process-cpu-peak','CPU Prozess Stichprobenmaximum'],['ram','RAM Host belegt / gesamt'],['available','RAM Host verfügbar'],['ram-peak','RAM Host Stichprobenmaximum'],['rss','RSS Dashboard-Prozessbaum'],['rss-peak','RSS Stichprobenmaximum'],['ticks','Beobachtete Runner-Ticks'],['rate','Beobachtete Ticks je Wandsekunde'],['neuron-ops','Neuron-Tick-Updates'],['synapse-ops','Synapsenoperationen']];
  panel.innerHTML=`<div class="panel-title"><div><h3>Ressourcen und Arbeitsleistung</h3><p>Optionale Betriebsbeobachtung während des Experiment-Runners; keine Evidenzbewertung.</p></div></div><label><input id="workflow-resource-enabled" type="checkbox" checked> Messung für neu gestartete registrierte und Runtime-Workflow-Läufe aktivieren</label><p id="workflow-resource-status" role="status">Keine Messung aktiv</p><small id="workflow-resource-age">Noch keine Stichprobe</small><dl class="workflow-resource-grid">${metrics.map(([key,label])=>`<div><dt>${label}</dt><dd id="workflow-resource-${key}">Nicht erfasst</dd></div>`).join("")}</dl><h4>GPU / VRAM (Host-Geräte, nicht der CUDA-Nachweis)</h4><ul id="workflow-resource-gpu"><li>GPU/VRAM nicht erfasst</li></ul><small id="workflow-resource-gpu-at"></small><p>Host- und Prozessbaumwerte sind nicht exklusiv dem Experiment zurechenbar. RSS kann geteilte Speicherseiten mehrfach zählen. Maxima beziehen sich nur auf Stichproben. Arbeitszähler werden nach dem Lauf aus expliziten Runner-Messwerten angezeigt, nicht aus Konfigurationen geschätzt. Direkte Pair-STDP-Aufrufe und eigenständige CLI-Experimente verwenden diese Beobachtung noch nicht. Nicht unterstützte Felder bleiben unbekannt. Sehr kurze Läufe können keine oder wenige Stichproben haben.</p>`;
  const style=document.createElement("style");style.textContent="#workflow-resource-monitor{min-width:0;overflow-wrap:anywhere}.workflow-resource-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,150px),1fr));gap:8px}.workflow-resource-grid>div{min-width:0;padding:8px;border:1px solid var(--border-color,#34444d);border-radius:8px}.workflow-resource-grid dt{font-size:.77rem;opacity:.85}.workflow-resource-grid dd{margin:4px 0 0;font-weight:650;overflow-wrap:anywhere}#workflow-resource-gpu li{overflow-wrap:anywhere}";panel.append(style);
  form.insertAdjacentElement("afterend",panel);
  const refresh=visiblePoll(async()=>{
    try{const response=await fetch("/api/experiment/resources",{cache:"no-store",headers:{Accept:"application/json"}});if(!response.ok)throw Error("unavailable");const payload=await response.json();renderResourceObservation(payload.active ?? payload.last);}
    catch{renderResourceObservation(null);text("status","Ressourcenmessung nicht verfügbar");}
  },"#workflow-resource-monitor");
  refresh();window.setInterval(refresh,2000);
}
