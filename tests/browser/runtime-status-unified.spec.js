import { test, expect } from '@playwright/test';
import { readFile } from 'node:fs/promises';
import { resolve, relative } from 'node:path';

test('runtime overview/header/footer share one receipt and update on route/command; old responses cannot win', async ({page}) => {
  const root=resolve('src/dashboard/static');
  let status='stopped', tick=439, calls=0, hold=false, releaseOld, fail=false;
  await page.route('http://runtime.test/**',async route=>{
    const path=new URL(route.request().url()).pathname;
    if(path==='/') return route.fulfill({contentType:'text/html',body:`<!doctype html><section data-area-overview="dashboard"></section><div id="mhrn-global-status"><strong id="system-status">idle</strong><strong id="footer-runtime-tick">0</strong><span data-gs="age"></span></div><strong id="overview-header-status">idle</strong><strong id="overview-header-tick">0</strong>`});
    if(path==='/api/status'){
      calls++;
      const snapshot={status:'running',runtime:{observation_controller_state:status,observation_generation:'a'.repeat(32)},system:{tick,neurons:10000,spikes_last_tick:0}};
      if(hold){hold=false;await new Promise(r=>releaseOld=r);}
      return route.fulfill(fail?{status:503,json:{error:'offline'}}:{json:snapshot});
    }
    if(path.startsWith('/api/')) return route.fulfill({json:{}});
    const file=resolve(root,`.${path}`);if(relative(root,file).startsWith('..'))return route.abort();
    try{return route.fulfill({contentType:'text/javascript',body:await readFile(file)});}catch{return route.abort();}
  });
  await page.goto('http://runtime.test/');
  await page.evaluate(async()=>{
    const runtime=await import('/runtime-status.js'); window.runtime=runtime;
    const bar=await import('/frontend/components/status-bar.js');window.bar=bar;
    const {initCockpitOverview}=await import('/frontend/cockpit-overview.js');initCockpitOverview(()=>{});
    bar.initStatusBar();
    await Promise.all([runtime.fetchSharedRuntimeStatus(),runtime.fetchSharedRuntimeStatus()]);
  });
  for(const id of ['system-status','overview-header-status','cockpit-runtime-state']) await expect(page.locator('#'+id)).toHaveText('stopped');
  for(const id of ['footer-runtime-tick','overview-header-tick','cockpit-tick']) await expect(page.locator('#'+id)).toHaveText('439');
  expect(calls).toBe(1);
  // A stale pre-command read completes after successful stop. It must not be presented.
  hold=true;status='running';tick=440;
  await page.evaluate(()=>{window.runtime.fetchSharedRuntimeStatus(0);});
  await expect.poll(()=>Boolean(releaseOld)).toBe(true);
  status='stopped';tick=450;
  await page.evaluate(()=>{window.runtime.refreshRuntimeAfterCommand();});
  await expect(page.locator('#overview-header-status')).toHaveText('unknown');
  releaseOld();
  for(const id of ['system-status','overview-header-status','cockpit-runtime-state']) await expect(page.locator('#'+id)).toHaveText('stopped');
  for(const id of ['footer-runtime-tick','overview-header-tick','cockpit-tick']) await expect(page.locator('#'+id)).toHaveText('450');
  status='running';tick=451;
  await page.evaluate(()=>window.dispatchEvent(new CustomEvent('mhrn:route',{detail:{area:'science'}})));
  await expect(page.locator('#overview-header-tick')).toHaveText('451');
  await expect(page.locator('#footer-runtime-tick')).toHaveText('451');
  await expect(page.locator('#cockpit-tick')).toHaveText('451');
  await expect(page.locator('#overview-header-status')).toHaveAttribute('title',/\/api\/status - received/);
  await page.evaluate(()=>{const receipt=window.runtime.currentRuntimeReceipt();window.bar.renderRuntimeStatus(receipt,receipt.observedAt+31000);});
  await expect(page.locator('#overview-header-status')).toHaveText('stale');
  await expect(page.locator('#system-status')).toHaveText('stale');
  await expect(page.locator('#footer-runtime-tick')).toHaveText('unknown');
  fail=true;
  await page.evaluate(()=>window.runtime.fetchSharedRuntimeStatus(0));
  await expect(page.locator('#overview-header-status')).toHaveText('unknown');
  await expect(page.locator('#system-status')).toHaveText('unknown');
  await expect(page.locator('#cockpit-runtime-state')).toHaveText(/Nicht verf/);
});


test('gate controller probe remains separately timestamped and stale data is not live', async({page})=>{
  const root=resolve('src/dashboard/static');
  await page.route('http://gateprobe.test/**',async route=>{
    const location=new URL(route.request().url()).pathname;
    if(location==='/') return route.fulfill({contentType:'text/html',body:'<!doctype html><div id="gate-live-list"></div>'});
    if(location.startsWith('/api/')) return route.fulfill({json:{}});
    const file=resolve(root,'.'+location);
    if(relative(root,file).startsWith('..')) return route.abort();
    try{return route.fulfill({contentType:'text/javascript',body:await readFile(file)});}catch{return route.abort();}
  });
  await page.goto('http://gateprobe.test/');
  await page.evaluate(async()=>{
    const gate=await import('/gate-board.js');
    window.fixtureGate=gate;
    window.fixtureProbe={live_runtime:[{live_status:'passed',name:'Runtime',message:'state=stopped, tick=450'}]};
    gate.renderGateBoard({gate:window.fixtureProbe,gate_observed_at:Date.now()});
  });
  await expect(page.locator('#gate-live-list')).toContainText('Separater Controller-Abruf');
  await expect(page.locator('#gate-live-list')).toContainText('tick=450');
  await page.evaluate(()=>window.fixtureGate.renderGateBoard({gate:window.fixtureProbe,gate_observed_at:Date.now()-40000}));
  await expect(page.locator('#gate-live-list')).toContainText('veraltet');
  await expect(page.locator('#gate-live-list')).not.toContainText('tick=450');
});
