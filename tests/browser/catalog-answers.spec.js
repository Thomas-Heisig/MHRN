import { test, expect } from '@playwright/test';
import { readFile } from 'node:fs/promises';
import { resolve, relative } from 'node:path';

// A rendered frontend contract fixture, not a scientific data run. Serve only
// actual dashboard static modules and styles, with a tiny explicit catalog.
test('short reviewed and unknown answers wrap on mobile without changing outcome semantics', async ({page}) => {
  const staticRoot = resolve('src/dashboard/static');
  await page.route('http://catalog-answer.test/**', async route => {
    const path = new URL(route.request().url()).pathname;
    if (path === '/') {
      await route.fulfill({ contentType: 'text/html', body: '<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"><link rel="stylesheet" href="/frontend/styles/experiment-lab.css"></head><body><main class="experiment-lab-panel"><section id="workflow-research-results" class="research-catalog-results"></section><dialog id="workflow-research-detail"><h3 id="workflow-research-detail-title"></h3><div id="workflow-research-detail-content"></div><button id="workflow-research-detail-use"></button><div id="workflow-research-detail-note"></div></dialog></main></body></html>' });
      return;
    }
    const file = resolve(staticRoot, `.${path}`);
    if (relative(staticRoot, file).startsWith('..')) return route.abort();
    try { await route.fulfill({contentType: file.endsWith('.css') ? 'text/css' : 'text/javascript', body: await readFile(file)}); }
    catch { await route.abort(); }
  });
  await page.setViewportSize({width:390,height:844});
  await page.goto('http://catalog-answer.test/');
  await page.evaluate(async () => {
    const {ExperimentWorkflowPanel} = await import('/experiment-workflow.js');
    const panel = Object.create(ExperimentWorkflowPanel.prototype);
    Object.assign(panel, {elements:{}, hypotheses:[], protocols:[], questions:[
      {id:'RQ-TEST-001', label:'Testfrage körperlich klar eingegrenzt', answer_summary:'Im eingefrorenen Sechs-Neuronen-Test gab es ein Signal. Keine Aussage zu Lernen oder verallgemeinerter Kognition.', answer_state:'bounded_reviewed',answer_outcome:'supports',answer_evidence_ids:['EVID-TEST-1'],answer_independent_authorship_replication:false,answer_replication_class:'INTERNAL_PROMOTION_REPLICATION',literature_sources:[{id:'SRC-TEST-2026',title:'primary source',year:2026,authors:['A. Author'],url:'https://example.test/article'},{id:'SRC-UNSAFE-2026',title:'Unsafe source',url:'javascript:alert(1)'}],answer_verified_source_files:[{path:'research/reports/fixture/receipt.json',sha256:'a'.repeat(64)}],protocol_binding_status:'registered_native_protocol',evidence_status:'review_required',experiment_progress:'data_available',experiment_counts:{completed:1}},
      {id:'RQ-TEST-002', label:'Frage ohne Prüfung', answer_summary:'Noch keine belastbare Antwort',answer_state:'unknown',answer_measurement_status:'Messdaten liegen vor (Dateihash geprüft); fachliche Auswertung/Review offen'},
      {id:'RQ-DET-001', label:'Arbeitsantwort zur Reproduzierbarkeit', answer_summary:'20/20 technische Paare.', answer_state:'bounded_working_answer',answer_owner_interpretation_recorded:true,answer_review_basis:'owner_accepted_bounded_technical_interpretation',answer_evidence_ids:[]},
      {id:'RQ-GEN-001', label:'Vorläufige Forschung', answer_summary:'Technisch nachgerechneter DATA-Kandidat, noch keine EVID-Freigabe.', answer_state:'bounded_data_candidate',answer_candidate_result:'criteria_met',answer_evidence_ids:[],evidence_status:'none'},
      {id:'RQ-BROWSER-001', label:'Negatives Testresultat', answer_summary:'Begrenzte Antwort im Test',answer_state:'bounded_reviewed',answer_outcome:'refutes',answer_evidence_ids:['EVID-TEST-3'],answer_independent_authorship_replication:false},
    ]});
    panel._renderResearchCatalog();
    window.testPanel = panel;
  });
  const first=page.locator('[data-rq-id="RQ-TEST-001"]');
  await expect(first).toContainText('Sechs-Neuronen-Test');
  await expect(first).toContainText('EVID-TEST-1');
  await expect(first).toContainText('nicht unabhängig repliziert');
  await expect(first).toContainText('EVID verknüpft');
  await expect(first).not.toContainText('review_required');
  await expect(first).toContainText('2 Quellen');
  await expect(first).toContainText('Registriertes Protokoll');
  const second=page.locator('[data-rq-id="RQ-TEST-002"]');
  await expect(second).toContainText('Noch keine belastbare Antwort');
  await expect(second).toContainText('0 Quellen');
  await expect(second).toContainText('Kein registriertes natives Protokoll');
  await expect(second).toContainText('fachliche Auswertung/Review offen');
  await expect(page.locator('[data-rq-id="RQ-BROWSER-001"]')).toContainText('Widerlegt');
  const working=page.locator('[data-rq-id="RQ-DET-001"]');
  await expect(working).toContainText('Begrenzte Arbeitsantwort');
  await expect(working).toContainText('Begrenzte Autorinterpretation dokumentiert');
  await expect(working).not.toContainText('menschlicher Quellreview dokumentiert');
  const provisional=page.locator('[data-rq-id="RQ-GEN-001"]');
  await expect(provisional).toContainText('Vorläufige DATA-Antwort');
  await expect(provisional).toContainText('menschliche Review offen');
  await expect(provisional).toContainText('kein EVID');
  await expect(provisional).not.toContainText('menschlicher Quellreview dokumentiert');
  expect(await page.evaluate(() => [...document.querySelectorAll('.research-rq-answer')].every(el => el.scrollWidth <= el.clientWidth + 1 && el.getBoundingClientRect().right <= innerWidth))).toBe(true);
  await page.evaluate(() => window.testPanel._openResearchQuestionDetail('RQ-TEST-001'));
  const detail = page.locator('#workflow-research-detail-content');
  await expect(detail).toContainText('Literatur ist Kontext');
  await expect(detail.locator('a[href="https://example.test/article"]')).toHaveCount(1);
  await expect(detail.locator('a[href^="javascript:"]')).toHaveCount(0);
  await expect(detail).toContainText('Unsafe source');
  await expect(detail).toContainText('research/reports/fixture/receipt.json');
  await expect(detail).toContainText('a'.repeat(64));
});
