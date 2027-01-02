import { test, expect } from '@playwright/test';
import { readFile } from 'node:fs/promises';
import { resolve, relative } from 'node:path';

test('actual footer presents local verified receipt separately from independent CI and handles stale or offline', async ({page}) => {
  const root = resolve('src/dashboard/static');
  await page.route('http://footer.test/**', async route => {
    const path = new URL(route.request().url()).pathname;
    if (path === '/') {
      const html = await readFile(resolve(root, 'index.html'), 'utf8');
      const footer = html.match(/<footer class="mhrn-footer" id="mhrn-global-status">[\s\S]*?<\/footer>/)[0];
      return route.fulfill({contentType:'text/html',body:`<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1"><link rel="stylesheet" href="/styles.css">${footer}`});
    }
    const file = resolve(root, `.${path}`);
    if (relative(root,file).startsWith('..')) return route.abort();
    try {return route.fulfill({contentType:file.endsWith('.css')?'text/css':'text/javascript',body:await readFile(file)});} catch {return route.abort();}
  });
  await page.setViewportSize({width:390,height:844});
  await page.goto('http://footer.test/');
  await page.evaluate(async () => {
    const {renderVerificationFooter} = await import('/frontend/components/status-bar.js');
    const items = (n,pass) => Array.from({length:n},(_,i)=>({status:i<pass?'passed':'pending'}));
    const gate = {scientific_gate:{overall:'pending',gate_a:{items:items(22,8)},gate_b:{items:items(24,24)},gate_c:{items:items(17,17)}},source_freeze:{tested_commit:'a'.repeat(40),current_commit:'b'.repeat(40),current_tree_digest:'c'.repeat(64),expected_tree_digest:'c'.repeat(64)},ci_status:{status:'unknown',source:'not_reported'},release_readiness:{ready:false,blockers:['CI unknown']},local_verification:{classification:'local_source_bound_qa_not_ci_or_release',status:'local_verified',current_tree_matches:true,passed:3035,skipped:75,required_nodes_passed:110,required_nodes_total:110,local_gate_a_criteria_passed:22,local_gate_a_criteria_total:22,tested_commit:'a'.repeat(40)}};
    const bar=document.getElementById('mhrn-global-status');window.footerTest={renderVerificationFooter,gate,bar};
    renderVerificationFooter(bar,gate,Date.now());
  });
  await expect(page.locator('[data-gs="local"]')).toHaveText('3.035 bestanden');
  await expect(page.locator('[data-gs="local"]')).toHaveAttribute('data-state','ok');
  await expect(page.locator('[data-gs="ci"]')).toHaveText('offen');
  await expect(page.locator('[data-gs="gate"]')).toHaveText('A 8/22 · B 24/24 · C 17/17');
  await expect(page.locator('[data-gs="release"]')).toHaveText('offen');
  await expect(page.locator('[data-gs-wrap="local"]')).toHaveAttribute('title',/lokale A-Kriterien 22\/22/);
  expect(await page.locator('#mhrn-global-status').evaluate(el=>el.scrollWidth <= el.clientWidth+1)).toBe(true);
  await page.evaluate(() => {const {renderVerificationFooter,gate,bar}=window.footerTest;gate.local_verification.status='stale';gate.local_verification.current_tree_matches=false;renderVerificationFooter(bar,gate,Date.now());});
  await expect(page.locator('[data-gs="local"]')).toHaveText('veraltet');
  await page.evaluate(() => {const {renderVerificationFooter,bar}=window.footerTest;renderVerificationFooter(bar,null,0,'offline');});
  await expect(page.locator('[data-gs="local"]')).toHaveText('kein Beleg');
  await expect(page.locator('[data-gs="release"]')).toHaveText('unbekannt');
});

test('runtime advances during hung gate read; HTTP failure, timeout and recovery use independent gate age', async ({page}) => {
  const root=resolve('src/dashboard/static');
  let gateMode='success', tick=0, gateCalls=0, releaseHang;
  const items=(n,pass)=>Array.from({length:n},(_,i)=>({status:i<pass?'passed':'pending'}));
  const gate={scientific_gate:{overall:'pending',gate_a:{items:items(22,8)},gate_b:{items:items(24,24)},gate_c:{items:items(17,17)}},
    source_freeze:{tested_commit:'a'.repeat(40),current_commit:'b'.repeat(40),current_tree_digest:'c'.repeat(64),expected_tree_digest:'c'.repeat(64)},
    ci_status:{status:'unknown',source:'not_reported'},release_readiness:{ready:false,blockers:['CI unknown']},
    local_verification:{classification:'local_source_bound_qa_not_ci_or_release',status:'local_verified',current_tree_matches:true,passed:3037,skipped:75,required_nodes_passed:110,required_nodes_total:110,local_gate_a_criteria_passed:22,local_gate_a_criteria_total:22,tested_commit:'a'.repeat(40)}};
  await page.route('http://footer.test/**',async route=>{
    const path=new URL(route.request().url()).pathname;
    if(path==='/'){
      const html=await readFile(resolve(root,'index.html'),'utf8');
      const footer=html.match(/<footer class="mhrn-footer" id="mhrn-global-status">[\s\S]*?<\/footer>/)[0];
      return route.fulfill({contentType:'text/html',body:`<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1"><link rel="stylesheet" href="/styles.css">${footer}`});
    }
    if(path==='/api/status') return route.fulfill({json:{status:'idle',system:{tick:++tick}}});
    if(path==='/api/experiment/mode') return route.fulfill({json:{current_mode:'operator'}});
    if(path==='/api/integration/status') return route.fulfill({json:{}});
    if(path==='/api/gate/status'){
      gateCalls++;
      if(gateMode==='failure') return route.fulfill({status:503,json:{error:'gate unavailable'}});
      if(gateMode==='hang'){
        await new Promise(resolve=>{releaseHang=resolve;});
        try{await route.abort();}catch{};return;
      }
      return route.fulfill({json:gate});
    }
    const file=resolve(root,`.${path}`);
    if(relative(root,file).startsWith('..')) return route.abort();
    try{return route.fulfill({contentType:file.endsWith('.css')?'text/css':'text/javascript',body:await readFile(file)});}catch{return route.abort();}
  });
  await page.setViewportSize({width:390,height:844});await page.goto('http://footer.test/');
  await page.evaluate(async()=>{
    const now=Date.now.bind(Date);window.offset=0;Date.now=()=>now()+window.offset;
    const {refreshStatusBar}=await import('/frontend/components/status-bar.js');
    window.refreshStatusBar=refreshStatusBar;window.events=[];
    window.addEventListener('mhrn:global-status',e=>window.events.push(e.detail));
    await refreshStatusBar();
  });
  const local=page.locator('[data-gs="local"]'),gateAge=page.locator('[data-gs="gate-age"]'),runtime=page.locator('#footer-runtime-tick');
  await expect(local).toHaveText('3.037 bestanden');await expect(gateAge).toHaveText(/^\d+s$/);
  await expect(page.locator('[data-gs="ci"]')).toHaveText('offen');
  const firstObserved=await page.evaluate(()=>window.events.filter(e=>e.gateObservedAt>0).at(-1).gateObservedAt);
  expect(gateCalls).toBe(1);
  gateMode='failure';
  await page.evaluate(async()=>{window.offset+=16000;await window.refreshStatusBar();});
  await expect(local).toHaveText('kein Beleg');
  await expect(page.locator('[data-gs="gate"]')).toHaveText('nicht verfügbar');
  await expect(gateAge).toHaveText('nicht verfügbar');
  await expect(page.locator('[data-gs="ci"]')).toHaveText('nicht verfügbar');
  await expect(page.locator('[data-gs="release"]')).toHaveText('unbekannt');
  expect(gateCalls).toBe(2);
  // A fresh runtime response must not make an unavailable gate look fresh.
  gateMode='hang';
  await page.evaluate(async()=>{window.offset+=16000;await window.refreshStatusBar();});
  await expect.poll(()=>gateCalls).toBe(3);
  const oldTick=Number(await runtime.innerText());
  await page.evaluate(async()=>await window.refreshStatusBar());
  await expect.poll(async()=>Number(await runtime.innerText())).toBeGreaterThan(oldTick);
  expect(gateCalls).toBe(3);
  await expect(page.locator('[data-gs="age"]')).toHaveText(/^\d+s$/);
  await expect(gateAge).toHaveText('nicht verfügbar');
  await expect(page.locator('[data-gs-wrap="gate"]')).toHaveAttribute('title',/Zeitlimit/,{timeout:11000});
  expect(await page.evaluate(()=>window.events.at(-1).gateObservedAt)).toBe(0);
  releaseHang();
  gateMode='success';
  await page.evaluate(async()=>{window.offset+=16000;await window.refreshStatusBar();});
  await expect(local).toHaveText('3.037 bestanden');await expect(gateAge).toHaveText(/^\d+s$/);
  expect(await page.evaluate(()=>window.events.at(-1).gateObservedAt)).toBeGreaterThan(firstObserved);
  expect(gateCalls).toBe(4);
  await expect(page.locator('[data-gs="ci"]')).toHaveText('offen');
  await expect(page.locator('[data-gs="release"]')).toHaveText('offen');
  expect(await page.locator('#mhrn-global-status').evaluate(el=>el.scrollWidth<=el.clientWidth+1)).toBe(true);
});
