import { test, expect } from '@playwright/test';
import { selectRoute } from './routes.js';

const base = process.env.MHRN_AUDIT_BROWSER_BASE || 'http://127.0.0.1:4174';

test('structural inspector renders backend values as rectangular X/Y and distinct empty states', async ({ page }) => {
  // The actual journal endpoint is covered by the Python engineering tests. Here
  // the browser fixture supplies a labelled rectangular matrix to verify display.
  const kinds = [];
  await page.route('**/api/structural/heatmap?kind=*', async route => {
    const kind = new URL(route.request().url()).searchParams.get('kind'); kinds.push(kind);
    const empty = kind === 'neuron_removals';
    const unavailable = kind === 'synapse_removals';
    await route.fulfill({ json: unavailable ? { available: false, reason: 'structural_subsystem_not_attached' } : {
      available: true, source: 'structural_journal', values: empty ? [[0,0,0,0,0],[0,0,0,0,0]] : [[0,1,0,0,0],[0,0,0,2,0]],
      max_value: empty ? 0 : 2, window_limit: 100, history_count: 2, matching_count: empty ? 0 : 2,
      projected_count: empty ? 0 : 2, unlocated_count: 0, tick_from: 4, tick_to: 5, populated_cells: empty ? 0 : 2,
    }});
  });
  page.on('pageerror', error => console.error(error.message));
  await page.goto(base);
  await page.waitForFunction(() => window.MHRNWorkspaceArchitecture?.navigationEntries);
  await selectRoute(page, 'control', 'structural');
  const panel = page.locator('#mhrn-structural-inspector');
  const map = panel.locator('#structural-heatmap');
  await expect(map).toContainText('2 × 5');
  await expect(map).toContainText('structural_journal');
  await expect(map.locator('canvas')).toHaveAttribute('width', '2');
  await expect(map.locator('canvas')).toHaveAttribute('height', '5');
  await panel.locator('#structural-heatmap-kind').selectOption('neuron_removals');
  await expect(map).toContainText('Keine Ereignisse dieses Typs');
  await expect(map.locator('canvas')).toHaveCount(0);
  await panel.locator('#structural-heatmap-kind').selectOption('synapse_removals');
  await expect(map).toContainText('Struktur-Subsystem nicht angebunden');
  expect(kinds).toContain('total_structural_activity');
});

test('unattached cognition has guidance, and real reference memory shows provenance without fake observation', async ({ page }) => {
  await page.request.post(`${base}/__test__/cognition`, { data: { available: false } });
  page.on('pageerror', error => console.error(error.message));
  await page.goto(base);
  await page.waitForFunction(() => window.MHRNWorkspaceArchitecture?.navigationEntries);
  await selectRoute(page, 'old', 'wesen-cognition');
  const panel = page.locator('#mhrn-cognition');
  await expect(panel.locator('[data-memory]')).toContainText('ExperienceEngine nicht angebunden');
  await expect(panel.locator('#cognition-read-enabled')).toHaveCount(0);
  await page.request.post(`${base}/__test__/cognition`, { data: { available: true } });
  await panel.locator('[data-refresh]').click();
  await expect(panel.locator('[data-memory]')).toContainText('ExperienceEngine.MemoryStore');
  await expect(panel.locator('[data-memory]')).toContainText('browser-reference-only');
  await panel.locator('#cognition-read-enabled').uncheck();
  await expect(panel.locator('[data-world]')).toContainText('Vorhersagedaten nicht verfügbar');
  await expect(panel.locator('[data-prediction-export]')).toHaveCount(0);
  await page.request.post(`${base}/__test__/cognition`, { data: { available: false } });
});
