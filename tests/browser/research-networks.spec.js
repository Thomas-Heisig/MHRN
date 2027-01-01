import { test, expect } from '@playwright/test';
const BASE='http://127.0.0.1:4174/';
const selector='[data-quick-networks-panel]';
const endpoint='/api/publication/research-networks';

test('actual public register is loaded on demand, private fields absent, no operations or external traffic',async({page,request})=>{
  const writes=[], hits=[], external=[];
  page.on('request',req=>{
    if(req.url().includes(endpoint)) hits.push(req.url());
    if(['POST','PUT','PATCH','DELETE'].includes(req.method())) writes.push(req.url());
    if(!req.url().startsWith(BASE)) external.push(req.url());
  });
  await page.goto(BASE);
  // Existing shell loads CDN libraries; the new tab must add no outbound requests.
  const shellExternal=external.slice();
  expect(hits).toHaveLength(0);
  await page.locator('#mhrn-quick-access').click();
  expect(hits).toHaveLength(0);
  await page.locator('[data-quick-page="networks"]').click();
  const panel=page.locator(selector);
  await expect(panel).toContainText('0.6.0-alpha.10');
  await expect(panel).toContainText('25866616');
  await expect(panel).toContainText('paused');
  await expect(panel).toContainText('Current session: not checked');
  await expect(panel.locator('a[href="https://orcid.org/0009-0002-9589-1872"]')).toHaveCount(2);
  await expect(panel.locator('a[href="https://github.com/Thomas-Heisig/MHRN/pulls"]')).toBeVisible();
  await expect(panel.locator('a[href="https://neurostars.org/u/thomasheisig/summary"]')).toHaveCount(2);
  await expect(panel.locator('a[href="https://doi.org/10.5281/zenodo.25866616"]').first()).toHaveAttribute('rel','noopener noreferrer');
  const data=await (await request.get(BASE+endpoint.slice(1))).json();
  expect(data.read_only).toBe(true);
  expect(data.networks).toHaveLength(24);expect(data.citable_objects).toHaveLength(7);
  expect(JSON.stringify(data)).not.toContain('HF_TOKEN');
  expect(JSON.stringify(data)).not.toContain('account_action_required');
  expect((await request.get(BASE+endpoint.slice(1)+'?path=../../secret')).status()).toBe(404);
  expect(hits).toHaveLength(1);
  await page.locator('[data-quick-page="routes"]').click();
  await page.locator('[data-quick-page="networks"]').click();
  expect(hits).toHaveLength(1);
  await panel.getByRole('button',{name:'Local releases'}).click();
  await expect(page).toHaveURL(/#mhrn\/release\/releases$/);
  expect(writes).toEqual([]);expect(external).toEqual(shellExternal);
});

test('missing registry and unsafe URLs fail closed; on-demand retry and mobile keyboard work in beginner mode',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  let attempts=0;
  await page.route('**'+endpoint,route=>{
    attempts++;
    if(attempts===1)return route.fulfill({status:503,body:'{}'});
    return route.fulfill({json:{source:'research-network-registry.json',read_only:true,registry:{canonical_repository:'https://github.com/Thomas-Heisig/MHRN',updated:'2026-12-30'},networks:[{name:'Unknown service',status:'other',url:'javascript:alert(1)'},{name:'Unowned Git',url:'https://github.com/other/repo'},{name:'Untrusted domain',url:'https://example.com/'}],citable_objects:[]}})
  });
  await page.goto(BASE);
  await page.locator('[data-dashboard-view-choice="beginner"]').click();
  await page.locator('#mhrn-quick-access').click();
  await page.locator('[data-quick-page="networks"]').focus();await page.keyboard.press('Enter');
  const panel=page.locator(selector);
  await expect(panel).toContainText('Registry unavailable; external status unknown.');
  await panel.getByRole('button',{name:'Reload registry'}).click();
  await expect(panel).toContainText('Unknown service');
  await expect(panel.locator('.quick-network-card').filter({hasText:'Unknown service'}).locator('a')).toHaveCount(0);
  await expect(panel.locator('a[href*="example.com"],a[href^="javascript:"],a[href*="github.com/other"]')).toHaveCount(0);
  const bounds=await page.locator('#mhrn-quick-navigation').boundingBox();expect(bounds.width).toBeLessThanOrEqual(390);
  await page.keyboard.press('Escape');
  await expect(page.locator('#mhrn-quick-navigation')).toBeHidden();
  await expect(page.locator('#mhrn-quick-access')).toBeFocused();
  expect(attempts).toBe(2);
});


test('local source receipt is separate from archived registry SHA and expires without additional fetch',async({page})=>{
  await page.goto(BASE);
  await page.locator('#mhrn-quick-access').click();
  await page.locator('[data-quick-page="networks"]').click();
  const panel=page.locator(selector);
  await expect(panel).toContainText('0.6.0-alpha.10');
  const result=await page.evaluate(()=>{
    const source=document.querySelector('.quick-network-source');
    const fresh={source:'live_backend',source_freeze:{current_commit:'a'.repeat(40)}};
    const show=(gate,at)=>window.dispatchEvent(new CustomEvent('mhrn:global-status',{detail:{gate,gateObservedAt:at}}));
    const external=document.querySelector('[data-quick-networks-panel] a[href="https://github.com/Thomas-Heisig/MHRN/pulls"]');
    external.focus();
    show(fresh,Date.now());
    const live=source.innerText, focused=document.activeElement===external;
    show(fresh,Date.now()-40000);
    return {live,focused,stale:source.innerText};
  });
  expect(result.live).toContain('a'.repeat(40));
  expect(result.live).not.toContain('9411537cb83c67419003620b800a8afca039dc2c');
  expect(result.focused).toBe(true);
  expect(result.stale).toContain('No fresh local source receipt');
  expect(result.stale).not.toContain('a'.repeat(40));
});
