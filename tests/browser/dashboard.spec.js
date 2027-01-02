import { test, expect } from "@playwright/test";
import { selectRoute, selectLabStage, selectResearchView } from "./routes.js";
import { createReadStream, existsSync, statSync } from "node:fs";
import { createServer } from "node:http";
import { extname, join, normalize, resolve } from "node:path";

const STATIC_ROOT = resolve("src/dashboard/static");
const contentTypes = {
  ".css": "text/css",
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".json": "application/json",
};

let server;

function startStaticServer() {
  server = createServer((request, response) => {
    const requestPath = decodeURIComponent((request.url || "/").split("?")[0]);
    const relativePath = requestPath === "/" ? "index.html" : requestPath.slice(1);
    const filePath = normalize(join(STATIC_ROOT, relativePath));
    if (!filePath.startsWith(STATIC_ROOT) || !existsSync(filePath) || !statSync(filePath).isFile()) {
      response.writeHead(404);
      response.end("Not found");
      return;
    }
    response.writeHead(200, { "Content-Type": contentTypes[extname(filePath)] || "text/plain" });
    createReadStream(filePath).pipe(response);
  });
  return new Promise((resolveServer) => server.listen(4173, "127.0.0.1", resolveServer));
}

test.beforeAll(async () => startStaticServer());
test.afterAll(async () => new Promise((resolveServer) => server.close(resolveServer)));

async function openDashboard(page, batchResponse = null) {
  await page.route("https://cdnjs.cloudflare.com/**", (route) => route.fulfill({ status: 200, body: "" }));
  await page.route("**/api/**", async (route) => {
    const request = route.request();
    const url = new URL(request.url());
    if (url.pathname === "/api/experiment/workflow/catalog") {
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          questions: [
            { id: "RQ-BROWSER-001", label: "Browser workflow contract" },
            { id: "RQ-BROWSER-002", label: "Exploratory browser path" },
          ],
          hypotheses: [{ id: "H-BROWSER-001-A", question_id: "RQ-BROWSER-001", label: "The workflow is traceable" }],
          protocols: [{
            id: "browser_protocol",
            label: "Browser protocol",
            research_question: "RQ-BROWSER-001",
            hypothesis: "H-BROWSER-001-A",
            preregistration: "PREREG-BROWSER-001",
            default_seed_expression: "10-12",
            default_ticks: 24,
            tick_aware: true,
            batch_governance_eligible: true,
          }, ...(batchResponse ? [{
            id: "browser_protocol_second", label: "Second binding",
            research_question: "RQ-BROWSER-001", hypothesis: "H-BROWSER-001-A",
            preregistration: "PREREG-BROWSER-002", default_seed_expression: "31-33",
            default_ticks: 48, tick_aware: true, batch_governance_eligible: true,
          }] : [])],
          batch_execution: { allowed: Boolean(batchResponse), source_commit: "synthetic-browser-freeze",
            reason: batchResponse ? "Synthetic fixture only" : "Dedicated isolated experiment workspace required.",
            max_protocols: 8, max_declared_work: 2500000 },
          batch_coverage: { research_questions_without_registered_binding: [
            { id: "RQ-BROWSER-002" }], governance_blocked_registered_protocols: [] },
          next_experiment_id: "EXP-BROWSER-0001",
        }),
      });
      return;
    }
    if (url.pathname === "/api/gate/status") {
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          overall: "pending",
          live_runtime: [],
          gate_a: { items: [] },
          gate_b: { items: [] },
          gate_c: { items: [] },
        }),
      });
      return;
    }
    if (url.pathname === "/api/publication/current") {
      const parts = ["I","II","III","IV","V","VI","VII","VIII","IX","X","XI"];
      const content = "# Test manuscript\n\n## Inhaltsverzeichnis\n\n" + parts.map(part => `- [Teil ${part}](#part-${part.toLowerCase()})`).join("\n") + "\n\n" + parts.map(part => `<a id="part-${part.toLowerCase()}"></a>\n\n# Teil ${part} – Test heading\n\n${"Test paragraph. ".repeat(80)}`).join("\n\n");
      await route.fulfill({ json: { entrypoint_path: "publications/2026-09-17_recursive-epistemics_v1.8/MANUSCRIPT.md", content, edition: "1.8", chapters: [] } });
      return;
    }
    if (url.pathname === "/api/releases/timeline") {
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          sources: [
            { name: "TODO", available: true },
            { name: "ROADMAP", available: true },
            { name: "CHANGELOG", available: true },
          ],
          entries: [{
            date: "2026-09-07",
            title: "Release timeline restoration",
            sources: ["TODO", "ROADMAP", "CHANGELOG"],
            items: [{ text: "Timeline is visible in Release", done: true }],
          }],
        }),
      });
      return;
    }
    if (url.pathname === "/api/release/development-timeline") {
      const stages = Array.from({ length: 11 }, (_, stage) => ({
        stage,
        id: `stage_${stage}`,
        name: stage === 3 ? "Plastisches Nervengewebe" : `Entwicklungsstufe ${stage}`,
        short_label: stage === 3 ? "Plastizität" : `Stufe ${stage}`,
        description: [`Beschreibung für Stufe ${stage}`],
        scale: { neurons: "1", synapses: "1" },
        criteria: [{ id: `criterion_${stage}`, label: "Structured criterion", status: stage <= 3 ? "verified" : "planned", evidence: [] }],
        implementation_score: stage <= 3 ? 1 : 0,
        verification_score: stage <= 2 ? 0.8 : stage === 3 ? 0.6 : 0,
        research_readiness_score: stage === 3 ? 0.25 : 0,
        status: stage < 3 ? "reached" : stage === 3 ? "active" : "planned",
        relevant_modules: [],
        relevant_tests: [],
        relevant_experiments: [],
        relevant_research_questions: [],
        known_limits: [],
        open_todos: [],
        next_technical_steps: [],
      }));
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          schema_version: 1,
          current_stage: 3.4,
          scientific_stage: 2.8,
          stage_floor: 3,
          stage_next: 4,
          progress_to_next: 0.4,
          scientific_progress_to_next: 0.8,
          current_label: "Plastisches Nervengewebe -> Spezialisierten Arealen",
          scientific_label: "Rekurrenz -> Plastisches Nervengewebe",
          current_runtime: { neurons: 5000, synapses: 3631, source: "runtime", status: "active", snapshot_tick: null },
          last_observed_runtime: null,
          stages,
          engineering_score: 0.74,
          verification_score: 0.61,
          scientific_evidence_score: 0.29,
          confidence: 0.86,
          sources: [],
          last_updated: "2026-09-09T00:00:00Z",
          scientific_note: "Engineering maturity does not imply evidence of consciousness.",
          consciousness_claim: "unsupported",
        }),
      });
      return;
    }
    if (url.pathname === "/api/experiment/workflow/batch" && request.method() === "POST") {
      const body = JSON.parse(request.postData() || "{}");
      if (batchResponse) batchResponse.body = body;
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          ok: true,
          workflow_id: body.batch_id || "EXP-BROWSER-0001",
          report: "workflows/EXP-BROWSER-0001.json",
          report_markdown: "workflows/EXP-BROWSER-0001.md",
          completed: body.protocols.length,
          failed: 0,
          results: body.protocols.map((protocol) => ({ protocol, status: "completed" })),
        }),
      });
      return;
    }
    await route.fulfill({ status: 200, contentType: "application/json", body: "{}" });
  });
  await page.goto("/");
  await selectLabStage(page, "run");
  await expect(page.locator("#workflow-status")).toHaveText("Bereit");
}



test("batch dialog retains all same-question protocols, frozen options and truthful completion", async ({ page }) => {
  const batchResponse = { body: null };
  await openDashboard(page, batchResponse);
  await selectResearchView(page, "runs");
  await expect(page.locator("#workflow-experiment-library")).toBeVisible();
  await expect(page.locator("#workflow-series-open")).toHaveText("Neue Reihe");
  await expect(page.locator("#workflow-active-experiments")).toContainText("Keine aktiven Experimente.");
  await expect(page.locator("#workflow-archived-experiments")).toContainText("Archiv ist leer.");

  await selectResearchView(page, "plan");
  await page.locator("#workflow-batch-open").click();
  await expect(page.locator("#workflow-batch-dialog")).toBeVisible();
  const rows = page.locator(".workflow-batch-protocol");
  await expect(rows).toHaveCount(3);
  const a = rows.filter({ has: page.locator('input[value="browser_protocol"]') });
  const b = rows.filter({ has: page.locator('input[value="browser_protocol_second"]') });
  await expect(a.locator("[data-batch-seeds]")).toHaveValue("10-12");
  await expect(a.locator("[data-batch-ticks]")).toHaveValue("24");
  await expect(a.locator("[data-batch-seeds]")).not.toBeEditable();
  await expect(b.locator("[data-batch-ticks]")).not.toBeEditable();
  await expect(rows.filter({ hasText: "RQ-BROWSER-002" }).locator('input[type="checkbox"]')).toBeDisabled();
  await a.locator('input[type="checkbox"]').check();
  await b.locator('input[type="checkbox"]').check();
  await page.locator("#workflow-batch-id").fill("EXP-BROWSER-BATCH");
  page.once("dialog", dialog => dialog.accept());
  await page.locator("#workflow-batch-start").click();

  await expect(page.locator("#workflow-batch-status")).toContainText("2 abgeschlossen");
  await selectResearchView(page, "results");
  await expect(page.locator("#workflow-result")).toContainText("EXP-BROWSER-BATCH");
  await expect(page.locator("#workflow-batch-dialog")).not.toBeVisible();
  await expect(page.locator("#footer-experiment-state")).toContainText("Experiment-Workflow abgeschlossen");
  await expect(page.locator("#footer-experiment")).toBeVisible();
  expect(batchResponse.body.protocols).toEqual(["browser_protocol","browser_protocol_second"]);
  expect(batchResponse.body.protocol_options.browser_protocol).toEqual({ seeds: "10-12", ticks: 24 });
  expect(batchResponse.body.protocol_options.browser_protocol_second).toEqual({ seeds: "31-33", ticks: 48 });
  expect(batchResponse.body.confirm_registered_batch).toBe(true);
  expect(batchResponse.body.source_commit).toBe("synthetic-browser-freeze");
});

test("batch launch is disabled when actual authorization is absent", async ({ page }) => {
  await openDashboard(page);
  await selectResearchView(page, "plan");
  await page.locator("#workflow-batch-open").click();
  await expect(page.locator("#workflow-batch-dialog")).toBeVisible();
  await expect(page.locator("#workflow-batch-start")).toBeDisabled();
  await expect(page.locator(".workflow-batch-selection-tools")).toContainText("Dedicated isolated experiment workspace required");
  await expect(page.locator(".workflow-batch-protocol input[type=checkbox]:not(:disabled)")).toHaveCount(0);
});

test("question cards open complete detail and transfer to controlled run", async ({ page }) => {
  await openDashboard(page);
  await selectLabStage(page, "question");

  const card = page.locator('.research-rq-card[data-rq-id="RQ-BROWSER-001"]');
  await expect(card).toBeVisible();
  await expect(card).toContainText("Browser workflow contract");
  await expect(card).toContainText("H-BROWSER-001-A");

  await card.click();
  const detail = page.locator("#workflow-research-detail");
  await expect(detail).toBeVisible();
  await expect(detail).toHaveAttribute("open", "");
  await expect(detail).toContainText("RQ-BROWSER-001");
  await expect(detail).toContainText("The workflow is traceable");
  await expect(detail).toContainText("browser_protocol");

  const stored = page.locator("#workflow-rq-experiments");
  await expect(stored).not.toHaveAttribute("open", "");
  await expect(page.locator("#workflow-rq-experiment-list")).toContainText("aufklappen");
  await stored.locator("summary").click();
  await expect(stored).toHaveAttribute("open", "");

  await page.locator("#workflow-research-detail-use").click();
  await expect(page.locator('[data-lab-stage="run"]')).toBeVisible();
  await expect(page.locator("#workflow-question")).toHaveValue("RQ-BROWSER-001");
  await expect(page.locator("#workflow-hypothesis")).toHaveValue("H-BROWSER-001-A");
  await expect(page.locator("#workflow-protocol")).toHaveValue("browser_protocol");
});

test("research help explains operational and exploratory status", async ({ page }) => {
  await openDashboard(page);
  await page.locator("#help-toggle").click();
  await expect(page.locator("#context-help-title")).toHaveText("Research Workspace");
  await expect(page.locator("#context-help-text")).toContainText("Operational bedeutet");
  await expect(page.locator("#context-help-text")).toContainText("Exploratory bedeutet");
  await expect(page.locator("#context-help-text")).toContainText("niemals automatisch");
});

test("research workspace switches between experiments, files and registry", async ({ page }) => {
  await openDashboard(page);
  await selectLabStage(page, "run");

  await expect(page.locator(".research-subtab")).toHaveCount(3);
  await expect(page.locator('.research-subpanel[data-subpanel="experiments"]')).toBeVisible();
  await expect(page.locator('.research-subpanel[data-subpanel="files"]')).toBeHidden();
  await expect(page.locator('.research-subpanel[data-subpanel="registry"]')).toBeHidden();

  await selectRoute(page, "files", "browse");
  await expect(page.locator('.research-subpanel[data-subpanel="files"]')).toBeVisible();
  await expect(page.locator('.research-subpanel[data-subpanel="experiments"]')).toBeHidden();

  await selectRoute(page, "old", "science-registry");
  await expect(page.locator('.research-subpanel[data-subpanel="registry"]')).toBeVisible();
  await expect(page.locator('#mhrn-research-docs')).toBeVisible();
  await expect(page.locator('.research-subpanel[data-subpanel="experiments"]')).toBeHidden();
  await expect(page.locator('.research-subpanel[data-subpanel="files"]')).toBeHidden();
});

test("navigation and box-state controls remain usable", async ({ page }) => {
  await openDashboard(page);
  await selectRoute(page, "old", "science-network");
  await expect(page.locator("#tab-network")).toHaveClass(/active/);
  await selectLabStage(page, "run");
  await expect(page.locator("#tab-research")).toHaveClass(/active/);

  const box = page.locator(".tab-content.active .box-state-ready:visible").first();
  await expect(box).toBeVisible();
  const ownControls = box.locator(":scope > .box-state-header > .box-state-tools");
  await ownControls.locator('[data-box-state="minimized"]').click();
  await expect(box).toHaveClass(/box-state-minimized/);
  await ownControls.locator('[data-box-state="maximized"]').click();
  await expect(box).toHaveClass(/box-state-maximized/);
  await page.keyboard.press("Escape");
  await expect(box).not.toHaveClass(/box-state-maximized/);
});

test("Release workspace renders the documentation timeline", async ({ page }) => {
  await openDashboard(page);
  await selectRoute(page, "release", "timeline");
  await expect(page.locator("#release-timeline-list .timeline-entry")).toHaveCount(1);
  await expect(page.locator("#release-timeline-list")).toContainText("Release timeline restoration");
  await expect(page.locator("#release-timeline-sources")).toContainText("TODO");
  // The redesigned shell separates chronological releases from maturity.
  await expect(page.locator('[data-release-view="development"]')).toBeHidden();

  for (const view of ["releases", "preview", "timeline", "development", "science", "publication", "documents", "gate"]) {
    await selectRoute(page, "release", view);
    await expect(page.locator(`[data-release-view="${view}"]`)).toBeVisible();
  }

  await selectRoute(page, "release", "science");
  await expect(page.locator("#scientific-progress-timeline")).toBeVisible();
  await expect(page.locator("#scientific-progress-timeline")).toContainText("Scientific Timeline");
  await expect(page.locator("#scientific-progress-timeline .scientific-progress-status-legend .scientific-status-met")).toBeVisible();
  await expect(page.locator("#scientific-progress-timeline .scientific-progress-status-legend .scientific-status-partial")).toBeVisible();
  await expect(page.locator("#scientific-progress-timeline .scientific-progress-status-legend .scientific-status-open")).toBeVisible();
  await expect(page.locator("#scientific-progress-timeline .scientific-stage-meta .scientific-status-mark")).toHaveCount(11);
  const stageTenName = page.locator('#scientific-progress-timeline [data-scientific-stage="10"] .scientific-stage-name');
  await expect(stageTenName).toHaveText("Bewusstseinsforschung");
  await expect(stageTenName).toHaveCSS("overflow-wrap", "anywhere");
  expect(await stageTenName.evaluate((element) => element.scrollWidth <= element.clientWidth)).toBe(true);
  await page.locator('#scientific-progress-timeline [data-scientific-stage="0"]').click();
  await expect(page.locator("#scientific-progress-detail .scientific-status-met")).toHaveCount(5);
  await expect(page.locator("#scientific-progress-detail .scientific-status-partial")).toHaveCount(1);
  await expect(page.locator("#scientific-progress-detail")).toContainText("met");
  await expect(page.locator("#scientific-progress-detail")).toContainText("partial");
  await expect(page.locator("#scientific-progress-detail .scientific-reference-panel")).toContainText("CLAIM-EVAL-006");
  await expect(page.locator("#scientific-progress-detail .scientific-reference-panel")).toContainText("EVID-2026-18");
  await expect(page.locator("#scientific-progress-detail .scientific-reference-panel")).toContainText(/Experimente & Hypothesen|Experiments & Hypothesen/);
  await expect(page.locator("#scientific-progress-detail .scientific-reference-panel")).toContainText("H-EVAL-006-A");
  await expect(page.locator("#scientific-progress-detail .scientific-source-link").first()).toBeVisible();
  await page.locator("#scientific-progress-detail .scientific-source-link").first().click();
  await expect(page.locator("#fm-viewer-dialog")).toBeVisible();
  await page.locator("#fm-dialog-close").click();
  const claimReference = page.locator('#scientific-progress-detail .scientific-reference-group').first().getByRole("button", { name: "CLAIM-EVAL-006" });
  await expect(claimReference).toHaveAttribute("data-scientific-source-path", "registry/claims.yaml");
  await claimReference.click();
  await expect(page.locator("#fm-viewer-dialog")).toBeVisible();
  await page.locator("#fm-dialog-close").click();
  await page.locator('#scientific-progress-timeline [data-scientific-stage="1"]').click();
  await expect(page.locator("#scientific-progress-detail .scientific-status-open")).toHaveCount(1);
  await expect(page.locator("#scientific-progress-detail")).toContainText("open");
  const replicationReference = page.locator('#scientific-progress-detail .scientific-source-link').filter({ hasText: "INDEPENDENT_REPLICATION.md" });
  await expect(replicationReference).toHaveAttribute("data-scientific-source-kind", "project");
  await replicationReference.click();
  await expect(page.locator("#fm-viewer-dialog")).toBeVisible();
  await page.locator("#fm-dialog-close").click();
  await page.locator('#scientific-progress-timeline [data-scientific-stage="2"]').click();
  await expect(page.locator('#scientific-progress-detail .scientific-source-directory-link').filter({ hasText: "research/protocols" })).toHaveAttribute("data-scientific-source-path", "protocols/COGNITION_CONSCIOUSNESS.md");
  await page.locator('#scientific-progress-timeline [data-scientific-stage="6"]').click();
  const directorySource = page.locator('#scientific-progress-detail .scientific-source-directory-link').first();
  await expect(directorySource).toHaveAttribute("data-scientific-source-path", /experiments\/EXP-EMP-20260910\/016-memory_delayed_information_v1\/manifest\.json/);
  await directorySource.click();
  await expect(page.locator("#fm-viewer-dialog")).toBeVisible();
  await page.locator("#fm-dialog-close").click();

  await selectRoute(page, "release", "publication");
  await expect(page.locator('[data-release-view="publication"]')).toBeVisible();
  await expect(page.locator('[data-release-view="publication"] .workspace-kicker')).toHaveText("SCIENTIFIC MATURITY");
  await expect(page.locator('[data-release-view="publication"] #scientific-work-title')).toHaveText("Wissenschaftliche Gesamtarbeit · 11 Teile");
  await expect(page.locator('[data-release-view="publication"] .scientific-progress-score strong')).toHaveText("87.3%");
  await expect(page.locator('[data-release-view="publication"] .scientific-two-axis-note > div')).toHaveCount(2);
  await expect(page.locator('[data-release-view="publication"] .scientific-work-card')).toHaveCount(11);
  await expect(page.locator('[data-release-view="publication"] .scientific-work-metric')).toHaveCount(11);
  await expect(page.locator('[data-release-view="publication"] .scientific-work-met')).not.toHaveCount(0);
  await expect(page.locator('[data-release-view="publication"] .scientific-work-partial')).not.toHaveCount(0);
  await expect(page.locator('[data-release-view="publication"] .scientific-work-open')).toHaveCount(1);
  await expect(page.locator('[data-release-view="publication"]')).toContainText("100%");
  await expect(page.locator('[data-release-view="publication"]')).toContainText("50%");
  await page.locator('[data-release-view="publication"] [data-scientific-work-part="part-iv"]').click();
  await expect(page.locator("body")).toHaveAttribute("data-current-route", "reader");
  await expect(page.locator(".pub-reader-part-index a")).toHaveCount(11);
  await expect(page.getByRole("heading", { name: /Teil IV – Test heading/ })).toBeFocused();
  await page.locator('.pub-reader-part-index [data-pub-anchor="part-xi"]').click();
  await expect(page.getByRole("heading", { name: /Teil XI – Test heading/ })).toBeFocused();

  await selectRoute(page, "release", "development");
  await expect(page.locator("#development-timeline-track .dev-node-marker-tech")).toContainText("hier");
  await expect(page.locator('#development-timeline-track .dev-node')).toHaveCount(11);
  await expect(page.locator('#development-timeline-track .dev-node-marker-sci')).toContainText('Forschungs-Infrastruktur');
  await expect(page.locator('#development-timeline-track [data-development-stage="3"]')).toHaveClass(/is-tech-here/);
  await expect(page.locator('#development-timeline-track [data-development-stage="2"]')).toHaveClass(/is-sci-here/);
  await expect(page.locator("#development-score-grid")).toContainText("EVID-Verknüpfungsquote");
  await expect(page.locator("#development-score-grid .dev-stat").filter({hasText:"EVID-Verknüpfungsquote"})).toContainText("nicht bewertet");
  await expect(page.locator("#development-score-grid .dev-stat").filter({hasText:"Unabhängig replizierte Claims"})).toContainText("unbekannt");
  await expect(page.locator("#development-scale-grid .dev-scale")).toHaveCount(2);
  await expect(page.locator("#development-scale-grid")).toContainText("5.000");
  await page.locator('#development-stage-list [data-development-stage="3"]').click();
  await expect(page.locator("#development-detail")).toBeVisible();
  await expect(page.locator("#development-detail")).toContainText("Plastisches Nervengewebe");
  await expect(page.locator("#development-detail .release-status-mark")).not.toHaveCount(0);

  await selectRoute(page, "release", "documents");
  await page.locator('[data-release-document="08-roadmap/TODO.md"]').click();
  await expect(page.locator("body")).toHaveAttribute("data-current-area", "files");
  await expect(page.locator("#fm-viewer-dialog")).toBeVisible();
});

test("active workspace remains clear of fixed chrome and footer", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await openDashboard(page);
  const metrics = await page.evaluate(() => {
    const rect = (selector) => document.querySelector(selector)?.getBoundingClientRect();
    const topbar = rect(".topbar");
    const primaryNav = rect(".brain5d-primary-nav");
    const active = rect(".tab-content.active");
    const footer = rect("#mhrn-global-status");
    const horizontalNavBottom = primaryNav && primaryNav.width > primaryNav.height ? primaryNav.bottom : 0;
    const chromeBottom = Math.max(topbar?.bottom || 0, horizontalNavBottom);
    const startTop = active?.top || 0;
    const maxScroll = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
    window.scrollTo(0, maxScroll);
    const endBottom = rect(".tab-content.active")?.bottom || 0;
    return { chromeBottom, startTop, footerTop: footer?.top || window.innerHeight, endBottom };
  });

  expect(metrics.startTop).toBeGreaterThanOrEqual(metrics.chromeBottom);
  expect(metrics.endBottom).toBeLessThanOrEqual(metrics.footerTop + 1);
});

for (const viewport of [{ width: 1440, height: 900 }, { width: 1024, height: 768 }, { width: 390, height: 844 }]) {
  test(`responsive shell has no horizontal overflow at ${viewport.width}px`, async ({ page }) => {
    await page.setViewportSize(viewport);
    await openDashboard(page);
    const metrics = await page.evaluate(() => {
      const footer = document.querySelector("#mhrn-global-status").getBoundingClientRect();
      return {
        horizontalOverflow: document.documentElement.scrollWidth - window.innerWidth,
        footerWidth: footer.width,
        viewportWidth: window.innerWidth,
        footerVisible: footer.height > 0,
      };
    });
    expect(metrics.horizontalOverflow).toBeLessThanOrEqual(1);
    expect(metrics.footerWidth).toBeLessThanOrEqual(metrics.viewportWidth);
    expect(metrics.footerVisible).toBe(true);
  });
}


test("large registry is bounded, searchable, and retains the canonical file link", async ({page}) => {
  const docs=Array.from({length:24000},(_,i)=>({name:`doc-${String(i).padStart(5,"0")}.md`,path:`registry/doc-${String(i).padStart(5,"0")}.md`,kind:"registry"}));
  await openDashboard(page);
  await page.route("**/api/research/documents",route=>route.fulfill({json:{documents:docs}}));
  await page.route("**/api/research/reports",route=>route.fulfill({json:{reports:[]}}));
  await page.route("**/api/research/ai-reports",route=>route.fulfill({json:{reports:[]}}));
  await selectRoute(page,"old","science-registry");
  const list=page.locator("#research-documents-list");
  await expect(list.locator("article.research-item")).toHaveCount(100);
  await expect(list.getByRole("status")).toContainText("24.000");
  await list.getByRole("button",{name:"Nächste",exact:true}).click();
  await expect(list.getByRole("status")).toContainText("101–200");
  await page.locator("#registry-search").fill("doc-23999");
  await expect(list.locator("article.research-item")).toHaveCount(1);
  await expect(list.locator("[data-research-path]")).toHaveAttribute("data-research-path","registry/doc-23999.md");
  await page.locator("#registry-search").fill("");
  await expect(list.locator("article.research-item")).toHaveCount(100);
});


test("initial paint never exposes compatibility dashboard while workspace bootstrap is delayed", async ({ page }) => {
  await page.addInitScript(() => localStorage.setItem("b5d-theme", "dark"));
  await page.route("https://cdnjs.cloudflare.com/**", route => route.fulfill({ status: 200, body: "" }));
  await page.route("https://cdn.jsdelivr.net/**", route => route.fulfill({ status: 200, body: "" }));
  await page.route("**/api/**", route => route.fulfill({ json: {} }));
  let releaseBootstrap;
  const blocked = new Promise(resolve => { releaseBootstrap = resolve; });
  await page.route("**/app.js?*", async route => { await blocked; await route.continue(); });
  try {
    await page.goto("/#mhrn/science/overview", { waitUntil: "commit" });
    await expect(page.locator("#mhrn-boot-status")).toBeVisible();
    await expect(page.locator("html")).toHaveAttribute("data-mhrn-boot", "pending");
    await expect(page.locator("body")).toHaveAttribute("data-theme", "dark");
    await expect(page.locator("#tab-overview")).not.toBeVisible();
    await expect(page.locator(".topbar")).not.toBeVisible();
  } finally { releaseBootstrap(); }
  await expect(page.locator("#mhrn-primary-navigation")).toBeVisible();
  await expect(page.locator("#mhrn-boot-status")).not.toBeVisible();
  await expect(page.locator("body")).toHaveAttribute("data-current-area", "science");
  await expect(page.locator("body")).toHaveAttribute("data-current-route", "overview");
});

test("failed bootstrap offers a retry without exposing legacy controls", async ({ page }) => {
  await page.route("https://cdnjs.cloudflare.com/**", route => route.fulfill({ status: 200, body: "" }));
  await page.route("https://cdn.jsdelivr.net/**", route => route.fulfill({ status: 200, body: "" }));
  await page.route("**/api/**", route => route.fulfill({ json: {} }));
  await page.route("**/app.js?*", route => route.abort());
  await page.goto("/#mhrn/science/overview");
  await expect(page.locator("#mhrn-boot-retry")).toBeVisible({timeout: 20000});
  await expect(page.locator("#mhrn-boot-retry")).toHaveAttribute("href", /#mhrn\/science\/overview$/);
  await expect(page.locator("#tab-overview")).not.toBeVisible();
  await expect(page.locator("#mhrn-boot-status")).toBeVisible();
});