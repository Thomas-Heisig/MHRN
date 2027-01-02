import { test, expect } from '@playwright/test';
import { readFile } from 'node:fs/promises';
import { resolve, relative } from 'node:path';

test('cockpit displays real source-bound status fields and rejects unbound samples', async ({page}) => {
  const root = resolve('src/dashboard/static');
  await page.route('http://cockpit.test/**', async route => {
    const path = new URL(route.request().url()).pathname;
    if(path === '/') return route.fulfill({contentType:'text/html',body:'<!doctype html><section data-area-overview="dashboard"></section>'});
    if(path.startsWith('/api/')) return route.fulfill({json:{}});
    const file = resolve(root, `.${path}`);
    if(relative(root,file).startsWith('..')) return route.abort();
    try {return route.fulfill({contentType:'text/javascript',body:await readFile(file)});} catch {return route.abort();}
  });
  await page.goto('http://cockpit.test/');
  await page.evaluate(async () => {
    const {initCockpitOverview} = await import('/frontend/cockpit-overview.js');
    initCockpitOverview(()=>{});
    window.emitRuntime = (state,tick=0,spikes=0,generation='a'.repeat(32)) => {
      const status = {status:'idle',runtime:{observation_controller_state:state,observation_generation:generation},
        system:{tick,neurons:10000,spikes_last_tick:spikes},
        parameters:{'simulation.dt_ms':{value:1,source:'config'}}};
      window.dispatchEvent(new CustomEvent('mhrn:global-status',{detail:{status,mode:{current_mode:'operator'}}}));
    };
    window.emitRuntime('idle');
  });
  await expect(page.locator('#cockpit-runtime-state')).toHaveText('idle');
  await expect(page.locator('#cockpit-tick')).toHaveText('0');
  await expect(page.locator('#cockpit-neurons')).toHaveText('10000');
  await expect(page.locator('#cockpit-spikes')).toHaveText('0');
  await expect(page.locator('#cockpit-dt')).toHaveText('1');
  await expect(page.locator('#cockpit-hz')).toHaveText(/Nicht verf/);
  await expect(page.locator('#cockpit-mode')).toHaveText('operator');
  await expect(page.locator('#cockpit-runtime-freshness')).not.toContainText('unbekannt');
  await page.evaluate(()=>window.emitRuntime('running',1,7));
  await expect(page.locator('#cockpit-chart-caption')).toContainText('2 Samples');
  await page.evaluate(()=>window.emitRuntime('running',2,4,'b'.repeat(32)));
  await expect(page.locator('#cockpit-chart-empty')).toBeVisible();
  await page.evaluate(()=>window.emitRuntime('running',3,5,'b'.repeat(32)));
  await expect(page.locator('#cockpit-chart-caption')).toContainText('2 Samples');
  await page.evaluate(()=>window.emitRuntime(null,4,8,null));
  await expect(page.locator('#cockpit-runtime-state')).toHaveText(/Nicht verf/);
  await expect(page.locator('#cockpit-tick')).toHaveText(/Nicht verf/);
  await expect(page.locator('#cockpit-chart-empty')).toBeVisible();
  await page.evaluate(()=>window.dispatchEvent(new CustomEvent('mhrn:global-status',{detail:{status:null}})));
  await expect(page.locator('#cockpit-runtime-freshness')).toHaveText(/Nicht verf/);
  await page.evaluate(()=>window.dispatchEvent(new CustomEvent('mhrn:global-status',{detail:{status:{runtime:{controller_state:'running',dt_ms:1,ticks_per_second:23.5},system:{tick:12,neurons:4,spikes_last_tick:0}}}})));
  await expect(page.locator('#cockpit-runtime-state')).toHaveText('running');
  await expect(page.locator('#cockpit-hz')).toHaveText('23.5');
  await expect(page.locator('#cockpit-tick')).toHaveText('12');
});
