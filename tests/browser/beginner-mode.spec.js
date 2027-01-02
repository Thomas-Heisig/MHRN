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
  const writes = observeWrites(page);
  const initialStatus = await (await page.request.get(`${BASE}api/status`)).json();
  const initialIO = await (await page.request.get(`${BASE}api/live/io-flow`)).json();
  // The actual HTTP feed must bind both responses to the same native source.
  expect(initialStatus.runtime.observation_generation).toMatch(/^[a-f0-9]{32}$/);
  expect(initialIO.observation_generation).toEqual(initialStatus.runtime.observation_generation);
  await page.goto(BASE);
  await mode(page,'beginner').click();
  await expect(page.locator('#mhrn-beginner-flow')).toBeVisible();

  // Inject deterministic *sample events*, not fabricated production data.
  // Drive the same two public event contracts used by the real pollers; take
  // synchronous snapshots so unrelated repeated polls cannot erase a pulse
  // between asynchronous assertions. No network operation or runtime mutation.
  const results = await page.evaluate(() => {
    const epochA = 'a'.repeat(32), epochB = 'b'.repeat(32);
    function core(epoch,tick,spikes,stdp,reward,state='running') {
      window.dispatchEvent(new CustomEvent('mhrn:global-status',{detail:{statusObservedAt:Date.now(),status:{status:state,runtime:{observation_generation:epoch,observation_controller_state:state},system:{tick,spikes_last_tick:spikes,neurons:64,synapses:128},learning:{engine_attached:true,stdp_updates:stdp,reward_updates:reward}}}}));
    }
    function io(epoch,tick,input,output,state='running') {
      window.dispatchEvent(new CustomEvent('mhrn:io-flow',{detail:{source:'live_runtime',observation_generation:epoch,observation_controller_state:state,current_tick:tick,input_count:3,output_count:2,total_input_spikes:input,total_output_spikes:output}}));
    }
    function sample() {
      const values = Object.fromEntries([...document.querySelectorAll('[data-flow-node]')].map(node=>[node.dataset.flowNode,node.querySelector('[data-flow-value]').textContent]));
      const pulses = [...document.querySelectorAll('[data-flow-node][data-live-pulse="true"]')].map(node=>node.dataset.flowNode).sort();
      return {values,pulses,time:document.getElementById('mhrn-beginner-flow-time').textContent,note:document.getElementById('mhrn-beginner-flow-motion-note').textContent};
    }
    core(epochA,10,0,10,20); io(epochA,10,5,7);
    const baseline = sample();
    core(epochA,11,4,11,22); io(epochA,11,8,9);
    const active = sample();
    // Higher restored ticks/counters are not evidence of new activity, even if
    // I/O arrives before the core publication for that generation.
    io(epochB,100,800,900); core(epochB,100,50,1200,2300);
    const restored = sample();
    core(epochB,101,4,1201,2302); io(epochB,101,803,902);
    const resumed = sample();
    document.getElementById('mhrn-beginner-motion').click();
    core(epochB,102,5,1202,2303); io(epochB,102,804,904);
    const disabled = sample();
    document.getElementById('mhrn-beginner-motion').click();
    core(epochB,103,0,1203,2304,'idle'); io(epochB,103,805,905,'idle');
    const idle = sample();
    core(null,104,9,1300,2400); io(null,104,990,991);
    const unknown = sample();
    return {baseline,active,restored,resumed,disabled,idle,unknown};
  });
  expect(results.baseline.values).toEqual({input:'—',neurons:'0',synapses:'128',learning:'—',output:'—'});
  expect(results.baseline.pulses).toEqual([]);
  expect(results.active.values).toEqual({input:'3',neurons:'4',synapses:'128',learning:'3',output:'2'});
  expect(results.active.pulses).toEqual(['input','learning','neurons','output']);
  expect(results.restored.time).toContain('Core tick 100');
  expect(results.restored.values.input).toBe('—');
  expect(results.restored.values.learning).toBe('—');
  expect(results.restored.pulses).toEqual([]);
  expect(results.resumed.pulses).toEqual(['input','learning','neurons','output']);
  expect(results.disabled.pulses).toEqual([]);
  expect(results.idle.pulses).toEqual([]);
  expect(results.unknown.note).toContain('measurement source is not confirmed');
  expect(results.unknown.pulses).toEqual([]);

  await page.emulateMedia({reducedMotion:'reduce'});
  await expect(page.locator('#mhrn-beginner-flow-motion-note')).toContainText('Reduced motion');
  expect(await page.evaluate(()=>{
    const epoch='c'.repeat(32), emit=tick=>window.dispatchEvent(new CustomEvent('mhrn:global-status',{detail:{statusObservedAt:Date.now(),status:{runtime:{observation_generation:epoch,observation_controller_state:'running'},system:{tick,spikes_last_tick:3},learning:{engine_attached:true,stdp_updates:tick,reward_updates:tick}}}}));
    emit(1);emit(2);
    return document.querySelectorAll('[data-flow-node][data-live-pulse="true"]').length;
  })).toBe(0);

  // Exercise actual HTTP polling failure as well as deterministic event replay.
  await page.route('**/api/status', route => route.fulfill({status:503,json:{error:'fixture offline'}}));
  await page.route('**/api/live/io-flow', route => route.fulfill({status:503,json:{error:'fixture offline'}}));
  await expect(page.locator('#mhrn-beginner-flow-time')).toHaveText('Unavailable / no new sample');
  expect(writes).toEqual([]);
});
