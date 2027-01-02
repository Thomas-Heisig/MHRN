"use strict";

import { openFMFile } from "./file-viewer.js";
import { mountExperimentResources, resourceMonitoringEnabled, resourceRecordText } from "./frontend/modules/experiment-resources.js";

function byId(id) {
  return document.getElementById(id);
}

function escapeHtml(value) {
  if (value == null) return "";
  const div = document.createElement("div");
  div.textContent = String(value);
  return div.innerHTML;
}

function renderExperimentRunStatus(status) {
  const normalized = String(status || "unknown").toLowerCase();
  if (normalized === "completed") {
    return '<span class="experiment-run-status is-complete" title="Technisch abgeschlossen; kein Evidenzurteil" aria-label="Technisch abgeschlossen; kein Evidenzurteil">✓✓</span>';
  }
  if (normalized === "failed") {
    return '<span class="experiment-run-status is-failed" title="Fehlgeschlagen" aria-label="Fehlgeschlagen">✕</span>';
  }
  if (["running", "active"].includes(normalized)) {
    return '<span class="experiment-run-status is-running" title="Läuft gerade" aria-label="Läuft gerade">◷</span>';
  }
  return '<span class="experiment-run-status is-empty" title="Noch nicht ausgeführt" aria-label="Noch nicht ausgeführt">—</span>';
}

async function fetchJson(url, options = {}) {
  const response = await fetch(url, {
    ...options,
    headers: { "Content-Type": "application/json", "Cache-Control": "no-store", ...(options.headers || {}) },
  });
  const data = await response.json();
  if (!response.ok || data.ok === false) {
    throw new Error(data.error || `HTTP ${response.status}`);
  }
  return data;
}

const RESEARCH_HELP = Object.freeze({
  seeds: "Seeds initialisieren die deterministischen Zufallsprozesse. Derselbe Seed-Satz über Kontroll- und Treatmentbedingungen ermöglicht gepaarte Vergleiche; mehrere unabhängige Seeds prüfen Robustheit.",
  ticks: "Ticks sind simulierte Zeitschritte. Mehr Ticks bedeuten nicht automatisch stärkere Evidenz; das registrierte Protokoll definiert das notwendige Beobachtungsfenster.",
  preregistration: "Eine eingefrorene Preregistrierung bindet Forschungsfrage, Hypothese, primäre Outcomes, Kontrollen, Seed-Strategie und Auswertungsgrenzen vor einem bestätigenden Lauf.",
  humanReview: "Human Review dokumentiert die menschliche Prüfung von Artefakten und Interpretation. REVIEWED/READY bedeutet nicht automatisch, dass eine Hypothese bestätigt ist.",
  eligibility: "Confirmatory Eligibility erfordert die Einhaltung des eingefrorenen Research Contracts. Unzureichende Seeds oder Vertragsabweichungen stufen den Lauf auf explorativ herunter bzw. blockieren ihn serverseitig.",
  proposal: "Neue Forschungsfragen werden zunächst als PROPOSED im Experimentartefakt gespeichert. Erst nach menschlicher Prüfung dürfen sie in den kanonischen Registry-Zyklus übernommen werden.",
});

function parseSeedExpression(expression) {
  const values = [];
  for (const token of String(expression || "").split(",")) {
    const part = token.trim();
    if (!part) continue;
    const range = part.match(/^(-?\d+)\s*-\s*(-?\d+)$/);
    if (range) {
      const start = Number(range[1]);
      const end = Number(range[2]);
      const step = start <= end ? 1 : -1;
      for (let value = start; value !== end + step; value += step) values.push(value);
    } else if (/^-?\d+$/.test(part)) {
      values.push(Number(part));
    }
  }
  return [...new Set(values)];
}

function seedSuggestion(minimum) {
  const count = Number(minimum || 1);
  if (count <= 1) return "101";
  return `101-${100 + count}`;
}

function resolveRelativeResearchPath(currentPath, href) {
  if (!href || /^(?:https?:|mailto:|data:|#|\/)/i.test(href)) return href;
  const raw = href.replace(/\\_/g, "_").split("#")[0].split("?")[0];
  const base = String(currentPath || "").split("/").slice(0, -1);
  const stack = [];
  for (const part of [...base, ...raw.split("/")]) {
    if (!part || part === ".") continue;
    if (part === "..") {
      if (!stack.length) return null;
      stack.pop();
      continue;
    }
    stack.push(part);
  }
  return stack.join("/");
}

function mermaidForContract(contract) {
  if (!contract) return "";
  const rq = contract.research_question || contract.question || "RQ";
  const hyp = contract.hypothesis || "Hypothesis";
  const protocol = contract.id || "Protocol";
  const lines = [
    "```mermaid",
    "graph TD",
    `    RQ[\"${rq}\"] --> H[\"${hyp}\"]`,
    `    H --> P[\"${protocol}\"]`,
  ];
  (contract.controls || []).forEach((item, idx) => lines.push(`    P --> C${idx}[\"Control: ${String(item).replace(/\"/g, "'")}\"]`));
  (contract.treatments || []).forEach((item, idx) => lines.push(`    P --> T${idx}[\"Treatment: ${String(item).replace(/\"/g, "'")}\"]`));
  lines.push("    P --> M[\"Measured outcomes\"]");
  (contract.primary_outcomes || []).forEach((item, idx) => lines.push(`    M --> O${idx}[\"${String(item).replace(/\"/g, "'")}\"]`));
  lines.push("```");
  return lines.join("\n");
}

export class ExperimentWorkflowPanel {
  constructor({ onCompleted = null } = {}) {
    this.onCompleted = onCompleted;
    this.questions = [];
    this.facets = {};
    this.hypotheses = [];
    this.protocols = [];
    this.nextExperimentId = "";
    this.activePreset = null;
    this.activeContract = null;
    this.lastResult = null;
    this.currentViewerPath = "";
    this.elements = {
      question: byId("workflow-question"),
      hypothesis: byId("workflow-hypothesis"),
      experimentId: byId("workflow-experiment-id"),
      title: byId("workflow-title"),
      conditions: byId("workflow-conditions"),
      conditionProfile: byId("workflow-condition-profile"),
      seeds: byId("workflow-seeds"),
      protocol: byId("workflow-protocol"),
      ticks: byId("workflow-ticks"),
      notes: byId("workflow-notes"),
      run: byId("workflow-run"),
      batchOpen: byId("workflow-batch-open"),
      batchDialog: byId("workflow-batch-dialog"),
      batchForm: byId("workflow-batch-form"),
      batchId: byId("workflow-batch-id"),
      batchTicks: byId("workflow-batch-ticks"),
      batchSeeds: byId("workflow-batch-seeds"),
      batchTitlePrefix: byId("workflow-batch-title-prefix"),
      batchProtocols: byId("workflow-batch-protocols"),
      batchStatus: byId("workflow-batch-status"),
      batchResult: byId("workflow-batch-result"),
      batchStart: byId("workflow-batch-start"),
      status: byId("workflow-status"),
      progressBar: byId("workflow-progress-bar"),
      progressLabel: byId("workflow-progress-label"),
      progressValue: byId("workflow-progress-value"),
      result: byId("workflow-result"),
    };
    this._ensureResearchUX();
    this._bindEvents();
    this._bindBatchWorkflow();
    this._installViewerEnhancements();
  }

  _ensureResearchUX() {
    const form = this.elements.protocol?.closest(".workflow-form-grid") || this.elements.run?.closest("section");
    if (!form) return;
    mountExperimentResources(form);

    const labels = [...form.querySelectorAll("label")];
    for (const label of labels) {
      const text = (label.textContent || "").toLowerCase();
      if (text.includes("seed")) label.title = RESEARCH_HELP.seeds;
      if (text.includes("tick")) label.title = RESEARCH_HELP.ticks;
      if (text.includes("protokoll")) label.title = RESEARCH_HELP.preregistration;
    }

    if (!byId("workflow-research-contract")) {
      const contract = document.createElement("section");
      contract.id = "workflow-research-contract";
      contract.className = "research-contract-card";
      contract.innerHTML = `
        <div class="panel-title">
          <div><h3>Research Contract <span title="${escapeHtml(RESEARCH_HELP.preregistration)}">ⓘ</span></h3><p>Vorgaben aus Protocol Registry und eingefrorener Preregistrierung vor dem Start.</p></div>
          <span id="workflow-contract-eligibility" class="gate-badge pending" title="${escapeHtml(RESEARCH_HELP.eligibility)}">NOT EVALUATED</span>
        </div>
        <div id="workflow-contract-content" class="research-contract-content">Protokoll auswählen, um Vorgaben anzuzeigen.</div>`;
      form.insertAdjacentElement("afterend", contract);
    }

    if (!byId("workflow-experiment-library")) {
      const library = document.createElement("section");
      library.id = "workflow-experiment-library";
      library.className = "experiment-library-card";
      this._viewMode = localStorage.getItem("mhrn-exp-library-view") || "grid";
      this._sortMode = localStorage.getItem("mhrn-exp-library-sort") || "date-desc";
      library.innerHTML = `
        <div class="panel-title">
          <div><span class="workspace-kicker">RESEARCH ORGANIZER</span><h3>Experimentreihen &amp; Archiv</h3><p>Reihen laufen über den kontrollierten Batch-Workflow. Abgeschlossene Experimente bleiben unverändert und können aus der aktiven Ansicht ins Archiv verschoben werden.</p></div>
          <div class="experiment-library-actions"><button type="button" id="workflow-series-open" class="btn-primary">Neue Reihe</button><button type="button" id="workflow-library-refresh" class="btn-secondary" title="Experimentliste aktualisieren" aria-label="Experimentliste aktualisieren">↻</button></div>
        </div>
        <div class="experiment-library-summary"><span id="workflow-series-count">0 Reihen</span><span id="workflow-active-count">0 aktiv</span><span id="workflow-archived-count">0 archiviert</span></div>
        <div class="experiment-library-view-toolbar">
          <div class="exp-view-toggle">
            <button type="button" class="exp-view-btn" data-exp-view="grid" title="Grid-Ansicht" aria-label="Grid-Ansicht">▦</button>
            <button type="button" class="exp-view-btn" data-exp-view="list" title="Listen-Ansicht" aria-label="Listen-Ansicht">☰</button>
          </div>
          <label class="exp-sort-label">Sortieren<select id="exp-library-sort" class="exp-sort-select">
            <option value="date-desc">Neueste zuerst</option>
            <option value="date-asc">Älteste zuerst</option>
            <option value="name-asc">A–Z</option>
            <option value="name-desc">Z–A</option>
            <option value="status">Status</option>
          </select></label>
        </div>
        <section class="experiment-series-section"><div class="experiment-library-section-head"><h4>Aktive Experimentreihen</h4><small>Jede Reihe ist separat technisch bewertbar.</small></div><div id="workflow-experiment-series" class="experiment-series-list"><p class="experiment-library-empty">Lade Reihen …</p></div></section>
        <div class="experiment-library-grid">
          <section><h4>Aktive Experimente</h4><div id="workflow-active-experiments" class="experiment-library-list"><p class="experiment-library-empty">Lade Experimente …</p></div></section>
          <details id="workflow-archive-section" class="experiment-archive-section"><summary><span>Archiv</span><span id="workflow-archive-summary-count">0 archiviert</span></summary><div class="experiment-archive-toolbar"><label for="workflow-archive-search">Archiv durchsuchen</label><input id="workflow-archive-search" type="search" placeholder="ID, Status oder Forschungsfrage" autocomplete="off"><span id="workflow-archive-search-count"></span></div><div class="experiment-library-section-head"><h4>Archivierte Reihen</h4></div><div id="workflow-archived-series" class="experiment-series-list"><p class="experiment-library-empty">Keine archivierten Reihen.</p></div><div class="experiment-library-section-head"><h4>Archivierte Einzelexperimente</h4></div><div id="workflow-archived-experiments" class="experiment-library-list"><p class="experiment-library-empty">Archiv ist leer.</p></div></details>
        </div>`;
      form.insertAdjacentElement("afterend", library);
      byId("workflow-series-open")?.addEventListener("click", () => this._openBatchWorkflow());
      byId("workflow-library-refresh")?.addEventListener("click", () => this._loadExperimentCollections());
      byId("workflow-archive-search")?.addEventListener("input", (event) => {
        this._archiveSearch = event.target.value || "";
        this._applyArchiveSearch();
      });
      library.addEventListener("click", (event) => this._handleExperimentLibraryAction(event));

      // View mode toggle
      library.querySelectorAll("[data-exp-view]").forEach((btn) => {
        btn.classList.toggle("active", btn.dataset.expView === this._viewMode);
        btn.addEventListener("click", () => {
          this._viewMode = btn.dataset.expView;
          localStorage.setItem("mhrn-exp-library-view", this._viewMode);
          library.querySelectorAll("[data-exp-view]").forEach((b) => b.classList.toggle("active", b.dataset.expView === this._viewMode));
          const list = byId("workflow-active-experiments");
          if (list) { list.dataset.expView = this._viewMode; }
          const archivedList = byId("workflow-archived-experiments");
          if (archivedList) { archivedList.dataset.expView = this._viewMode; }
        });
      });

      // Sort
      const sortSelect = byId("exp-library-sort");
      if (sortSelect) {
        sortSelect.value = this._sortMode;
        sortSelect.addEventListener("change", () => {
          this._sortMode = sortSelect.value;
          localStorage.setItem("mhrn-exp-library-sort", this._sortMode);
          this._loadExperimentCollections();
        });
      }

      this._loadExperimentCollections();
    }

    if (!byId("workflow-result-actions")) {
      const actions = document.createElement("section");
      actions.id = "workflow-result-actions";
      actions.className = "workflow-result-actions";
      actions.hidden = true;
      actions.innerHTML = `
        <div class="panel-title"><div><h3>Abgeschlossener Lauf</h3><p>Berichte und Rohdaten direkt unter dem aktuellen Lauf öffnen.</p></div></div>
        <div class="button-group">
          <button type="button" id="workflow-open-report" class="btn-primary">Open Scientific Report</button>
          <button type="button" id="workflow-open-summary" class="btn-secondary">Open Summary</button>
          <button type="button" id="workflow-open-statistics" class="btn-secondary">Open Statistics</button>
          <button type="button" id="workflow-open-raw" class="btn-secondary">Raw Data Index</button>
        </div>`;
      this.elements.result?.parentElement?.appendChild(actions);
      byId("workflow-open-report")?.addEventListener("click", () => this._openArtifact(this.lastResult?.report));
      byId("workflow-open-summary")?.addEventListener("click", () => this._openArtifact(this.lastResult?.summary));
      byId("workflow-open-statistics")?.addEventListener("click", () => this._openArtifact(this.lastResult?.statistics));
      byId("workflow-open-raw")?.addEventListener("click", () => this._openArtifact(this._experimentArtifact("DATA/runs_index.json")));
    }

    if (!byId("workflow-human-review")) {
      const review = document.createElement("section");
      review.id = "workflow-human-review";
      review.className = "human-review-card";
      review.hidden = true;
      review.innerHTML = `
        <div class="panel-title"><div><h3>Human Review <span title="${escapeHtml(RESEARCH_HELP.humanReview)}">ⓘ</span></h3><p>Status: <strong id="workflow-human-review-status">PENDING</strong></p></div></div>
        <div class="workflow-form-grid">
          <label>Reviewer<input id="workflow-reviewer" type="text" placeholder="Name"></label>
          <label>Decision<select id="workflow-review-decision"><option value="ACCEPT_FOR_REVIEWED_RECORD">Accept for reviewed record</option><option value="ACCEPT_AS_EXPLORATORY">Accept as exploratory only</option><option value="REQUEST_FOLLOW_UP">Request follow-up</option><option value="REJECT">Reject</option></select></label>
        </div>
        <div class="human-review-checklist">
          <label><input type="checkbox" data-review-check="experiment_contract"> Experiment Contract geprüft</label>
          <label><input type="checkbox" data-review-check="raw_data"> Rohdaten geprüft</label>
          <label><input type="checkbox" data-review-check="statistics"> Statistik geprüft</label>
          <label><input type="checkbox" data-review-check="ai_analysis"> AI-Interpretation geprüft</label>
          <label><input type="checkbox" data-review-check="limitations"> Limitationen akzeptiert</label>
        </div>
        <label>Kommentar<textarea id="workflow-review-notes" rows="3" placeholder="Review-Kommentar"></textarea></label>
        <button type="button" id="workflow-complete-review" class="btn-success">✓ Complete Human Review</button>`;
      this.elements.result?.parentElement?.appendChild(review);
      byId("workflow-complete-review")?.addEventListener("click", () => this._completeHumanReview());
    }

    if (!byId("workflow-rq-proposal")) {
      const proposal = document.createElement("section");
      proposal.id = "workflow-rq-proposal";
      proposal.className = "rq-proposal-card";
      proposal.hidden = true;
      proposal.innerHTML = `
        <div class="panel-title"><div><h3>Neue Forschungsfrage integrieren <span title="${escapeHtml(RESEARCH_HELP.proposal)}">ⓘ</span></h3><p>Neue Fragen werden zunächst als PROPOSED mit Herkunft aus diesem Experiment gespeichert.</p></div></div>
        <label>Research Question Candidate<textarea id="workflow-rq-proposal-text" rows="3" placeholder="Welche neue Forschungsfrage ergibt sich aus diesem Lauf?"></textarea></label>
        <button type="button" id="workflow-save-rq-proposal" class="btn-secondary">Add as PROPOSED</button>
        <div id="workflow-rq-proposal-status" class="heatmap-meta"></div>`;
      this.elements.result?.parentElement?.appendChild(proposal);
      byId("workflow-save-rq-proposal")?.addEventListener("click", () => this._saveResearchQuestionProposal());
    }
  }

  _bindEvents() {
    this.elements.question?.addEventListener("change", () => {
      this._renderHypotheses();
      this._alignProtocolWithQuestion();
      this._renderContract();
    });
    this.elements.hypothesis?.addEventListener("change", () => this._renderContract());
    this.elements.seeds?.addEventListener("input", () => this._renderContract());
    this.elements.ticks?.addEventListener("input", () => this._renderContract());
    this.elements.protocol?.addEventListener("change", () => {
      this._applyProtocol();
      if (this.elements.protocol.value === "batch_workflow_v1") this._openBatchWorkflow();
    });
    this.elements.conditionProfile?.addEventListener("change", () => this._applyConditionProfile());
    this.elements.run?.addEventListener("click", () => this._run());
  }

  _bindBatchWorkflow() {
    this.elements.batchOpen?.addEventListener("click", () => this._openBatchWorkflow());
    this.elements.batchStart?.addEventListener("click", () => this._runBatchWorkflow());
  }

  _openBatchWorkflow() {
    this._renderBatchProtocols();
    if (typeof this.elements.batchDialog?.showModal === "function") {
      this.elements.batchDialog.showModal();
    } else if (this.elements.batchDialog) {
      this.elements.batchDialog.setAttribute("open", "");
    }
  }

  _renderBatchProtocols() {
    const root = this.elements.batchProtocols;
    if (!root) return;
    const registered = this.protocols.filter((protocol) => protocol.preregistration && protocol.research_question);
    const operationalIds = new Set(registered.map((protocol) => protocol.research_question));
    const authority = this.batchExecution || {};
    const controls = document.createElement("div");
    controls.className = "workflow-batch-selection-tools";
    const note = document.createElement("p");
    note.textContent = `${registered.length} registrierte Protokolle; ${this.batchCoverage?.research_questions_without_registered_binding?.length || 0} RQs ohne registrierte Bindung; ${this.batchCoverage?.governance_blocked_registered_protocols?.length || 0} registrierte Protokolle fachlich blockiert; max. ${authority.max_protocols || 8} pro Gruppe. ${authority.reason || "Freigabe nicht verfuegbar."}`;
    controls.append(note);
    const rows = registered.map((protocol) => {
      const question = this.questions.find((item) => item.id === protocol.research_question);
      const label = document.createElement("label");
      label.className = "workflow-batch-protocol";
      label.dataset.executionKind = protocol.execution_kind || "native_experiment";
      const audit = protocol.execution_kind === "conceptual_audit" ? "Methodenpruefung (kein direkter Test) | " : "";
      const eligible = authority.allowed === true && protocol.batch_governance_eligible === true;
      const governance = protocol.batch_governance_eligible === false ? ` | BLOCKIERT: ${escapeHtml(protocol.batch_governance_reason || "")}` : "";
      label.innerHTML = `<input type="checkbox" value="${escapeHtml(protocol.id)}" ${eligible ? "" : "disabled"}><span><strong>${escapeHtml(protocol.research_question)} | ${escapeHtml(protocol.hypothesis || "")}</strong><small>${audit}${escapeHtml(protocol.label || protocol.id)} | ${escapeHtml(protocol.id)} | ${escapeHtml(question?.label || "")}${governance}</small><em><span>Seeds</span><input type="text" data-batch-seeds readonly value="${escapeHtml(protocol.default_seed_expression || "101-103")}"><span>${protocol.tick_aware ? "Ticks" : "Metadaten / interne Ticks"} </span><input type="number" data-batch-ticks readonly value="${escapeHtml(protocol.default_ticks || 1000)}"></em></span>`;
      return label;
    });
    const blocked = this.questions.filter((question) => !operationalIds.has(question.id)).map((question) => {
      const label = document.createElement("label");
      label.className = "workflow-batch-protocol workflow-batch-protocol-blocked";
      label.innerHTML = `<input type="checkbox" disabled><span><strong>${escapeHtml(question.id)} | ${escapeHtml(question.label || "")}</strong><small>Kein registriertes Protokoll; kein Runtime-Fallback.</small></span>`;
      return label;
    });
    root.replaceChildren(controls, ...rows, ...blocked);
    if (this.elements.batchStart) this.elements.batchStart.disabled = authority.allowed !== true;
  }

  async _runBatchWorkflow() {
    const selected = [...(this.elements.batchProtocols?.querySelectorAll("input:checked") || [])]
      .map((input) => input.value)
      .filter(Boolean);
    if (!selected.length) {
      if (this.elements.batchStatus) this.elements.batchStatus.textContent = "Mindestens ein Protokoll auswählen.";
      return;
    }
    const authority = this.batchExecution || {};
    if (authority.allowed !== true || selected.length > (authority.max_protocols || 8)) {
      if (this.elements.batchStatus) this.elements.batchStatus.textContent = "Freigabe fehlt oder Gruppe ist zu gross.";
      return;
    }
    if (!window.confirm(`Registrierte Gruppe starten: ${selected.length} Protokolle, Quellstand ${authority.source_commit}? Kein automatischer Evidenznachweis.`)) return;
    const payload = {
      confirm_registered_batch: true,
      resource_monitoring: resourceMonitoringEnabled(),
      source_commit: authority.source_commit,
      batch_id: this.elements.batchId?.value.trim() || undefined,
      ticks: Number(this.elements.batchTicks?.value || 1000),
      seeds: this.elements.batchSeeds?.value.trim() || "42-44",
      title_prefix: this.elements.batchTitlePrefix?.value.trim() || "Experiment workflow",
      protocols: selected,
      protocol_options: Object.fromEntries(selected.map((protocol) => {
        const input = [...(this.elements.batchProtocols?.querySelectorAll("input[type=checkbox]:checked") || [])]
          .find((candidate) => candidate.value === protocol);
        const row = input?.closest(".workflow-batch-protocol");
        return [protocol, {
          seeds: row?.querySelector("[data-batch-seeds]")?.value.trim() || this.elements.batchSeeds?.value.trim() || "42-44",
          ticks: Number(row?.querySelector("[data-batch-ticks]")?.value || this.elements.batchTicks?.value || 1000),
        }];
      })),
    };
    if (this.elements.batchStart) this.elements.batchStart.disabled = true;
    if (this.elements.batchStart) this.elements.batchStart.textContent = "Läuft …";
    if (this.elements.batchStatus) this.elements.batchStatus.textContent = "Workflow läuft …";
    document.dispatchEvent(new CustomEvent("brain5d:experiment-progress", {
      detail: { active: true, progress: 0, label: "Experiment-Workflow läuft", experimentId: payload.batch_id || "Batch" },
    }));
    try {
      const result = await fetchJson("/api/experiment/workflow/batch", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      if (this.elements.batchStatus) {
        this.elements.batchStatus.textContent = `Abgeschlossen: ${result.completed} abgeschlossen, ${result.failed} fehlgeschlagen/ungueltig, ${result.blocked || 0} blockiert, ${result.not_started || 0} nicht gestartet.`;
      }
      const resultText = [
          `Workflow: ${result.workflow_id}`,
          `Bericht: ${result.report}`,
          `Markdown: ${result.report_markdown}`,
          `Erfolgreich: ${result.completed}`,
          `Fehlgeschlagen: ${result.failed}`,
          `Blockiert: ${result.blocked || 0}`,
          `Nicht gestartet: ${result.not_started || 0}`,
          ...(result.results || []).map((item) => `${item.protocol}: ${item.status}${item.error ? ` — ${item.error}` : ""}`),
        ].join("\n");
      if (this.elements.batchResult) this.elements.batchResult.textContent = resultText;
      if (this.elements.result) this.elements.result.textContent = resultText;
      const incomplete = result.failed || result.blocked || result.not_started;
      this._setStatus(incomplete ? "Workflow-Bericht mit offenen oder fehlgeschlagenen Laeufen" : "Workflow-Bericht erstellt", incomplete ? "error" : "completed");
      await this._loadExperimentCollections();
      document.dispatchEvent(new CustomEvent("brain5d:experiment-progress", {
        detail: { active: false, preserveFooter: true, progress: incomplete ? 0 : 100, label: incomplete ? "Experiment-Workflow unvollstaendig" : "Experiment-Workflow abgeschlossen", experimentId: result.workflow_id },
      }));
      if (typeof this.onCompleted === "function") await this.onCompleted();
      const dialog = this.elements.batchDialog;
      if (dialog) {
        try { if (dialog.open) dialog.close("completed"); } catch (_) { /* keep result visible */ }
        dialog.removeAttribute("open");
      }
    } catch (error) {
      if (this.elements.batchStatus) this.elements.batchStatus.textContent = `Workflow fehlgeschlagen: ${error.message}`;
      if (this.elements.batchResult) this.elements.batchResult.textContent = `Fehler: ${error.message}`;
      document.dispatchEvent(new CustomEvent("brain5d:experiment-progress", {
        detail: { active: false, preserveFooter: true, progress: 0, label: "Experiment-Workflow fehlgeschlagen", experimentId: payload.batch_id || "Batch" },
      }));
    } finally {
      if (this.elements.batchStart) {
        this.elements.batchStart.disabled = false;
        this.elements.batchStart.textContent = "Auswahl starten";
      }
    }
  }

  async refresh() {
    try {
      const catalog = await fetchJson("/api/experiment/workflow/catalog");
      this.questions = catalog.questions || [];
      this.facets = catalog.facets || {};
      this.hypotheses = catalog.hypotheses || [];
      this.protocols = catalog.protocols || [];
      this.batchExecution = catalog.batch_execution || {};
      this.batchCoverage = catalog.batch_coverage || {};
      this.nextExperimentId = catalog.next_experiment_id || "";
      if (this.elements.experimentId && !this.elements.experimentId.value) {
        this.elements.experimentId.placeholder = this.nextExperimentId || "automatisch";
      }
      this._renderProtocolOptions();
      this._renderQuestions();
      this._applyProtocol();
      this._setStatus("Bereit", "ready");
      this._setProgress(0, "Bereit", false);
    } catch (error) {
      this._setStatus(`Nicht verfuegbar: ${error.message}`, "error");
    }
  }

  async _loadExperimentCollections() {
    const active = byId("workflow-active-experiments");
    const archived = byId("workflow-archived-experiments");
    if (!active || !archived) return;
    try {
      const [activePayload, archivedPayload, seriesPayload] = await Promise.all([
        fetchJson("/api/research/experiments"),
        fetchJson("/api/research/experiments/archive"),
        fetchJson("/api/research/experiment-series"),
      ]);
      const activeItems = Array.isArray(activePayload.experiments) ? activePayload.experiments : [];
      const archivedItems = Array.isArray(archivedPayload.experiments) ? archivedPayload.experiments : [];
      const seriesItems = Array.isArray(seriesPayload.series) ? seriesPayload.series : [];
      const activeSeriesItems = seriesItems.filter((item) => !item.archived);
      const archivedSeriesItems = seriesItems.filter((item) => item.archived);
      const archivedExperimentItems = archivedItems.filter((item) => item.archive_type !== "series");
      // Cache for popup artifact lookup
      this._cachedActiveItems = activeItems;
      this._cachedArchivedItems = archivedItems;
      const seriesCount = byId("workflow-series-count");
      const activeCount = byId("workflow-active-count");
      const archivedCount = byId("workflow-archived-count");
      if (seriesCount) seriesCount.textContent = `${activeSeriesItems.length + archivedSeriesItems.length} Reihen`;
      if (activeCount) activeCount.textContent = `${activeItems.length} aktiv`;
      if (archivedCount) archivedCount.textContent = `${archivedExperimentItems.length + archivedSeriesItems.length} archiviert`;
      const archiveSummaryCount = byId("workflow-archive-summary-count");
      if (archiveSummaryCount) archiveSummaryCount.textContent = `${archivedExperimentItems.length + archivedSeriesItems.length} archiviert`;
      const series = byId("workflow-experiment-series");
      if (series) series.innerHTML = activeSeriesItems.length ? activeSeriesItems.map((item) => this._experimentSeriesItem(item)).join("") : '<p class="experiment-library-empty">Keine aktive Experimentreihe.</p>';
      const archivedSeries = byId("workflow-archived-series");
      if (archivedSeries) archivedSeries.innerHTML = archivedSeriesItems.length ? archivedSeriesItems.map((item) => this._experimentSeriesItem(item)).join("") : '<p class="experiment-library-empty">Keine archivierten Reihen.</p>';

      // Apply sort
      const sortMode = this._sortMode || "date-desc";
      const sortFn = this._sortExperimentItems(sortMode);
      activeItems.sort(sortFn);
      archivedExperimentItems.sort(sortFn);

      active.innerHTML = activeItems.length ? activeItems.map((item) => this._experimentLibraryItem(item, false)).join("") : '<p class="experiment-library-empty">Keine aktiven Experimente.</p>';
      archived.innerHTML = archivedExperimentItems.length ? archivedExperimentItems.map((item) => this._experimentLibraryItem(item, true)).join("") : '<p class="experiment-library-empty">Archiv ist leer.</p>';

      // Apply view mode
      active.dataset.expView = this._viewMode || "grid";
      archived.dataset.expView = this._viewMode || "grid";
      this._archiveItems = { series: archivedSeriesItems, experiments: archivedExperimentItems };
      const search = byId("workflow-archive-search");
      if (search) search.value = this._archiveSearch || "";
      this._applyArchiveSearch();
    } catch (error) {
      active.innerHTML = `<p class="experiment-library-empty">Experimentliste nicht verfügbar: ${escapeHtml(error.message || error)}</p>`;
      archived.innerHTML = `<p class="experiment-library-empty">Archiv nicht verfügbar: ${escapeHtml(error.message || error)}</p>`;
    }
  }

  _archiveItemText(item, kind) {
    if (kind === "series") return JSON.stringify({ series_id: item.series_id, status: item.status, archive_state: item.archive_state, results: item.results });
    return JSON.stringify({ experiment_id: item.experiment_id, status: item.manifest?.experiment_status || item.status, research_questions: item.manifest?.research_questions, hypotheses: item.manifest?.hypotheses });
  }

  _applyArchiveSearch() {
    const archiveItems = this._archiveItems || { series: [], experiments: [] };
    const query = String(this._archiveSearch || "").trim().toLocaleLowerCase();
    const matches = (item, kind) => !query || this._archiveItemText(item, kind).toLocaleLowerCase().includes(query);
    const seriesItems = archiveItems.series.filter((item) => matches(item, "series"));
    const experimentItems = archiveItems.experiments.filter((item) => matches(item, "experiment"));
    const archivedSeries = byId("workflow-archived-series");
    const archivedExperiments = byId("workflow-archived-experiments");
    if (archivedSeries) archivedSeries.innerHTML = seriesItems.length ? seriesItems.map((item) => this._experimentSeriesItem(item)).join("") : `<p class="experiment-library-empty">${query ? "Keine Reihen im Archiv gefunden." : "Keine archivierten Reihen."}</p>`;
    if (archivedExperiments) archivedExperiments.innerHTML = experimentItems.length ? experimentItems.map((item) => this._experimentLibraryItem(item, true)).join("") : `<p class="experiment-library-empty">${query ? "Keine Einzelexperimente im Archiv gefunden." : "Archiv ist leer."}</p>`;
    const count = byId("workflow-archive-search-count");
    if (count) count.textContent = query ? `${seriesItems.length + experimentItems.length} Treffer` : `${archiveItems.series.length + archiveItems.experiments.length} Einträge`;
    const section = byId("workflow-archive-section");
    if (section && query) section.open = true;
  }

  _sortExperimentItems(mode) {
    return (a, b) => {
      const aId = a.experiment_id || a.id || "";
      const bId = b.experiment_id || b.id || "";
      const aDate = a.created_at || (a.manifest && a.manifest.created_at) || a.timestamp || "";
      const bDate = b.created_at || (b.manifest && b.manifest.created_at) || b.timestamp || "";
      const aStatus = String(a.manifest?.experiment_status || a.status || "");
      const bStatus = String(b.manifest?.experiment_status || b.status || "");
      switch (mode) {
        case "date-asc": return aDate < bDate ? -1 : aDate > bDate ? 1 : 0;
        case "name-asc": return aId.localeCompare(bId);
        case "name-desc": return bId.localeCompare(aId);
        case "status": return aStatus.localeCompare(bStatus) || (aDate < bDate ? 1 : -1);
        default: return aDate > bDate ? -1 : aDate < bDate ? 1 : 0; // date-desc
      }
    };
  }

  _experimentLibraryItem(item, archived) {
    const manifest = item.manifest && typeof item.manifest === "object" ? item.manifest : {};
    const status = String(manifest.experiment_status || item.status || (archived ? "archived" : "unknown"));
    const questions = Array.isArray(manifest.research_questions) ? manifest.research_questions : [];
    const hypotheses = Array.isArray(manifest.hypotheses) ? manifest.hypotheses : [];
    const question = questions.join(", ") || manifest.research_question || "Research experiment";
    const created = item.created_at || manifest.created_at || manifest.timestamp || "";
    const meta = [question, created].filter(Boolean).join(" · ");
    const statusClass = status === "completed" ? "exp-status-ok" : status === "running" || status === "active" ? "exp-status-active" : "exp-status-pending";
    const experimentId = String(item.experiment_id || item.id || "");
    const expId = escapeHtml(experimentId);
    const artifacts = (manifest.artifacts && typeof manifest.artifacts === "object") ? manifest.artifacts : {};
    const formatDetailValue = (value) => {
      if (value == null || value === "") return "—";
      if (Array.isArray(value)) return value.length ? value.join(", ") : "—";
      if (typeof value === "object") return JSON.stringify(value);
      return String(value);
    };
    const detailFields = [
      ["Experiment", experimentId],
      ["Status", status],
      ["Forschungsfrage", questions.join(", ") || manifest.research_question || "—"],
      ["Hypothesen", hypotheses.join(", ") || manifest.hypothesis || "—"],
      ["Protokoll", manifest.protocol || manifest.protocol_id || "—"],
      ["Seeds", manifest.seeds || "—"],
      ["Ticks", manifest.ticks || manifest.requested_ticks || manifest.results?.requested_ticks || "—"],
      ["Bedingungen", manifest.conditions || manifest.experimental_design?.conditions || "—"],
      ["Erstellt", created || "—"],
      ["Human Review", manifest.human_review_status || manifest.human_assessment || manifest.execution_semantics?.human_assessment || (manifest.human_review_required ? "erforderlich, nicht im Manifest abgeschlossen" : "nicht dokumentiert")],
      ["Git-Commit", manifest.git?.commit || manifest.provenance?.git_commit || "—"],
      ["Source Freeze", manifest.source_freeze_sha || manifest.provenance_digests?.source_tree || "—"],
      ["Code-Digest", manifest.provenance_digests?.code || "—"],
      ["Konfigurations-Digest", manifest.provenance_digests?.config || "—"],
      ["Daten-Digest", manifest.provenance_digests?.data || "—"],
      ["Ressourcenbeobachtung (optional, keine Evidenz)", resourceRecordText(manifest.resource_observation)],
      ["Evidenz", manifest.scientific_evidence === true ? "wissenschaftliche Evidenz markiert" : "keine automatische Evidenz"],
    ];
    const detailRows = detailFields
      .map(([label, value]) => `<div><dt>${escapeHtml(label)}</dt><dd>${escapeHtml(formatDetailValue(value))}</dd></div>`)
      .join("");
    const storedJson = escapeHtml(JSON.stringify(item, null, 2));

    // Build result-viewing buttons from manifest artifact paths.
    const resultButtons = [];
    if (artifacts.report) resultButtons.push(`<button type="button" class="btn-small exp-open-btn" data-experiment-open="report" data-experiment-id="${expId}" data-artifact-path="${escapeHtml(artifacts.report)}" title="Wissenschaftlicher Bericht">📄 Bericht</button>`);
    if (artifacts.summary) resultButtons.push(`<button type="button" class="btn-small exp-open-btn" data-experiment-open="summary" data-experiment-id="${expId}" data-artifact-path="${escapeHtml(artifacts.summary)}" title="Zusammenfassung">📋 Zusammenfassung</button>`);
    if (artifacts.statistics) resultButtons.push(`<button type="button" class="btn-small exp-open-btn" data-experiment-open="statistics" data-experiment-id="${expId}" data-artifact-path="${escapeHtml(artifacts.statistics)}" title="Statistik">📊 Statistik</button>`);
    const rawPath = artifacts.data_index || artifacts.raw_run_index || artifacts.raw_data;
    if (rawPath) resultButtons.push(`<button type="button" class="btn-small exp-open-btn" data-experiment-open="raw" data-experiment-id="${expId}" data-artifact-path="${escapeHtml(rawPath)}" title="Rohdaten">🗂 Rohdaten</button>`);
    if (artifacts.calibration) resultButtons.push(`<button type="button" class="btn-small exp-open-btn" data-experiment-open="calibration" data-experiment-id="${expId}" data-artifact-path="${escapeHtml(artifacts.calibration)}" title="Kalibrierungsdaten">⚙ Kalibrierung</button>`);
    if (artifacts.manifest) resultButtons.push(`<button type="button" class="btn-small exp-open-btn" data-experiment-open="manifest" data-experiment-id="${expId}" data-artifact-path="${escapeHtml(artifacts.manifest)}" title="Manifest und Provenienz">🧾 Manifest</button>`);
    if (artifacts.review) resultButtons.push(`<button type="button" class="btn-small exp-open-btn" data-experiment-open="review" data-experiment-id="${expId}" data-artifact-path="${escapeHtml(artifacts.review)}" title="Review und wissenschaftliche Weiterverarbeitung">✓ Review</button>`);
    if (artifacts.posthoc_evaluation) resultButtons.push(`<button type="button" class="btn-small exp-open-btn" data-experiment-open="posthoc" data-experiment-id="${expId}" data-artifact-path="${escapeHtml(artifacts.posthoc_evaluation)}" title="Gespeicherte wissenschaftliche Auswertung">📝 Auswertung</button>`);
    const evaluationAction = `<button type="button" class="btn-small exp-evaluate-btn" data-experiment-evaluate="${expId}" title="Nachträgliche wissenschaftliche Auswertung erfassen">✎ Auswertung erfassen</button>`;
    const resultActions = `<div class="experiment-library-results">${resultButtons.join("")}${evaluationAction}</div>`;
    const action = archived
      ? `<button type="button" class="btn-small" data-experiment-action="restore" data-experiment-id="${expId}">↶ Wiederherstellen</button>`
      : `<button type="button" class="btn-small" data-experiment-action="archive" data-experiment-id="${expId}">▣ Archivieren</button>`;

    return `<article class="experiment-library-item ${archived ? "is-archived" : ""}" data-experiment-id="${expId}">
      <button type="button" class="experiment-card-toggle" data-experiment-toggle="${expId}" aria-expanded="false">
        <span class="experiment-card-copy">
          <span class="exp-item-header"><strong>${expId}</strong><span class="exp-run-indicator">${renderExperimentRunStatus(status)}</span><span class="exp-status-badge ${statusClass}">${escapeHtml(status)}</span></span>
          <small class="exp-item-meta">${escapeHtml(meta)}</small>
        </span>
        <span class="experiment-card-toggle-label"><span>Details</span><span class="experiment-card-chevron" aria-hidden="true">⌄</span></span>
      </button>
      <section class="experiment-inline-details" data-experiment-inline-details="${expId}" hidden aria-label="Details zu ${expId}">
        <div class="experiment-inline-details-head"><div><span class="workspace-kicker">EXPERIMENT DETAIL</span><strong>Gespeicherte Versuchsdaten</strong></div><span>inline · kein Dialog</span></div>
        <dl class="experiment-details-grid">${detailRows}</dl>
        <section class="experiment-detail-artifacts"><h4>Artefakte &amp; File Viewer</h4>${resultActions}</section>
        <details class="experiment-stored-json"><summary>Vollständige gespeicherte Informationen</summary><pre>${storedJson}</pre></details>
        <div class="experiment-inline-actions"><button type="button" class="btn-primary" data-experiment-use="${expId}">In Ausführung übernehmen</button></div>
      </section>
      <div class="experiment-library-item-actions">${action}</div>
    </article>`;
  }

  _findExperimentDetail(experimentId) {
    return [...(this._cachedActiveItems || []), ...(this._cachedArchivedItems || [])]
      .find((item) => String(item.experiment_id || item.id) === String(experimentId));
  }

  _useExperimentDetails(item) {
    const manifest = item.manifest && typeof item.manifest === "object" ? item.manifest : {};
    const questions = Array.isArray(manifest.research_questions) ? manifest.research_questions : [];
    const hypotheses = Array.isArray(manifest.hypotheses) ? manifest.hypotheses : [];
    const setValue = (control, value) => {
      if (control && value != null && value !== "") control.value = Array.isArray(value) ? value.join(",") : String(value);
    };
    setValue(this.elements.experimentId, item.experiment_id || item.id);
    setValue(this.elements.question, questions[0] || manifest.research_question);
    this._renderHypotheses();
    setValue(this.elements.hypothesis, hypotheses[0] || manifest.hypothesis);
    setValue(this.elements.title, manifest.title || manifest.experiment_title || item.experiment_id || item.id);
    setValue(this.elements.conditions, manifest.conditions || manifest.experimental_design?.conditions);
    setValue(this.elements.seeds, manifest.seeds);
    setValue(this.elements.ticks, manifest.ticks || manifest.requested_ticks);
    setValue(this.elements.notes, manifest.notes || manifest.claim_boundary || "Übernommen aus bestehendem Experiment; vor Ausführung prüfen.");
    setValue(this.elements.protocol, manifest.protocol || manifest.protocol_id);
    this._alignProtocolWithQuestion();
    this._applyProtocol();
    this._renderContract();
    this.elements.title?.scrollIntoView({ behavior: "smooth", block: "center" });
    this.elements.title?.focus();
  }

  _experimentSeriesItem(item) {
    const results = Array.isArray(item.results) ? item.results : [];
    const resultRows = results.length
        ? results.map((result) => `<li><strong>${escapeHtml(result.protocol || result.experiment_id || "Experiment")}</strong><span>${escapeHtml(result.status || "unknown")}</span></li>`).join("")
      : "<li>Keine Teilresultate</li>";
    const reportButton = item.report
      ? `<button type="button" class="btn-small" data-series-report="${escapeHtml(item.report)}">Reihenbericht</button>`
      : "";
    const archiveLabel = item.archive_state === "partial"
      ? ` · teilweise archiviert (${Number(item.archived_child_count || 0)}/${Number(item.child_count || 0)})`
      : item.archived ? " · archiviert" : "";
    const archiveAction = item.archived && item.archive_recorded
      ? `<button type="button" class="btn-small" data-series-action="restore_series" data-series-id="${escapeHtml(item.series_id)}">↶ Reihe wiederherstellen</button>`
      : item.inferred_from_children
      ? `<button type="button" class="btn-small" data-series-action="archive_series" data-series-id="${escapeHtml(item.series_id)}">Archivstatus festhalten</button>`
      : `<button type="button" class="btn-small" data-series-action="archive_series" data-series-id="${escapeHtml(item.series_id)}">▣ Reihe archivieren</button>`;
    return `<details class="experiment-series-item ${item.archived ? "is-archived" : ""}"><summary><span><strong>${escapeHtml(item.series_id)}</strong><small>${escapeHtml(item.created_at || "")}</small></span><em class="series-status-${escapeHtml(item.status)}">${escapeHtml(item.status)} · ${escapeHtml(item.assessment_status)}${archiveLabel}</em></summary><div class="experiment-series-assessment"><div class="experiment-series-kpis"><span><small>Erfolgreich</small><strong>${Number(item.completed || 0)}</strong></span><span><small>Fehlgeschlagen</small><strong>${Number(item.failed || 0)}</strong></span><span><small>Ticks</small><strong>${escapeHtml(item.requested_ticks ?? "—")}</strong></span><span><small>Seeds</small><strong>${escapeHtml(item.seeds ?? "—")}</strong></span></div><p>${escapeHtml(item.assessment_boundary || "Technische Bewertung; Human Review erforderlich.")}</p><ul class="experiment-series-results">${resultRows}</ul><div class="experiment-series-actions">${reportButton}${archiveAction}</div></div></details>`;
  }

  _ensurePosthocEvaluationDialog() {
    let dialog = byId("workflow-posthoc-evaluation-dialog");
    if (dialog) return dialog;
    dialog = document.createElement("dialog");
    dialog.id = "workflow-posthoc-evaluation-dialog";
    dialog.className = "posthoc-evaluation-dialog";
    dialog.innerHTML = `
      <header class="posthoc-evaluation-header"><div><span class="workspace-kicker">POST-HOC INTERPRETATION</span><h3>Wissenschaftliche Auswertung</h3><p id="posthoc-evaluation-context"></p></div><button type="button" id="posthoc-evaluation-close" class="icon-btn" aria-label="Auswertung schließen">×</button></header>
      <div class="posthoc-evaluation-boundary"><strong>Nachgelagerte Auswertung</strong><span>Diese Antwort verändert weder den Lauf noch den EVID-Status. Sie wird als Interpretation gespeichert und benötigt für wissenschaftliche Verwendung einen separaten Human-Review-/EVID-Workflow.</span></div>
      <div class="posthoc-evaluation-form">
        <label>Auswertende Person<input id="posthoc-evaluation-evaluator" type="text" required placeholder="Name / Verantwortliche Person"></label>
        <label>Antwort auf die Hypothese<select id="posthoc-evaluation-answer"><option value="supported">unterstützt</option><option value="refuted">widerlegt</option><option value="mixed">gemischt / teilweise</option><option value="inconclusive">nicht entscheidbar</option><option value="not_assessed">noch nicht bewertet</option></select></label>
        <label class="posthoc-evaluation-wide">Wissenschaftliche Auswertung<textarea id="posthoc-evaluation-text" rows="8" required placeholder="Welche Auswertung beantwortet die Hypothese? Beziehe dich auf registrierte Outcomes, Kontrollen, Seeds und die beobachteten Daten."></textarea></label>
        <label class="posthoc-evaluation-wide">Beobachtungen und Auswertungskriterien<textarea id="posthoc-evaluation-observations" rows="5" placeholder="Welche Messwerte, Vergleiche oder Artefakte tragen die Antwort?"></textarea></label>
        <label class="posthoc-evaluation-wide">Limitationen und Alternativerklärungen<textarea id="posthoc-evaluation-limitations" rows="5" placeholder="Welche Unsicherheiten, fehlenden Kontrollen oder alternativen Erklärungen bleiben offen?"></textarea></label>
        <label class="posthoc-evaluation-wide">Nächste Schritte für die wissenschaftliche Arbeit<textarea id="posthoc-evaluation-follow-up" rows="5" placeholder="Welche Replikation, Kontrolle, Abbildung oder Textpassage soll daraus entstehen?"></textarea></label>
      </div>
      <footer class="posthoc-evaluation-actions"><span id="posthoc-evaluation-status" role="status"></span><button type="button" id="posthoc-evaluation-open" class="btn-secondary" disabled>Im File Viewer öffnen</button><button type="button" id="posthoc-evaluation-save" class="btn-primary">Auswertung speichern</button></footer>`;
    document.body.append(dialog);
    if (!document.getElementById("posthoc-evaluation-style")) {
      const style = document.createElement("style");
      style.id = "posthoc-evaluation-style";
      style.textContent = `.posthoc-evaluation-dialog{width:min(94vw,880px);max-height:92vh;padding:0;border:1px solid var(--rule-3);border-radius:var(--r-md);background:var(--paper);color:var(--ink);box-shadow:var(--shadow-float)}.posthoc-evaluation-dialog::backdrop{background:rgba(20,16,12,.58);backdrop-filter:blur(4px)}.posthoc-evaluation-header{display:flex;justify-content:space-between;gap:12px;padding:14px 16px;border-bottom:1px solid var(--rule);background:var(--paper-2)}.posthoc-evaluation-header h3{margin:3px 0;font-size:1.05rem}.posthoc-evaluation-header p{margin:0;color:var(--ink-3);font-size:.7rem}.posthoc-evaluation-boundary{margin:12px 16px;padding:9px 11px;border-left:3px solid var(--amber);background:var(--amber-wash);font-size:.7rem;line-height:1.45}.posthoc-evaluation-boundary strong{display:block}.posthoc-evaluation-form{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;padding:0 16px 12px;overflow:auto}.posthoc-evaluation-form label{display:grid;gap:5px;color:var(--ink-3);font-size:.68rem}.posthoc-evaluation-form input,.posthoc-evaluation-form select,.posthoc-evaluation-form textarea{width:100%;padding:7px;border:1px solid var(--rule-2);border-radius:var(--r-xs);background:var(--paper-2);color:var(--ink);font:inherit}.posthoc-evaluation-form textarea{resize:vertical;line-height:1.45}.posthoc-evaluation-wide{grid-column:1/-1}.posthoc-evaluation-actions{display:flex;align-items:center;justify-content:flex-end;gap:8px;padding:10px 16px;border-top:1px solid var(--rule);background:var(--paper-2)}.posthoc-evaluation-actions span{margin-right:auto;color:var(--ink-3);font-size:.68rem}.posthoc-evaluation-actions button:disabled{opacity:.55}@media(max-width:700px){.posthoc-evaluation-form{grid-template-columns:1fr}.posthoc-evaluation-wide{grid-column:auto}.posthoc-evaluation-actions{flex-wrap:wrap}.posthoc-evaluation-actions span{flex-basis:100%}}`;
      document.head.appendChild(style);
    }
    dialog.querySelector("#posthoc-evaluation-close")?.addEventListener("click", () => dialog.close());
    dialog.querySelector("#posthoc-evaluation-save")?.addEventListener("click", () => this._savePosthocEvaluation());
    dialog.querySelector("#posthoc-evaluation-open")?.addEventListener("click", () => {
      const path = dialog.dataset.markdownPath;
      if (path) this._openArtifact(path);
    });
    return dialog;
  }

  async _openPosthocEvaluation(item) {
    const dialog = this._ensurePosthocEvaluationDialog();
    const manifest = item.manifest && typeof item.manifest === "object" ? item.manifest : {};
    const experimentId = String(item.experiment_id || item.id || "");
    const questions = Array.isArray(manifest.research_questions) ? manifest.research_questions : [];
    const hypotheses = Array.isArray(manifest.hypotheses) ? manifest.hypotheses : [];
    const researchQuestion = questions.join(", ") || manifest.research_question || "";
    const hypothesis = hypotheses.join(", ") || manifest.hypothesis || "";
    dialog.dataset.experimentId = experimentId;
    dialog.dataset.researchQuestion = String(researchQuestion);
    dialog.dataset.hypothesis = String(hypothesis);
    dialog.dataset.markdownPath = "";
    const set = (id, value) => { const node = byId(id); if (node) node.value = String(value ?? ""); };
    const context = byId("posthoc-evaluation-context");
    if (context) context.textContent = `${experimentId} · ${researchQuestion || "Forschungsfrage nicht hinterlegt"} · ${hypothesis || "Hypothese nicht hinterlegt"}`;
    set("posthoc-evaluation-evaluator", "");
    set("posthoc-evaluation-answer", "not_assessed");
    set("posthoc-evaluation-text", "");
    set("posthoc-evaluation-observations", "");
    set("posthoc-evaluation-limitations", "");
    set("posthoc-evaluation-follow-up", "");
    set("posthoc-evaluation-status", "Lade vorhandene Auswertung …");
    const openButton = byId("posthoc-evaluation-open");
    if (openButton) openButton.disabled = true;
    if (!dialog.open) dialog.showModal();
    try {
      const saved = await fetchJson(`/api/research/experiments/${encodeURIComponent(experimentId)}/evaluation`);
      if (saved.exists) {
        set("posthoc-evaluation-evaluator", saved.evaluator);
        set("posthoc-evaluation-answer", saved.hypothesis_answer || "not_assessed");
        set("posthoc-evaluation-text", saved.evaluation);
        set("posthoc-evaluation-observations", saved.observations);
        set("posthoc-evaluation-limitations", saved.limitations);
        set("posthoc-evaluation-follow-up", saved.follow_up);
        set("posthoc-evaluation-status", "Vorhandene Auswertung geladen.");
        dialog.dataset.markdownPath = `experiments/${experimentId}/posthoc/evaluation.md`;
        if (openButton) openButton.disabled = false;
      } else {
        set("posthoc-evaluation-status", "Noch keine Auswertung erfasst.");
      }
    } catch (error) {
      set("posthoc-evaluation-status", `Auswertung konnte nicht geladen werden: ${error.message || error}`);
    }
    byId("posthoc-evaluation-evaluator")?.focus();
  }

  async _savePosthocEvaluation() {
    const dialog = byId("workflow-posthoc-evaluation-dialog");
    const experimentId = dialog?.dataset.experimentId;
    if (!dialog || !experimentId) return;
    const value = (id) => byId(id)?.value?.trim() || "";
    const status = byId("posthoc-evaluation-status");
    const saveButton = byId("posthoc-evaluation-save");
    const payload = {
      experiment_id: experimentId,
      research_question: dialog.dataset.researchQuestion || "",
      hypothesis: dialog.dataset.hypothesis || "",
      evaluator: value("posthoc-evaluation-evaluator"),
      hypothesis_answer: value("posthoc-evaluation-answer"),
      evaluation: value("posthoc-evaluation-text"),
      observations: value("posthoc-evaluation-observations"),
      limitations: value("posthoc-evaluation-limitations"),
      follow_up: value("posthoc-evaluation-follow-up"),
    };
    if (!payload.evaluator || !payload.evaluation) {
      if (status) status.textContent = "Auswertende Person und wissenschaftliche Auswertung sind Pflichtfelder.";
      return;
    }
    if (saveButton) { saveButton.disabled = true; saveButton.textContent = "Speichere …"; }
    try {
      const result = await fetchJson("/api/research/experiments/evaluation", { method: "POST", body: JSON.stringify(payload) });
      dialog.dataset.markdownPath = result.markdown_path;
      if (status) status.textContent = "Gespeichert; EVID bleibt unverändert.";
      if (byId("posthoc-evaluation-open")) byId("posthoc-evaluation-open").disabled = false;
      await this._loadExperimentCollections();
      await this._openArtifact(result.markdown_path);
      dialog.close();
    } catch (error) {
      if (status) status.textContent = `Speichern fehlgeschlagen: ${error.message || error}`;
    } finally {
      if (saveButton) { saveButton.disabled = false; saveButton.textContent = "Auswertung speichern"; }
    }
  }

  async _handleExperimentLibraryAction(event) {
    const button = event.target.closest?.("[data-experiment-action], [data-series-action], [data-series-report], [data-experiment-open], [data-experiment-toggle], [data-experiment-use]");
    if (!button) return;

    const toggleId = button.dataset.experimentToggle;
    if (toggleId) {
      const card = button.closest(".experiment-library-item");
      const details = card?.querySelector("[data-experiment-inline-details]");
      const nextExpanded = button.getAttribute("aria-expanded") !== "true";
      button.setAttribute("aria-expanded", String(nextExpanded));
      card?.classList.toggle("is-expanded", nextExpanded);
      if (details) details.hidden = !nextExpanded;
      return;
    }

    const useId = button.dataset.experimentUse;
    if (useId) {
      const item = this._findExperimentDetail(useId);
      if (item) this._useExperimentDetails(item);
      return;
    }

    const experimentId = button.dataset.experimentId;
    const action = button.dataset.experimentAction;
    const seriesAction = button.dataset.seriesAction;
    const seriesId = button.dataset.seriesId;
    const seriesReport = button.dataset.seriesReport;
    const openKind = button.dataset.experimentOpen;
    const evaluateId = button.dataset.experimentEvaluate;
    if (evaluateId) {
      const item = this._findExperimentDetail(evaluateId);
      if (item) await this._openPosthocEvaluation(item);
      return;
    }
    if (seriesReport) {
      await this._openArtifact(seriesReport);
      return;
    }
    if (seriesAction && seriesId) {
      const reason = seriesAction === "archive_series" ? (window.prompt("Warum wird diese Experimentreihe archiviert?", "manuelle Reihenarchivierung") || "manuelle Reihenarchivierung") : "";
      if (seriesAction === "archive_series" && !window.confirm(`${seriesId} archivieren? Die Artefakte bleiben unverändert.`)) return;
      button.disabled = true;
      try {
        await fetchJson("/api/research/experiments/archive", {
          method: "POST",
          body: JSON.stringify({ series_id: seriesId, action: seriesAction, reason }),
        });
        await this._loadExperimentCollections();
      } catch (error) {
        window.alert(`Aktion fehlgeschlagen: ${error.message || error}`);
        button.disabled = false;
      }
      return;
    }
    // Open a past experiment's result artifact (report, summary, statistics, raw data)
    if (openKind) {
      const artifactPath = button.dataset.artifactPath;
      if (!experimentId || !artifactPath) return;
      const fullPath = `experiments/${experimentId}/${artifactPath}`;
      await this._openArtifact(fullPath);
      // Install popup actions so the viewer can switch between this experiment's artifacts
      this._installPastExperimentPopupActions(experimentId);
      return;
    }
    if (!experimentId || !action) return;
    const reason = action === "archive" ? (window.prompt("Warum wird dieses Experiment archiviert?", "manuelle Archivierung") || "manuelle Archivierung") : "";
    if (action === "archive" && !window.confirm(`${experimentId} archivieren? Die Artefakte bleiben unverändert.`)) return;
    button.disabled = true;
    try {
      await fetchJson("/api/research/experiments/archive", {
        method: "POST",
        body: JSON.stringify({ experiment_id: experimentId, action, reason }),
      });
      await this._loadExperimentCollections();
    } catch (error) {
      window.alert(`Aktion fehlgeschlagen: ${error.message || error}`);
      button.disabled = false;
    }
  }

  _renderProtocolOptions() {
    const select = this.elements.protocol;
    if (!select) return;
    const current = select.value;
    const labels = new Map(this.protocols.map((item) => [item.id, item.label]));
    for (const item of this.protocols) {
      if (![...select.options].some((option) => option.value === item.id)) {
        select.add(new Option(item.label || item.id, item.id));
      } else if (labels.get(item.id)) {
        const option = [...select.options].find((candidate) => candidate.value === item.id);
        if (option) option.textContent = labels.get(item.id);
      }
    }
    if ([...select.options].some((option) => option.value === current)) select.value = current;
  }

  _renderQuestions() {
    const select = this.elements.question;
    if (!select) return;
    const current = select.value;
    select.replaceChildren(new Option("Forschungsfrage waehlen", ""));
    for (const question of this.questions) {
      select.add(new Option(`${question.id} - ${question.label}`, question.id));
    }
    if ([...select.options].some((option) => option.value === current)) select.value = current;
    this._renderHypotheses();
  }

  _renderHypotheses() {
    const select = this.elements.hypothesis;
    if (!select) return;
    const current = select.value;
    const questionId = this.elements.question?.value;
    select.replaceChildren(new Option("Hypothese waehlen", ""));
    for (const hypothesis of this.hypotheses) {
      if (hypothesis.question_id === questionId) {
        select.add(new Option(`${hypothesis.id} - ${hypothesis.label}`, hypothesis.id));
      }
    }
    if ([...select.options].some((option) => option.value === current)) select.value = current;
  }

  _protocolContract(protocolId = this.elements.protocol?.value) {
    return this.protocols.find((item) => item.id === protocolId && item.preregistration) || null;
  }

  _renderContract() {
    const content = byId("workflow-contract-content");
    const badge = byId("workflow-contract-eligibility");
    if (!content || !badge) return;
    const contract = this._protocolContract();
    this.activeContract = contract;
    if (!contract) {
      const legacy = this.activePreset;
      content.innerHTML = legacy ? `<p><strong>Legacy / diagnostic protocol.</strong> ${escapeHtml(legacy.conditions || "")}</p><p>Dieser Lauf besitzt keinen operationalen eingefrorenen Research Contract und ist deshalb nicht automatisch als bestätigende Evidenz zu interpretieren.</p>` : "Kein registrierter Research Contract verfügbar.";
      badge.textContent = "EXPLORATORY / DIAGNOSTIC";
      badge.className = "gate-badge warning";
      return;
    }

    const seeds = parseSeedExpression(this.elements.seeds?.value);
    const minimum = Number(contract.minimum_independent_seeds || 1);
    const ticks = Number(this.elements.ticks?.value || contract.default_ticks || 0);
    const localAuthorization = contract.local_authorization_required === true;
    const expectedSeeds = localAuthorization ? parseSeedExpression(contract.default_seed_expression) : [];
    const seedOk = localAuthorization
      ? seeds.length === expectedSeeds.length && seeds.every((seed, index) => seed === expectedSeeds[index])
      : seeds.length >= minimum;
    const tickChanged = contract.default_ticks != null && ticks !== Number(contract.default_ticks);
    const eligible = seedOk && !tickChanged && !localAuthorization && contract.mode === "CONFIRMATORY";
    badge.textContent = localAuthorization ? "LOKALE EINMALFREIGABE AUSSTEHEND" : eligible ? "CONFIRMATORY ELIGIBLE" : "EXPLORATORY ONLY";
    badge.className = `gate-badge ${eligible ? "pass" : "warning"}`;

    const conditions = (contract.conditions || []).map((item) => `<li>${escapeHtml(item.id || item)}${item.role ? ` — <strong>${escapeHtml(item.role)}</strong>` : ""}</li>`).join("");
    const list = (items) => (items || []).map((item) => `<li>${escapeHtml(item)}</li>`).join("") || "<li>—</li>";
    content.innerHTML = `
      <div class="research-contract-grid">
        <div><span>Forschungsfrage</span><strong>${escapeHtml(contract.research_question)}</strong></div>
        <div><span>Hypothese</span><strong>${escapeHtml(contract.hypothesis)}</strong></div>
        <div><span>Modus</span><strong>${escapeHtml(contract.mode || "—")}</strong></div>
        <div><span>Preregistration</span><strong>${escapeHtml(contract.preregistration)}</strong></div>
        <div><span>Seeds</span><strong>${seeds.length} / min. ${minimum} ${seedOk ? "✓" : "⚠"}</strong><small>${escapeHtml(contract.seed_rule || "")}</small></div>
        <div><span>Ticks</span><strong>${ticks}${contract.default_ticks != null ? ` / default ${contract.default_ticks}` : ""} ${tickChanged ? "⚠" : "✓"}</strong></div>
      </div>
      <details open><summary>Conditions / Roles</summary><ul>${conditions || "<li>—</li>"}</ul></details>
      <details><summary>Controls</summary><ul>${list(contract.controls)}</ul></details>
      <details><summary>Treatments</summary><ul>${list(contract.treatments)}</ul></details>
      <details open><summary>Primary Outcomes</summary><ul>${list(contract.primary_outcomes)}</ul></details>
      <details><summary>Secondary Outcomes</summary><ul>${list(contract.secondary_outcomes)}</ul></details>
      <details><summary>Inclusion Criteria</summary><ul>${list(contract.inclusion_criteria)}</ul></details>
      <details><summary>Exclusion Criteria</summary><ul>${list(contract.exclusion_criteria)}</ul></details>
      <p class="research-inference-policy"><strong>Wissenschaftliche Aussagegrenze:</strong> ${escapeHtml(contract.inference_policy || "Keine zusätzliche Inferenzregel angegeben.")}</p>
      ${localAuthorization ? `<p class="workflow-warning">Einzelstart nur auf dem freigegebenen lokalen PC mit exakt gebundener einmaliger Ausführungsfreigabe. Seeds und Ticks sind fest vorgegeben. Der Protokoll-Supervisor erfasst eigene CPU-Prozessbaum-Stichproben; die optionale allgemeine Ressourcenmessung wird für diesen Lauf nicht zusätzlich gestartet.</p>` : ""}
      ${!seedOk ? `<p class="workflow-warning">⚠ ${localAuthorization ? "Die eingefrorene Seedreihenfolge stimmt nicht." : `Seedzahl zu niedrig: ${seeds.length} statt mindestens ${minimum}.`}</p>` : ""}
      ${tickChanged ? `<p class="workflow-warning">⚠ Tickzahl weicht vom registrierten Default ab. Der Lauf ist damit nicht unverändert confirmatory.</p>` : ""}`;
  }

  async _run() {
    const payload = {
      question_id: this.elements.question?.value || "",
      hypothesis_id: this.elements.hypothesis?.value || "",
      resource_monitoring: this._protocolContract()?.local_authorization_required !== true && resourceMonitoringEnabled(),
      experiment_id: this.elements.experimentId?.value.trim() || this.nextExperimentId,
      title: this.elements.title?.value.trim() || "",
      conditions: this.elements.conditions?.value.trim() || "",
      seeds: this.elements.seeds?.value.trim() || "",
      ticks: Number(this.elements.ticks?.value),
      notes: this.elements.notes?.value.trim() || "",
      protocol: this.elements.protocol?.value || "runtime_ticks_v1",
    };
    this._renderContract();
    this.elements.run.disabled = true;
    this._setStatus("Ausfuehrung laeuft", "running");
    this._setProgress(8, "Testlauf laeuft", true, payload.experiment_id);
    this.elements.result.textContent = "";
    try {
      const result = await fetchJson("/api/experiment/workflow/run", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      this.lastResult = result;
      this._setStatus("Bericht eingetragen", "completed");
      const lines = [
        `Experiment: ${result.experiment_id}`,
        `Manifest: research/${result.manifest}`,
        `Bericht: research/${result.report}`,
      ];
      if (result.evidence_id) lines.push(`Evidenz: ${result.evidence_id}`);
      if (result.data_id) lines.push(`Daten: ${result.data_id}`);
      if (result.workflow) lines.push(`Workflow: research/${result.workflow}`);
      if (result.summary) lines.push(`Zusammenfassung: research/${result.summary}`);
      if (result.statistics) lines.push(`Statistik: research/${result.statistics}`);
      const runResult = result.result;
      if (runResult && typeof runResult === "object") {
        if (runResult.runner) lines.push(`Runner: ${runResult.runner}`);
        if (typeof runResult.ticks_requested === "number") lines.push(`Ticks angefordert: ${runResult.ticks_requested}`);
        if (Array.isArray(runResult.seeds_executed)) lines.push(`Seeds ausgeführt: ${runResult.seeds_executed.join(", ")}`);
        if (runResult.tick_validation?.status) lines.push(`Tick-Vertrag: ${runResult.tick_validation.status}`);
        if (runResult.start && runResult.end) lines.push(`Tick: ${runResult.start.tick} -> ${runResult.end.tick}`);
        else if (typeof runResult.run_count === "number") {
          const duration = typeof runResult.duration_seconds === "number" ? `; Dauer: ${runResult.duration_seconds.toFixed(3)} s` : "";
          lines.push(`Runs: ${runResult.run_count}${duration}`);
        }
      }
      if (result.ai_report) {
        lines.push(`KI-Bericht: ${result.ai_report.status}`);
        if (result.ai_report.json) lines.push(`KI JSON: research/${result.ai_report.json}`);
        if (result.ai_report.markdown) lines.push(`KI Markdown: research/${result.ai_report.markdown}`);
        if (result.ai_report.reason) lines.push(`KI Hinweis: ${result.ai_report.reason}`);
        if (result.ai_report.message) lines.push(`KI Fehler: ${result.ai_report.message}`);
      }
      this.elements.result.textContent = lines.join("\n");
      this._setProgress(100, "Testlauf abgeschlossen", false, result.experiment_id || payload.experiment_id);
      byId("workflow-result-actions").hidden = false;
      byId("workflow-human-review").hidden = false;
      byId("workflow-rq-proposal").hidden = false;
      byId("workflow-human-review-status").textContent = "PENDING";
      await this._appendSchemaToReport();
      if (this.onCompleted) await this.onCompleted();
    } catch (error) {
      this._setStatus(`Ausfuehrung abgebrochen: ${error.message}`, "error");
      this._setProgress(0, "Testlauf fehlgeschlagen", false, payload.experiment_id);
    } finally {
      this.elements.run.disabled = false;
    }
  }

  _experimentArtifact(relativePath) {
    const id = this.lastResult?.experiment_id;
    return id ? `experiments/${id}/${relativePath}` : null;
  }

  async _readResearchFile(path) {
    if (!path) throw new Error("Artefaktpfad fehlt.");
    const response = await fetch(`/api/files/content/${encodeURIComponent(path)}?source=research`, { headers: { "Cache-Control": "no-store" } });
    if (!response.ok) throw new Error(`File not found: ${path}`);
    const type = response.headers.get("content-type") || "";
    if (!type.includes("application/json")) return { is_binary: true, path };
    return response.json();
  }

  async _saveResearchFile(path, content, backup = true) {
    const response = await fetch(`/api/files/save/${encodeURIComponent(path)}?source=research`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ content, backup }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
    return data;
  }

  async _appendSchemaToReport() {
    const path = this.lastResult?.report;
    const contract = this.activeContract;
    if (!path || !contract) return;
    try {
      const file = await this._readResearchFile(path);
      if (file.is_binary || typeof file.content !== "string") return;
      if (file.content.includes("## Experimental schema") || file.content.includes("## Experimentelles Schema")) return;
      const block = `\n\n## Experimental schema\n\nThe following diagram is deterministically derived from the registered Research Contract. It is documentation of the design, not AI-generated evidence.\n\n${mermaidForContract(contract)}\n`;
      await this._saveResearchFile(path, file.content.replace(/\s*$/, "") + block + "\n", true);
    } catch (error) {
      console.warn("Could not append experiment schema:", error);
    }
  }

  async _openArtifact(path) {
    if (!path) return;
    const researchButton = document.querySelector('.fm-source-btn[data-source="research"]');
    if (researchButton && !researchButton.classList.contains("active")) researchButton.click();
    this.currentViewerPath = path;
    await openFMFile(path);
    this._installExperimentPopupActions(path);
  }

  _installExperimentPopupActions(path) {
    const viewer = byId("fm-dialog-viewer") || byId("fm-viewer");
    const header = viewer?.querySelector(".file-renderer-actions");
    if (!viewer || !header || header.querySelector("[data-experiment-popup-actions]")) return;
    const group = document.createElement("span");
    group.dataset.experimentPopupActions = "true";
    group.className = "workflow-popup-actions";
    group.innerHTML = `
      <button type="button" class="fm-file-action-btn" data-popup-artifact="report">Report</button>
      <button type="button" class="fm-file-action-btn" data-popup-artifact="summary">Summary</button>
      <button type="button" class="fm-file-action-btn" data-popup-artifact="statistics">Statistics</button>
      <button type="button" class="fm-file-action-btn" data-popup-artifact="raw">Raw Index</button>`;
    header.prepend(group);
    group.querySelectorAll("[data-popup-artifact]").forEach(button => {
      button.addEventListener("click", () => {
        const kind = button.dataset.popupArtifact;
        const target = kind === "raw" ? this._experimentArtifact("DATA/runs_index.json") : this.lastResult?.[kind];
        if (target && target !== path) this._openArtifact(target);
      });
    });
  }

  _installPastExperimentPopupActions(experimentId) {
    const viewer = byId("fm-dialog-viewer") || byId("fm-viewer");
    const header = viewer?.querySelector(".file-renderer-actions");
    if (!viewer || !header) return;
    // Remove any previous popup actions group
    header.querySelector("[data-experiment-popup-actions]")?.remove();
    // Find the manifest for this experiment from the loaded collections
    const manifest = this._findManifestForExperiment(experimentId);
    if (!manifest || !manifest.artifacts) return;
    const artifacts = manifest.artifacts;
    const buttons = [];
    if (artifacts.report) buttons.push({ kind: "report", label: "Report", path: artifacts.report });
    if (artifacts.summary) buttons.push({ kind: "summary", label: "Summary", path: artifacts.summary });
    if (artifacts.statistics) buttons.push({ kind: "statistics", label: "Statistics", path: artifacts.statistics });
    if (artifacts.data_index || artifacts.raw_run_index) buttons.push({ kind: "raw", label: "Raw Index", path: artifacts.data_index || artifacts.raw_run_index });
    if (artifacts.posthoc_evaluation) buttons.push({ kind: "posthoc", label: "Auswertung", path: artifacts.posthoc_evaluation });
    if (!buttons.length) return;
    const group = document.createElement("span");
    group.dataset.experimentPopupActions = "true";
    group.className = "workflow-popup-actions";
    group.innerHTML = buttons.map(btn => `<button type="button" class="fm-file-action-btn" data-popup-artifact="${escapeHtml(btn.kind)}" data-popup-path="${escapeHtml(btn.path)}">${escapeHtml(btn.label)}</button>`).join("");
    header.prepend(group);
    group.querySelectorAll("[data-popup-artifact]").forEach(button => {
      button.addEventListener("click", () => {
        const artifactPath = button.dataset.popupPath;
        if (!artifactPath) return;
        const fullPath = `experiments/${experimentId}/${artifactPath}`;
        if (fullPath !== this.currentViewerPath) this._openArtifact(fullPath);
      });
    });
  }

  _findManifestForExperiment(experimentId) {
    // Search cached experiment collections for the matching manifest
    const lists = [this._cachedActiveItems, this._cachedArchivedItems];
    for (const list of lists) {
      if (!Array.isArray(list)) continue;
      const found = list.find(item => (item.experiment_id || item.id) === experimentId);
      if (found && found.manifest) return found.manifest;
    }
    return null;
  }

  async _completeHumanReview() {
    if (!this.lastResult?.workflow) return;
    const reviewer = (byId("workflow-reviewer")?.value || "").trim();
    if (!reviewer) {
      this._setStatus("Human Review: Reviewer fehlt", "error");
      return;
    }
    const decision = byId("workflow-review-decision")?.value || "ACCEPT_FOR_REVIEWED_RECORD";
    const notes = (byId("workflow-review-notes")?.value || "").trim();
    const checklist = {};
    document.querySelectorAll("[data-review-check]").forEach((input) => { checklist[input.dataset.reviewCheck] = Boolean(input.checked); });
    try {
      const file = await this._readResearchFile(this.lastResult.workflow);
      const payload = JSON.parse(file.content || "{}");
      payload.human_review = {
        status: "READY",
        reviewer,
        decision,
        reviewed_at: new Date().toISOString(),
        notes,
        checklist,
        semantics: "Human review completed; this status does not automatically confirm the hypothesis or promote evidence.",
      };
      await this._saveResearchFile(this.lastResult.workflow, JSON.stringify(payload, null, 2) + "\n", true);
      byId("workflow-human-review-status").textContent = "READY";
      this._setStatus("Human Review: READY", "completed");
    } catch (error) {
      this._setStatus(`Human Review fehlgeschlagen: ${error.message}`, "error");
    }
  }

  async _saveResearchQuestionProposal() {
    if (!this.lastResult?.workflow) return;
    const text = (byId("workflow-rq-proposal-text")?.value || "").trim();
    if (!text) return;
    try {
      const file = await this._readResearchFile(this.lastResult.workflow);
      const payload = JSON.parse(file.content || "{}");
      const proposals = Array.isArray(payload.proposed_research_questions) ? payload.proposed_research_questions : [];
      proposals.push({
        status: "PROPOSED",
        question: text,
        origin: {
          type: "experiment_observation",
          experiment_id: this.lastResult.experiment_id,
          report: this.lastResult.report || null,
        },
        proposed_at: new Date().toISOString(),
        promotion_rule: "Requires human review before canonical registry inclusion and preregistration.",
      });
      payload.proposed_research_questions = proposals;
      await this._saveResearchFile(this.lastResult.workflow, JSON.stringify(payload, null, 2) + "\n", true);
      byId("workflow-rq-proposal-status").textContent = "✓ Als PROPOSED im Workflow-Artefakt gespeichert.";
      byId("workflow-rq-proposal-text").value = "";
    } catch (error) {
      byId("workflow-rq-proposal-status").textContent = `⚠ ${error.message}`;
    }
  }

  _alignProtocolWithQuestion() {
    const questionId = this.elements.question?.value || "";
    if (!questionId || !this.elements.protocol) return;
    const operational = this.protocols.find(item => item.research_question === questionId && item.preregistration);
    if (operational) {
      // A newly selected RQ/protocol must load its frozen defaults. Stale values
      // from the previously selected experiment must not silently survive. Users
      // can still edit seeds/ticks explicitly after this contract has been loaded.
      this.elements.protocol.value = operational.id;
      this._applyProtocol();
      this._renderContract();
      return;
    }
    if (questionId === "RQ-SNN-001" && this.elements.protocol.value === "science_suite_v1") {
      // Long-term stability has no dedicated primary protocol yet. Use the complete
      // suite as an executable diagnostic rather than aborting, while preserving
      // the selected RQ/H and retaining MISMATCH evidence semantics server-side.
      this.elements.protocol.value = "science_all_v1";
      this.activePreset = {
        title: "Long-term stability diagnostic suite",
        conditions: "Diagnostic bundle: PING/Recurrence, Temporal, STDP/Learning, TIME, 5D and Regulation. Not primary long-term stability evidence.",
        ticks: "1000",
        seeds: "42,43,44",
        profiles: {
          standard: "Seeds 42,43,44; complete diagnostic suite; RQ-SNN-001 remains evidence-blocked until a sustained-activity protocol exists.",
        },
      };
      if (this.elements.title) this.elements.title.value = this.activePreset.title;
      if (this.elements.ticks) this.elements.ticks.value = this.activePreset.ticks;
      if (this.elements.seeds) this.elements.seeds.value = this.activePreset.seeds;
      if (this.elements.conditionProfile) this.elements.conditionProfile.value = "standard";
      this._applyConditionProfile(this.activePreset);
      this._renderContract();
    }
  }

  _applyProtocol() {
    const protocol = this.elements.protocol?.value;
    const operational = this._protocolContract(protocol);
    if (operational) {
      this.activePreset = {
        question: operational.research_question,
        hypothesis: operational.hypothesis,
        title: operational.label || operational.id,
        conditions: (operational.conditions || []).map((item) => `${item.id || item}${item.role ? ` (${item.role})` : ""}`).join("; "),
        ticks: String(operational.default_ticks ?? this.elements.ticks?.value ?? "100"),
        seeds: operational.local_authorization_required === true ? operational.default_seed_expression : seedSuggestion(operational.minimum_independent_seeds),
        profiles: { standard: (operational.conditions || []).map((item) => `${item.id || item}${item.role ? ` (${item.role})` : ""}`).join("; ") },
      };
      this._applyPreset(this.activePreset, false);
      if (operational.local_authorization_required === true) {
        [this.elements.hypothesis, this.elements.seeds, this.elements.ticks, this.elements.conditions, this.elements.conditionProfile].forEach(element => {if(element) element.disabled = true;});
      }
      this._renderContract();
      return;
    }

    const presets = {
      science_all_v1: {
        question: "RQ-SUITE-001",
        hypothesis: "H-SUITE-001-A",
        title: "Complete science suite diagnostic",
        conditions: "Diagnostic bundle: PING/Recurrence, Temporal, STDP/Learning, TIME, 5D and Regulation with shared provenance. This suite is not a substitute for each confirmatory preregistration.",
        ticks: "1000",
        seeds: "42,43,44",
        profiles: {
          standard: "Seeds 42,43,44; all registered science-suite runners; grouped conditions and common provenance.",
          pilot: "Seed 42; all science-suite runners as a low-cost diagnostic pilot.",
        },
      },
      science_suite_v1: {
        question: "RQ-SNN-002",
        hypothesis: "H-SNN-002-A",
        title: "Network impulse response",
        conditions: "Seeds 42,43,44; identical initial state per seed; impulse current 100.0; recurrence as controlled treatment.",
        ticks: "8",
        seeds: "42,43,44",
        profiles: {
          standard: "Seeds 42,43,44; identical initial state per seed; impulse current 100.0; recurrence as controlled treatment.",
          replication: "Seeds 42,43,44; two identical replicates per treatment; compare response signature and state digest.",
          sensitivity: "Seeds 42,43,44; vary recurrence treatment only; keep all other parameters fixed.",
        },
      },
      science_time_v1: {
        question: "RQ-TIME-001",
        hypothesis: "H-TIME-001-A",
        title: "Learning timescale calibration",
        conditions: "Seeds 42,43,44; tick ladder up to 1,000,000; measure runtime per stage.",
        ticks: "1000000",
        seeds: "42,43,44",
        profiles: {
          standard: "Seeds 42,43,44; tick ladder up to 1,000,000; measure runtime per stage.",
          short: "Seeds 42,43,44; tick ladder up to 10,000; fast calibration before long run.",
        },
      },
      science_5d_v1: {
        question: "RQ-5D-001",
        hypothesis: "H-5D-001-A",
        title: "Dimensional ablation",
        conditions: "Seeds 0-29; 1D, 2D, 3D, 5D and random graph; dimension/topology only varies.",
        ticks: "8",
        seeds: "0-29",
        profiles: {
          standard: "Seeds 0-29; 1D, 2D, 3D, 5D and random graph; dimension/topology only varies.",
          pilot: "Seeds 0-2; all dimensions/topologies as low-cost pilot.",
        },
      },
      stdp_pair_timing_v1: {
        question: "RQ-STDP-001",
        hypothesis: "H-STDP-001-A",
        title: "Pair-Timing STDP",
        conditions: "Registered protocol: isolated STDPSynapse; initial weight 0.5; delta-t -50 to +50 ms; 10 replicates per delta-t.",
        ticks: "11",
        seeds: "42",
        profiles: { standard: "Registered protocol; inputs defined by protocol.json." },
      },
      runtime_ticks_v1: {
        question: "",
        hypothesis: "",
        title: "Controlled runtime run",
        conditions: "Explicitly document seed, configuration, replicates and stopping criteria.",
        ticks: "100",
        seeds: "42",
        profiles: { standard: "Explicitly document seed, configuration, replicates and stopping criteria." },
      },
    };
    const preset = presets[protocol];
    if (!preset) return;
    this.activePreset = preset;
    this._applyPreset(preset, protocol === "stdp_pair_timing_v1");
    this._renderContract();
  }

  _applyPreset(preset, fixedProtocol) {
    const question = this.elements.question;
    const hypothesis = this.elements.hypothesis;
    if (question && preset.question) question.value = preset.question;
    this._renderHypotheses();
    if (hypothesis && preset.hypothesis) hypothesis.value = preset.hypothesis;
    if (this.elements.title) this.elements.title.value = preset.title;
    if (this.elements.ticks && preset.ticks) this.elements.ticks.value = preset.ticks;
    if (this.elements.seeds && preset.seeds) this.elements.seeds.value = preset.seeds;
    if (this.elements.conditionProfile) this.elements.conditionProfile.value = "standard";
    this._applyConditionProfile(preset);
    [this.elements.question, this.elements.hypothesis, this.elements.title, this.elements.conditions, this.elements.seeds, this.elements.ticks, this.elements.conditionProfile].forEach((element) => {
      if (element) element.disabled = Boolean(fixedProtocol);
    });
  }

  _applyConditionProfile(preset = this.activePreset) {
    const profiles = preset?.profiles || { standard: this.elements.conditions?.value || "" };
    const profile = this.elements.conditionProfile?.value || "standard";
    const condition = profiles[profile] || profiles.standard || "";
    if (this.elements.conditions && condition) this.elements.conditions.value = condition;
  }

  _setStatus(message, state) {
    if (!this.elements.status) return;
    this.elements.status.textContent = message;
    this.elements.status.dataset.state = state;
  }

  _setProgress(percent, label, active, experimentId = "") {
    const value = Math.max(0, Math.min(100, percent));
    if (this.elements.progressBar) {
      this.elements.progressBar.style.width = `${value}%`;
      this.elements.progressBar.parentElement?.classList.toggle("is-running", active);
      this.elements.progressBar.parentElement?.setAttribute("aria-valuenow", String(value));
    }
    if (this.elements.progressLabel) this.elements.progressLabel.textContent = label;
    if (this.elements.progressValue) this.elements.progressValue.textContent = active ? "laufend" : `${value}%`;
    document.dispatchEvent(new CustomEvent("brain5d:experiment-progress", {
      detail: { active, progress: value, label, experimentId },
    }));
  }

  _installViewerEnhancements() {
    document.addEventListener("click", (event) => {
      const fileNode = event.target.closest?.("[data-path]");
      if (fileNode?.dataset?.path && fileNode.closest("#fm-tree, #fm-recent-list")) this.currentViewerPath = fileNode.dataset.path;
      const anchor = event.target.closest?.("#fm-viewer a[href]");
      if (!anchor) return;
      const href = anchor.getAttribute("href");
      if (!href || /^(?:https?:|mailto:|data:|#|\/)/i.test(href)) return;
      const resolved = resolveRelativeResearchPath(this.currentViewerPath, href);
      if (!resolved) {
        event.preventDefault();
        anchor.title = "Blocked unsafe relative path";
        return;
      }
      event.preventDefault();
      this.currentViewerPath = resolved;
      this._openResolvedViewerFile(resolved);
    }, true);

  }

  async _openResolvedViewerFile(path) {
    const researchButton = document.querySelector('.fm-source-btn[data-source="research"]');
    if (researchButton && !researchButton.classList.contains("active")) researchButton.click();
    this.currentViewerPath = path;
    await openFMFile(path);
  }

}
