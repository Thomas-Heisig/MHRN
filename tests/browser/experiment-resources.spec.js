import { test, expect } from '@playwright/test';
import { readFile } from 'node:fs/promises';
import { resolve, relative } from 'node:path';

test('resource observer displays measured zeros and unknowns, with no hidden poll', async ({page}) => {
  const staticRoot=resolve('src/dashboard/static');let reads=0;
  await page.route('http://resource-fixture.test/**',async route=>{
    const path=new URL(route.request().url()).pathname;
    if(path==='/')return route.fulfill({contentType:'text/html',body:'<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1"><section id="fixture"><div id="form"></div></section>'});
    if(path==='/api/experiment/resources'){
      reads++;
      return route.fulfill({json:{status:'sampling',active:{experiment_id:'EXP-FIXTURE',status:'sampling',elapsed_seconds:2,sample_count:2,latest:{host_cpu_percent:0,host_ram_used_bytes:1073741824,host_ram_total_bytes:2147483648,host_ram_available_bytes:1073741824,dashboard_tree_rss_bytes:null,captured_at:'fixture'},peak:{host_cpu_percent:2,host_ram_used_bytes:1073741824},gpu:{status:'unavailable',devices:null}}}});
    }
    const file=resolve(staticRoot,`.${path}`);if(relative(staticRoot,file).startsWith('..'))return route.abort();
    try{await route.fulfill({contentType:'text/javascript',body:await readFile(file)});}catch{return route.abort();}
  });
  await page.setViewportSize({width:390,height:844});
  await page.goto('http://resource-fixture.test/');
  await page.evaluate(async()=>{
    const module=await import('/frontend/modules/experiment-resources.js');
    module.mountExperimentResources(document.getElementById('form'));
    window.fixtureRender=module.renderResourceObservation;
  });
  await expect(page.locator('#workflow-resource-status')).toContainText('EXP-FIXTURE');
  await expect(page.locator('#workflow-resource-cpu')).toHaveText('0 %');
  await expect(page.locator('#workflow-resource-ram')).toHaveText('1 GiB / 2 GiB');
  await expect(page.locator('#workflow-resource-rss')).toHaveText('Nicht erfasst');
  await expect(page.locator('#workflow-resource-ticks')).toHaveText('Nicht erfasst');
  await expect(page.locator('#workflow-resource-gpu')).toContainText('nicht erfasst');
  await page.locator('#workflow-resource-enabled').uncheck();
  expect(await page.evaluate(async()=> (await import('/frontend/modules/experiment-resources.js')).resourceMonitoringEnabled())).toBe(false);
  expect(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.locator('#fixture').evaluate(el=>el.hidden=true);
  const previous=reads;
  await page.waitForTimeout(2300);
  expect(reads).toBe(previous);
  await page.locator('#fixture').evaluate(el=>el.hidden=false);
  await page.evaluate(()=>window.fixtureRender({experiment_id:'EXP-FINAL',status:'completed_sampling',latest:{host_cpu_percent:0},workload:{observed_ticks:0,observed_ticks_per_wall_second:0,neuron_tick_updates:null,synapse_operations:0},gpu:{devices:[{physical_index:'0',name:'Fixture',utilization_percent:0,vram_used_bytes:0,vram_total_bytes:1073741824}],sampled_vram_peak_bytes:{'0':0}}}));
  await expect(page.locator('#workflow-resource-ticks')).toHaveText('0');
  await expect(page.locator('#workflow-resource-rate')).toHaveText('0 /s');
  await expect(page.locator('#workflow-resource-neuron-ops')).toHaveText('Nicht erfasst');
  await expect(page.locator('#workflow-resource-synapse-ops')).toHaveText('0');
  await expect(page.locator('#workflow-resource-gpu')).toContainText('VRAM 0 GiB / 1 GiB');
});
