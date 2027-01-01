import { test, expect } from '@playwright/test';

const BASE='http://127.0.0.1:4174/';
const dialog=page=>page.locator('#mhrn-quick-navigation');
const quick=page=>page.locator('#mhrn-quick-access');
const open=async page=>{await quick(page).click();await expect(dialog(page)).toBeVisible();};
const group=(page,id)=>dialog(page).locator(`[data-quick-group="${id}"]`);
const route=(page,id)=>dialog(page).locator(`[data-quick-route="${id}"]`);
const favorite=(page,id)=>dialog(page).locator(`[data-quick-favorite="${id}"]`);

test('all 77 real routes appear exactly once in seven capability groups; old aliases and search remain accessible',async({page})=>{
  const writes=[];page.on('request',req=>{if(['POST','PUT','PATCH','DELETE'].includes(req.method()))writes.push(req.url());});
  await page.goto(BASE);
  await open(page);
  await expect(page.locator('#quick-nav-search')).toBeFocused();
  const registered=await page.evaluate(()=>window.MHRNWorkspaceArchitecture.navigationEntries.map(e=>e.key).sort());
  expect(registered).toHaveLength(77);
  const actual=await dialog(page).locator('[data-quick-route]').evaluateAll(nodes=>nodes.map(n=>n.dataset.quickRoute).sort());
  expect(actual).toEqual(registered);
  const grouped=[];
  for(const id of ['cockpit','simulation','being','research','review','playground','system']){
    await group(page,id).click();
    const keys=await dialog(page).locator('[data-quick-route]').evaluateAll(nodes=>nodes.map(n=>n.dataset.quickRoute));
    expect(keys.length).toBeGreaterThan(0);grouped.push(...keys);
  }
  expect(grouped.sort()).toEqual(registered);
  expect(grouped.filter(key=>key.startsWith('old/'))).toHaveLength(31);
  await group(page,'all').click();
  await page.locator('#quick-nav-search').fill('science-cellmodel');
  await expect(route(page,'old/science-cellmodel')).toBeVisible();
  await route(page,'old/science-cellmodel').click();
  await expect(page.locator('#mhrn-neuron-model-science')).toBeVisible();
  await expect(page).toHaveURL(/#mhrn\/old\/science-cellmodel$/);
  await page.reload();
  await expect(page.locator('#mhrn-neuron-model-science')).toBeVisible();
  await open(page);await page.locator('#quick-nav-search').fill('no such route example');
  await expect(dialog(page).locator('[data-quick-route]')).toHaveCount(0);
  await page.keyboard.press('Escape');
  await expect(dialog(page)).toBeHidden();await expect(quick(page)).toBeFocused();
  expect(writes).toEqual([]);
});

test('beginner and mobile quick access, keyboard, local favorites and recent, original expert routes',async({page})=>{
  const writes=[];page.on('request',req=>{if(['POST','PUT','PATCH','DELETE'].includes(req.method()))writes.push(req.url());});
  await page.setViewportSize({width:390,height:844});
  await page.addInitScript(()=>{ if(!localStorage.getItem('mhrn-quick-favorites-v1')) localStorage.setItem('mhrn-quick-favorites-v1', JSON.stringify(['missing/route'])); });
  await page.goto(BASE);
  await page.locator('[data-dashboard-view-choice="beginner"]').click();
  await expect(page.locator('#mhrn-beginner-hub')).toBeVisible();
  await open(page);
  await page.locator('#quick-nav-search').fill('PAN');
  await expect(route(page,'playground/pan')).toBeVisible();
  await favorite(page,'playground/pan').click();
  await expect(favorite(page,'playground/pan')).toHaveAttribute('aria-pressed','true');
  await page.locator('#quick-nav-search').clear();await group(page,'favorites').click();
  await expect(dialog(page).locator('[data-quick-route]')).toHaveCount(1);
  await route(page,'playground/pan').focus();await page.keyboard.press('Enter');
  await expect(page).toHaveURL(/#mhrn\/playground\/pan$/);
  await expect(page.locator('#pg-pan-settings')).toBeVisible();
  await page.reload();
  await expect(page.locator('[data-dashboard-view-choice="beginner"]')).toHaveAttribute('aria-pressed','true');
  await open(page);await group(page,'recent').click();
  await expect(route(page,'playground/pan')).toBeVisible();
  await group(page,'favorites').click();await expect(route(page,'playground/pan')).toBeVisible();
  await favorite(page,'playground/pan').click();await expect(dialog(page).locator('[data-quick-route]')).toHaveCount(0);
  expect(await page.evaluate(()=>document.documentElement.scrollWidth <= window.innerWidth+2)).toBe(true);
  const bounds=await dialog(page).boundingBox();expect(bounds.width).toBeLessThanOrEqual(390);
  await page.keyboard.press('Escape');await page.locator('[data-dashboard-view-choice="expert"]').click();
  await expect(page.locator('[data-mhrn-group]')).toHaveCount(7);
  expect(writes).toEqual([]);
});

test('component view reuses observed backend receipts, separates fields, and fails closed on missing/stale sources',async({page})=>{
  const writes=[];page.on('request',req=>{if(['POST','PUT','PATCH','DELETE'].includes(req.method()))writes.push(req.url());});
  await page.goto(BASE);
  await open(page);await dialog(page).locator('[data-quick-page="status"]').click();
  await expect.poll(()=>dialog(page).locator('[data-quick-status-results] table').count()).toBeGreaterThan(0);
  const result=await page.evaluate(()=>{
    const show=detail=>window.dispatchEvent(new CustomEvent('mhrn:global-status',{detail}));
    const section=document.querySelector('[data-quick-status-results]');
    // Synthetic response shapes only test projection; production uses the actual poll event.
    const gate={source:'live_backend', scientific_gate:{overall:'pending',live_runtime:[{key:'runtime',name:'Runtime',live_status:'active',message:'state=idle'}],gate_a:{items:[{gate:'A',id:'A-test',label:'Fixture criterion',live_status:'disabled',maturity:'implemented',status:'pending',source:'fixture'}]},gate_b:{items:[]},gate_c:{items:[]}},release_readiness:{overall:'not_ready'}};
    show({gate,gateObservedAt:Date.now(),integration:{source:'live_backend',items:[{name:'Research',status:'passed',source:'research',message:'registry attached'}]}});
    const valid=section.innerText;
    const cells=[...section.querySelectorAll('tr')].find(row=>row.textContent.includes('Fixture criterion'))?.innerText;
    show({gate,gateObservedAt:Date.now()-40000,integration:null});const stale=section.innerText;
    show({gate:null,gateObservedAt:0,integration:null});const unavailable=section.innerText;
    return {valid,cells,stale,unavailable};
  });
  expect(result.valid).toContain('Runtime');expect(result.valid).toContain('registry attached');
  expect(result.cells).toContain('disabled');expect(result.cells).toContain('pending');expect(result.cells).toContain('implemented');
  expect(result.cells).toContain('Unknown');
  expect(result.stale).toContain('Stale');expect(result.stale).not.toContain('Fixture criterion');
  expect(result.unavailable).toContain('Unknown');expect(result.unavailable).not.toContain('Fixture criterion');
  await page.evaluate(()=>window.dispatchEvent(new CustomEvent('mhrn:global-status',{detail:{integration:null,gateObservedAt:Date.now()-29900,gate:{source:'live_backend',scientific_gate:{overall:'pending',live_runtime:[{key:'runtime',name:'Aged fixture',live_status:'active'}]}}}})));
  await expect(dialog(page).locator('[data-quick-status-results]')).not.toContainText('Aged fixture');
  const evidenceLink=dialog(page).locator('[data-quick-status-focus="evidence-boundary"]');
  await expect(evidenceLink).toBeVisible();
  await evidenceLink.click();
  await expect(page).toHaveURL(/#mhrn\/science\/overview$/);
  expect(writes).toEqual([]);
});


test('quick access inherits normal light/dark and reversible Labor teal preview',async({page})=>{
  const writes=[];page.on('request',req=>{if(['POST','PUT','PATCH','DELETE'].includes(req.method()))writes.push(req.url());});
  await page.goto(BASE);
  await open(page);
  const dark=await dialog(page).evaluate(el=>getComputedStyle(el).backgroundColor);
  await page.keyboard.press('Escape');
  await page.locator('#theme-toggle').click();
  await open(page);
  const light=await dialog(page).evaluate(el=>getComputedStyle(el).backgroundColor);
  expect(light).not.toEqual(dark);
  await page.keyboard.press('Escape');
  await open(page);await group(page,'research').click();await route(page,'science/experiments').click();
  // Delay the actual read-only status request; palette must not depend on it.
  let proceed;
  const waitForRead=new Promise(resolve=>{proceed=resolve;});
  await page.route('**/api/model-lab/status',async route=>{await waitForRead;await route.continue();});
  try {
    await page.locator('[data-lab-mode="model"]').click();
    await page.locator('[data-ml-action="palette"]').click();
    await expect(page.locator('body')).toHaveAttribute('data-lab-palette','teal');
  } finally { proceed(); }
  await open(page);
  const teal=await dialog(page).evaluate(el=>getComputedStyle(el).backgroundColor);
  expect(teal).not.toEqual(light);
  await page.keyboard.press('Escape');
  await page.locator('#model-lab-palette-reset').click();
  await open(page);
  expect(await dialog(page).evaluate(el=>getComputedStyle(el).backgroundColor)).toEqual(light);
  expect(writes).toEqual([]);
});
