import { test, expect } from '@playwright/test';
import { selectRoute } from './routes.js';

test('seven capability areas, honest body data and explicit workshop boundary', async ({page}) => {
  const writes=[];page.on('request',req=>{if(['POST','PUT','PATCH','DELETE'].includes(req.method())) writes.push(req.url());});
  await page.route('**/api/embodiment/sensors',route=>route.fulfill({json:{sensors:[{enabled:false},{enabled:false}],count:2,audit:[]}}));
  await page.route('**/api/embodiment/gateways',route=>route.fulfill({json:{gateways:[{state:'disabled'}],count:1}}));
  await page.route('**/api/cognition/status',route=>route.fulfill({json:{available:false,scientific_status:'engineering_screen_only'}}));
  await page.goto('http://127.0.0.1:4174/');
  await expect(page.locator('[data-mhrn-group]')).toHaveCount(7);
  await expect(page.locator('.mhrn-nav-number')).toHaveCount(0);
  await selectRoute(page,'wesen','overview');
  await expect(page.locator('#capability-status')).toBeVisible();
  await expect(page.locator('#capability-sensors')).toHaveText('0 / 2 aktiviert');
  await expect(page.locator('#capability-gateways')).toHaveText('disabled');
  await expect(page.locator('#capability-cognition')).toHaveText('Nicht verfügbar');
  await expect(page.locator('#capability-badge-2')).toHaveText('LIVE');
  await expect(page.locator('#capability-sandbox')).toBeHidden();
  await selectRoute(page,'old','dashboard-snapshot');
  await expect(page.locator('body')).toHaveAttribute('data-current-group','system');
  await selectRoute(page,'playground','overview');
  await expect(page.locator('#capability-sandbox')).toBeVisible();
  await expect(page.locator('#capability-sandbox x-evidence-badge')).toHaveText('NOT DATA/EVID');
  await page.locator('#capability-model-jump').click();
  await expect(page.locator('#interactive-model-labor')).toBeVisible();
  await expect(page.locator('#registered-labor')).toBeHidden();
  expect(writes).toEqual([]);
});

test('mobile workspace does not clip navigation or source provenance', async ({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto('http://127.0.0.1:4174/');
  await page.emulateMedia({reducedMotion:'reduce'});
  await expect(page.locator('#capability-provenance')).toBeVisible();
  await expect(page.locator('#mhrn-menu-toggle')).toBeVisible();
  await page.locator('#mhrn-menu-toggle').click();
  await expect(page.locator('[data-mhrn-group="playground"]')).toBeVisible();
  expect(await page.evaluate(()=>document.documentElement.scrollWidth <= window.innerWidth+2)).toBe(true);
});

test('modern research workspace offers real coverage and six safe working paths', async ({page}) => {
  const writes=[];page.on('request',req=>{if(['POST','PUT','PATCH','DELETE'].includes(req.method())) writes.push(req.url());});
  await page.route('**/api/experiment/workflow/catalog',route=>route.fulfill({json:{questions:[{id:'RQ-1',completed_manifest_count:1,manifest_scan_complete:true},{id:'RQ-2',completed_manifest_count:0,manifest_scan_complete:true}],hypotheses:[]}}));
  await page.setViewportSize({width:1440,height:900});
  await page.goto('http://127.0.0.1:4174/');
  await expect(page.locator('#cockpit-rq-progress-label')).toHaveText('1 / 2 RQs');
  await expect(page.locator('#cockpit-rq-progress')).toHaveAttribute('value','1');
  await expect(page.locator('.cockpit-path-grid button')).toHaveCount(6);
  await expect(page.locator('.cockpit-api-link')).toHaveAttribute('href','/openapi.json');
  await expect(page.locator('.mhrn-nav-icon svg')).toHaveCount(7);
  await expect(page.locator('.cockpit-hero-art')).toBeVisible();
  await page.locator('.cockpit-path-grid [data-cockpit-jump="review/overview"]').click();
  await expect(page.locator('body')).toHaveAttribute('data-current-group','review');
  expect(writes).toEqual([]);
});
