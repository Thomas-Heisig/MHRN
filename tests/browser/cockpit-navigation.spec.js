import { test, expect } from '@playwright/test';
import { selectRoute } from './routes.js';

test('seven visible groups preserve all 77 canonical routes', async ({ page }) => {
  test.setTimeout(240_000);
  await page.goto('http://127.0.0.1:4174/');
  await expect(page.locator('[data-mhrn-group]')).toHaveCount(7);
  const entries = await page.evaluate(() => window.MHRNWorkspaceArchitecture.navigationEntries.map(({key,area,route,owner})=>({key,area,route,owner})));
  expect(entries.length).toBe(77);expect(new Set(entries.map(e=>e.key)).size).toBe(77);
  for (const entry of entries) {
    await selectRoute(page, entry.area, entry.route);
    await expect(page.locator(`#tab-${entry.owner}`)).toBeVisible();
    await expect(page.locator(`[data-cockpit-route="${entry.key}"]`)).toHaveAttribute('aria-current','page');
    await expect(page).toHaveURL(new RegExp(`#mhrn/${entry.area}/${entry.route}$`));
  }
});

test('direct route reload and browser history use the same canonical navigation', async ({page}) => {
  await page.goto('http://127.0.0.1:4174/#mhrn/old/wesen-anatomy');
  await expect(page.locator('body')).toHaveAttribute('data-current-route','wesen-anatomy');
  await page.reload();
  await expect(page.locator('body')).toHaveAttribute('data-current-route','wesen-anatomy');
  await selectRoute(page,'review','method');
  await page.goBack();
  await expect(page.locator('body')).toHaveAttribute('data-current-area','review');
  await expect(page.locator('body')).toHaveAttribute('data-current-route','overview');
  await page.goBack();
  await expect(page.locator('body')).toHaveAttribute('data-current-route','wesen-anatomy');
});

test('narrow shell, searchable old route, real registry and no implicit writes', async ({ page }) => {
  const writes=[];page.on('request',req=>{if(['POST','PUT','PATCH','DELETE'].includes(req.method()))writes.push(req.url());});
  await page.setViewportSize({width:390,height:844});
  await page.goto('http://127.0.0.1:4174/');
  await expect(page.locator('#cockpit-summary')).toBeVisible();
  await expect(page.locator('#mhrn-menu-toggle')).toBeVisible();
  await page.locator('#mhrn-menu-toggle').click();
  await expect(page.locator('[data-mhrn-group="being"]')).toBeVisible();
  await page.locator('[data-mhrn-group="being"]').click();
  await expect(page.locator('#mhrn-menu-toggle')).toHaveAttribute('aria-expanded','false');
  await page.locator('#mhrn-cockpit-search').click();
  await page.locator('[data-experience-search]').fill('science-cellmodel');
  await expect(page.locator('[data-command-id="route:old/science-cellmodel"]')).toBeVisible();
  await page.locator('[data-command-id="route:old/science-cellmodel"]').click();
  await expect(page.locator('#mhrn-neuron-model-science')).toBeVisible();
  await selectRoute(page,'science','overview');
  const catalog=await page.request.get('http://127.0.0.1:4174/api/experiment/workflow/catalog');
  expect(catalog.ok()).toBe(true);const {questions}=await catalog.json();
  await expect(page.locator('#cockpit-rq-results')).toContainText(`${questions.length} von ${questions.length}`);
  await expect(page.locator('#cockpit-rq-rows tr').first()).toBeVisible();
  const count = await page.locator('#cockpit-rq-results').textContent();expect(count).not.toContain('Nicht verfügbar');
  await page.locator('#mhrn-cockpit-search').click();
  await page.locator('[data-experience-search]').fill(questions[0].id);
  await page.locator(`[data-command-id="question:${questions[0].id}"]`).click();
  await expect(page.locator('#cockpit-rq-query')).toHaveValue(questions[0].id);
  const philosophical=await page.request.get('http://127.0.0.1:4174/api/research-files/registry/philosophical_questions_claims.yaml');
  expect(philosophical.ok()).toBe(true);expect(await philosophical.text()).toContain('RQ-PHIL-009');
  await expect(page.locator('[data-review-file="registry/philosophical_questions_claims.yaml"]')).toBeVisible();
  expect(await page.evaluate(()=>document.documentElement.scrollWidth <= window.innerWidth+2)).toBe(true);
  expect(writes).toEqual([]);
});
