import { test, expect } from '@playwright/test';
import { selectRoute } from './routes.js';

const BASE = 'http://127.0.0.1:4174/';
const hub = page => page.locator('#mhrn-beginner-hub');
const mode = (page, value) => page.locator(`[data-dashboard-view-choice="${value}"]`);
function observeWrites(page) {
  const writes = [];
  page.on('request', req => { if (['POST', 'PUT', 'PATCH', 'DELETE'].includes(req.method())) writes.push(req.url()); });
  return writes;
}

test('Expert remains the default; beginner tutorial is bilingual, reversible, navigable and read-only', async ({page}) => {
  const writes = observeWrites(page);
  await page.goto(BASE);
  await expect(page.locator('#cockpit-summary')).toBeVisible();
  await expect(mode(page, 'expert')).toHaveAttribute('aria-pressed', 'true');
  await expect(hub(page)).toBeHidden();
  expect(await page.evaluate(() => MHRNWorkspaceArchitecture.navigationEntries.length)).toBe(77);

  await mode(page, 'beginner').click();
  await expect(hub(page)).toBeVisible();
  await expect(page.locator('#tab-overview')).toBeHidden();
  await expect(page.locator('#mhrn-primary-navigation')).toBeHidden();
  await expect(page.locator('#footer-runtime-stop')).toBeVisible();
  await expect(mode(page, 'beginner')).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('#mhrn-beginner-step-0')).toBeVisible();
  await expect(page.locator('#mhrn-beginner-previous')).toBeDisabled();
  await page.locator('#mhrn-beginner-next').focus();
  await page.keyboard.press('Enter');
  await expect(page.locator('#mhrn-beginner-step-1 h3')).toBeFocused();
  await expect(page.locator('[data-beginner-step-choice="1"]')).toHaveAttribute('aria-current', 'step');
  await expect(page.locator('#mhrn-beginner-step-1')).toContainText('not a current experiment or measured result');
  await page.locator('[data-mhrn-language="de"]').click();
  await expect(page.locator('#mhrn-beginner-title')).toHaveText('MHRN verstehen – Schritt für Schritt');
  await expect(page.locator('#mhrn-beginner-step-1')).toContainText('kein aktueller Versuch und kein Messwert');
  await expect(page.locator('#mhrn-beginner-step-count')).toHaveText('Schritt 2 von 3');
  await page.locator('#mhrn-beginner-next').click();
  await expect(page.locator('#mhrn-beginner-step-2')).toContainText('Bestandene Softwaretests');
  await expect(page.locator('#mhrn-beginner-next')).toBeDisabled();
  await page.locator('[data-mhrn-language="en"]').click();
  await expect(page.locator('#mhrn-beginner-step-count')).toHaveText('Step 3 of 3');

  // Existing routes remain canonical (including direct links, Back and reload).
  await hub(page).locator('[data-beginner-route="publication/overview"]').click();
  await expect(page).toHaveURL(/#mhrn\/publication\/overview$/);
  await expect(page.locator('#tab-publication [data-publication-view="simple"]').first()).toBeVisible();
  await expect(hub(page)).toBeHidden();
  await expect(page.locator('#mhrn-beginner-detail-note')).toBeVisible();
  await page.reload();
  await expect(mode(page, 'beginner')).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('#tab-publication')).toBeVisible();
  await page.locator('#mhrn-beginner-nav [data-beginner-route="dashboard/overview"]').click();
  await expect(hub(page)).toBeVisible();
  await page.goBack();
  await expect(page.locator('#tab-publication')).toBeVisible();
  await mode(page, 'expert').click();
  await expect(page.locator('#mhrn-primary-navigation')).toBeVisible();
  await expect(page.locator('#tab-publication')).toBeVisible();
  await expect(page.locator('#mhrn-beginner-nav')).toBeHidden();
  await selectRoute(page, 'science', 'experiments');
  await expect(page.locator('#mhrn-experiment-lab')).toBeVisible();
  expect(await page.evaluate(() => MHRNWorkspaceArchitecture.navigationEntries.length)).toBe(77);
  expect(writes).toEqual([]);
});

test('Beginner status never treats a stale CI receipt as current or technical green as a release', async ({page}) => {
  const actual = await (await page.request.get(`${BASE}api/gate/status`)).json();
  const exact = {...actual, source_freeze: {...actual.source_freeze, current_commit:'test-source', tested_commit:'test-source', current_tree_digest:'test-tree', expected_tree_digest:'test-tree', stale_reason:null},
    ci_status:{...actual.ci_status, head_sha:'test-source', status:'passed'}, scientific_gate:{...actual.scientific_gate, overall:'passed'}, release_readiness:{...actual.release_readiness, overall:'not_ready', ready:false}};
  let scenario = 'exact';
  await page.route('**/api/gate/status', route => scenario === 'unavailable'
    ? route.fulfill({status:503, json:{error:'fixture offline'}})
    : route.fulfill({json:scenario === 'stale' ? {...exact, source_freeze:{...exact.source_freeze, stale_reason:'fixture source changed', current_commit:'changed-source'}} : exact}));
  await page.goto(BASE);
  await mode(page, 'beginner').click();
  await expect(page.locator('#mhrn-beginner-status-ci')).toHaveText('Passed');
  await expect(page.locator('#mhrn-beginner-status-gate')).toHaveText('Passed');
  await expect(page.locator('#mhrn-beginner-status-release')).toHaveText('Not ready');
  scenario = 'stale';
  await expect(page.locator('#mhrn-beginner-status-ci')).toHaveText('Not confirmed for current source');
  await expect(page.locator('#mhrn-beginner-status-gate')).toHaveText('Not confirmed for current source');
  scenario = 'unavailable';
  await expect(page.locator('#mhrn-beginner-status-ci')).toHaveText('Unknown');
  await expect(page.locator('#mhrn-beginner-status-gate')).toHaveText('Unknown');
  await expect(page.locator('#mhrn-beginner-status-release')).toHaveText('Unknown');
});

test('Mobile beginner layout fits the screen and explicit expert handoff only opens the existing lab', async ({page}) => {
  const writes = observeWrites(page);
  await page.setViewportSize({width:390,height:844});
  await page.addInitScript(() => { localStorage.setItem('mhrn-dashboard-view-v1', 'invalid-preference'); });
  await page.goto(BASE);
  await expect(mode(page, 'expert')).toHaveAttribute('aria-pressed','true');
  await mode(page, 'beginner').click();
  await expect(hub(page)).toBeVisible();
  await expect(page.locator('#mhrn-menu-toggle')).toBeHidden();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 2)).toBe(true);
  await page.locator('#mhrn-beginner-expert-lab').click();
  await expect(mode(page, 'expert')).toHaveAttribute('aria-pressed','true');
  await expect(page.locator('#mhrn-experiment-lab')).toBeVisible();
  await expect(page.locator('#mhrn-menu-toggle')).toBeVisible();
  expect(writes).toEqual([]);
});

test('Measured flow pulses only observed new activity; no invented edge events, idle, offline or unwanted motion', async ({page}) => {
  test.setTimeout(75_000);
  const writes = observeWrites(page);
  const baseStatus = await (await page.request.get(`${BASE}api/status`)).json();
  const baseIO = await (await page.request.get(`${BASE}api/live/io-flow`)).json();
  let tick = 10, spikes = 0, input = 5, output = 7, stdp = 10, reward = 20, state = 'running', offline = false;
  await page.route('**/api/status', route => offline ? route.fulfill({status:503,json:{error:'fixture offline'}}) : route.fulfill({json:{...baseStatus,status:state,runtime:{...baseStatus.runtime,controller_state:state},system:{...baseStatus.system,tick,spikes_last_tick:spikes,neurons:64,synapses:128},learning:{...baseStatus.learning,engine_attached:true,stdp_updates:stdp,reward_updates:reward}}}));
  await page.route('**/api/live/io-flow', route => offline ? route.fulfill({status:503,json:{error:'fixture offline'}}) : route.fulfill({json:{...baseIO,source:'live_runtime',current_tick:tick,input_count:3,output_count:2,total_input_spikes:input,total_output_spikes:output,input_mean_rate:0,hidden_mean_rate:0,output_mean_rate:0}}));
  await page.addInitScript(() => {
    window.__measuredPulseLog = [];
    const start = () => new MutationObserver(records => {
      for (const record of records) if (record.target.dataset.livePulse === 'true') window.__measuredPulseLog.push(record.target.dataset.flowNode);
    }).observe(document.body,{subtree:true,attributes:true,attributeFilter:['data-live-pulse']});
    if (document.body) start(); else document.addEventListener('DOMContentLoaded',start,{once:true});
  });
  const value = key => page.locator(`[data-flow-node="${key}"] [data-flow-value]`);
  await page.goto(BASE);
  await mode(page,'beginner').click();
  await expect(page.locator('#mhrn-beginner-flow')).toBeVisible();
  await expect(value('neurons')).toHaveText('0');
  await expect(value('synapses')).toHaveText('128');
  await expect(page.locator('#mhrn-beginner-flow-time')).toContainText('I/O tick 10');
  expect(await page.evaluate(() => window.__measuredPulseLog)).toEqual([]);

  tick=11; spikes=4; input=8; output=9; stdp=11; reward=22;
  await expect(value('neurons')).toHaveText('4');
  await expect(value('learning')).toHaveText('3');
  await expect(value('input')).toHaveText('3');
  await expect(value('output')).toHaveText('2');
  await expect.poll(() => page.evaluate(() => [...new Set(window.__measuredPulseLog)].sort())).toEqual(['input','learning','neurons','output']);
  // Inventory is real, but no per-synapse transfer telemetry exists here.
  await expect(page.locator('[data-flow-node="synapses"]')).not.toHaveAttribute('data-live-pulse','true');
  await page.locator('#mhrn-beginner-motion').click();
  await expect(page.locator('#mhrn-beginner-motion')).toHaveAttribute('aria-pressed','false');
  await page.evaluate(() => {window.__measuredPulseLog=[];});
  tick=12; spikes=5; input=9; output=11; stdp=12; reward=23;
  await expect(value('neurons')).toHaveText('5');
  await expect(page.locator('#mhrn-beginner-flow-time')).toContainText('I/O tick 12');
  expect(await page.evaluate(() => window.__measuredPulseLog)).toEqual([]);

  await page.emulateMedia({reducedMotion:'reduce'});
  await page.locator('#mhrn-beginner-motion').click();
  await expect(page.locator('#mhrn-beginner-flow-motion-note')).toContainText('Reduced motion');
  tick=13; spikes=6; input=10; output=12; stdp=13; reward=24;
  await expect(value('neurons')).toHaveText('6');
  await expect(page.locator('#mhrn-beginner-flow-time')).toContainText('I/O tick 13');
  expect(await page.evaluate(() => window.__measuredPulseLog)).toEqual([]);

  state='idle'; spikes=0;
  await page.emulateMedia({reducedMotion:'no-preference'});
  await expect(page.locator('#mhrn-beginner-status-runtime')).toHaveText('Idle');
  tick=14;
  await expect(value('neurons')).toHaveText('0');
  await expect(page.locator('#mhrn-beginner-flow-time')).toContainText('I/O tick 14');
  expect(await page.evaluate(() => window.__measuredPulseLog)).toEqual([]);

  offline=true;
  await expect(value('neurons')).toHaveText('—');
  await expect(value('input')).toHaveText('—');
  await expect(value('output')).toHaveText('—');
  await expect(page.locator('#mhrn-beginner-flow-time')).toHaveText('Unavailable / no new sample');
  expect(writes).toEqual([]);
});
