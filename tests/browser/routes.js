import { expect } from '@playwright/test';

// Exercise visible public navigation rather than clicking hidden legacy buttons.
export async function selectRoute(page, area, route = 'overview') {
  const entry = await page.evaluate(({area, route}) => window.MHRNWorkspaceArchitecture.navigationEntries.find(item => item.area === area && item.route === route), {area, route});
  if (!entry) throw new Error(`Unknown route ${area}/${route}`);
  const menu = page.locator('#mhrn-menu-toggle');
  if (await page.locator("body").getAttribute("data-current-group") !== entry.group) {
    if (!(await page.locator(`[data-mhrn-group="${entry.group}"]`).isVisible()) && await menu.isVisible()) await menu.click();
    await page.locator(`[data-mhrn-group="${entry.group}"]`).click();
  }
  const target = page.locator(`[data-cockpit-route="${area}/${route}"]`);
  if (!(await target.isVisible())) await target.locator('xpath=ancestor::details').locator('summary').click();
  await target.click();
  await expect(page.locator('body')).toHaveAttribute('data-current-area', area);
  await expect(page.locator('body')).toHaveAttribute('data-current-route', route);
}

export async function selectLabStage(page, stage) {
  await selectRoute(page, 'science', 'experiments');
  await page.locator(`[data-lab-stage-button="${stage}"]`).click();
  await expect(page.locator(`[data-lab-stage="${stage}"]`)).toBeVisible();
}

export async function selectResearchView(page, view) {
  if (view === 'files') return selectRoute(page, 'files', 'browse');
  if (view === 'external') return selectRoute(page, 'review', 'external');
  const stage = { plan: 'run', runs: 'series', review: 'evidence', question: 'question', results: 'results' }[view];
  if (!stage) throw new Error(`Unknown research view: ${view}`);
  await selectLabStage(page, stage);
}
