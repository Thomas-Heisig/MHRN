import { test, expect } from '@playwright/test';
import { selectRoute } from './routes.js';
import { COCKPIT_LAYOUT } from '../../src/dashboard/static/frontend/cockpit-navigation.js';

const navigationBatches = COCKPIT_LAYOUT.flatMap(group => {
  const all=group.sections.flatMap(section=>section[1]);
  // The research workspace loads substantial document and experiment controls.
  // Fresh page contexts avoid retaining them across unrelated section checks.
  return group.id==='research' ? group.sections.map(([section,keys])=>({name:`${group.id}/${section}`,keys})) : [{name:group.id,keys:all}];
});
for (const batch of navigationBatches) {
test(`visible group ${batch.name} preserves its canonical views and controls`, async ({ page }) => {
  test.setTimeout(240_000);
  const writes=[];page.on('request',req=>{if(['POST','PUT','PATCH','DELETE'].includes(req.method()))writes.push(req.url());});
  await page.goto('http://127.0.0.1:4174/');
  await expect(page.locator('[data-mhrn-group]')).toHaveCount(7);
  const entries = await page.evaluate(() => window.MHRNWorkspaceArchitecture.navigationEntries.map(({key,area,route,owner,action,argument})=>({key,area,route,owner,action,argument})));
  expect(entries.length).toBe(77);expect(new Set(entries.map(e=>e.key)).size).toBe(77);
  expect(entries.filter(entry=>entry.area==='old')).toHaveLength(31);
  expect(entries.filter(entry=>entry.area==='playground')).toHaveLength(8);
  expect(navigationBatches.flatMap(item=>item.keys)).toHaveLength(77);
  expect(new Set(navigationBatches.flatMap(item=>item.keys)).size).toBe(77);
  const scoped=entries.filter(entry=>batch.keys.includes(entry.key));
  expect(scoped).toHaveLength(batch.keys.length);
  for (const entry of scoped) {
    await selectRoute(page, entry.area, entry.route);
    await expect(page.locator(`#tab-${entry.owner}`)).toBeVisible();
    await expect(page.locator(`[data-cockpit-route="${entry.key}"]`)).toHaveAttribute('aria-current','page');
    await expect(page).toHaveURL(new RegExp(`#mhrn/${entry.area}/${entry.route}$`));
    // Every route must expose its actual content target, not merely activate
    // an empty containing tab. The same assertions run in fresh group contexts.
    const root=page.locator(`#tab-${entry.owner}`);
    if (entry.area==='publication') {
      await expect(root.locator(`[data-publication-view="${entry.argument}"]`).first(),entry.key).toBeVisible();
    } else if(entry.route==='overview') {
        const overview=root.locator(`[data-area-overview="${entry.area}"]`);
        await expect(overview).toBeVisible();
        if (entry.area==='old'||entry.area==='playground') await expect(overview.locator('[data-route-card]')).toHaveCount(entry.area==='old'?30:7);
      } else if (['focus','focusOnly'].includes(entry.action)) {
        for (const selector of entry.argument.split(',')) {
          await expect(root.locator(selector).first(), entry.key+' '+selector).toBeVisible();
        }
      } else if (['overview','research','embodiment'].includes(entry.action)) {
        const embedded={connections:'.connection-manager',pipeline:'.embodiment-loop',clock:'.runtime-clock-panel'};
        const target=entry.action==='embodiment'&&embedded[entry.argument] || `.${entry.action}-subpanel[data-subpanel="${entry.argument}"]`;
        await expect(root.locator(target).first(),entry.key).toBeVisible();
        const control={connections:'#connection-graph',pipeline:'#pipe-encoder',clock:'#runtime-clock-target'}[entry.argument];
        if (entry.action==='embodiment'&&control) await expect(root.locator(control),entry.key).toBeVisible();
      } else if(entry.action==='view') {
        await expect(root.locator(`[data-network-view="${entry.argument}"]:visible`).first(),entry.key).toBeVisible();
      } else if(entry.action==='generated') {
        await expect(root.locator(`[data-generated-panel="${entry.argument}"]`),entry.key).toBeVisible();
      } else if(entry.action==='release') {
        await expect(root.locator(`[data-release-view="${entry.argument}"]`),entry.key).toBeVisible();
      } else if(entry.key==='settings/parameters') {
        await expect(root.locator('#parameter-inspector-card'),entry.key).toBeVisible();
      } else {
        throw new Error(`Missing target assertion for ${entry.key}`);
      }
  }
  expect(writes).toEqual([]);
});
}

test('direct route reload and browser history use the same canonical navigation', async ({page}) => {
  await page.goto('http://127.0.0.1:4174/#mhrn/old/wesen-anatomy');
  await expect(page.locator('body')).toHaveAttribute('data-current-route','wesen-anatomy');
  await page.reload();
  await expect(page.locator('body')).toHaveAttribute('data-current-route','wesen-anatomy');
  await selectRoute(page,'review','method');
  await page.goBack();
  await expect(page.locator('body')).toHaveAttribute('data-current-area','review');
  await expect(page.locator('body')).toHaveAttribute('data-current-route','overview');
  await page.goBack();
  await expect(page.locator('body')).toHaveAttribute('data-current-route','wesen-anatomy');
});

test('narrow shell, searchable old route, real registry and no implicit writes', async ({ page }) => {
  const writes=[];page.on('request',req=>{if(['POST','PUT','PATCH','DELETE'].includes(req.method()))writes.push(req.url());});
  await page.setViewportSize({width:390,height:844});
  await page.goto('http://127.0.0.1:4174/');
  await expect(page.locator('#cockpit-summary')).toBeVisible();
  await expect(page.locator('#mhrn-menu-toggle')).toBeVisible();
  await page.locator('#mhrn-menu-toggle').click();
  await expect(page.locator('[data-mhrn-group="being"]')).toBeVisible();
  await page.locator('[data-mhrn-group="being"]').click();
  await expect(page.locator('#mhrn-menu-toggle')).toHaveAttribute('aria-expanded','false');
  await page.locator('#mhrn-cockpit-search').click();
  await page.locator('[data-experience-search]').fill('science-cellmodel');
  await expect(page.locator('[data-command-id="route:old/science-cellmodel"]')).toBeVisible();
  await page.locator('[data-command-id="route:old/science-cellmodel"]').click();
  await expect(page.locator('#mhrn-neuron-model-science')).toBeVisible();
  await selectRoute(page,'science','overview');
  const catalog=await page.request.get('http://127.0.0.1:4174/api/experiment/workflow/catalog');
  expect(catalog.ok()).toBe(true);const {questions}=await catalog.json();
  await expect(page.locator('#cockpit-rq-results')).toContainText(`${questions.length} von ${questions.length}`);
  await expect(page.locator('#cockpit-rq-rows tr').first()).toBeVisible();
  const count = await page.locator('#cockpit-rq-results').textContent();expect(count).not.toContain('Nicht verfügbar');
  await page.locator('#mhrn-cockpit-search').click();
  await page.locator('[data-experience-search]').fill(questions[0].id);
  await page.locator(`[data-command-id="question:${questions[0].id}"]`).click();
  await expect(page.locator('#cockpit-rq-query')).toHaveValue(questions[0].id);
  const philosophical=await page.request.get('http://127.0.0.1:4174/api/research-files/registry/philosophical_questions_claims.yaml');
  expect(philosophical.ok()).toBe(true);expect(await philosophical.text()).toContain('RQ-PHIL-009');
  await expect(page.locator('[data-review-file="registry/philosophical_questions_claims.yaml"]')).toBeVisible();
  expect(await page.evaluate(()=>document.documentElement.scrollWidth <= window.innerWidth+2)).toBe(true);
  expect(writes).toEqual([]);
});


test('functional lab discovery and actual Izhikevich, PAN and open/closed loop controls', async ({page}) => {
  test.setTimeout(60_000);
  const writes=[];
  page.on('request',req=>{if(['POST','PUT','PATCH','DELETE'].includes(req.method()))writes.push(req.url());});
  await page.goto('http://127.0.0.1:4174/');
  await page.locator('[data-mhrn-language="de"]').click();
  await expect(page.locator('[data-mhrn-group="playground"]')).toContainText('Werkstatt');
  await selectRoute(page,'old','overview');
  await expect(page.locator('#tab-old .workspace-header')).toContainText('Ansichten & Werkzeuge');
  await expect(page.locator('[data-area-overview="old"] [data-route-card]')).toHaveCount(30);
  for (const [needle,key] of [['Izhikevich','playground/builder'],['Open Loop','playground/pan'],['Feedback','old/wesen-pipeline']]) {
    await page.locator('#mhrn-cockpit-search').click();
    await page.locator('[data-experience-search]').fill(needle);
    await expect(page.locator(`[data-command-id="route:${key}"]`)).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(page.locator('#experience-command-palette')).toBeHidden();
  }
  await selectRoute(page,'playground','builder');
  await expect(page.locator('#pg-user-preset-select option[value="izhikevich_reference"]')).toHaveCount(1);
  // Capture the actual export Blob before the browser chooses a download path.
  // The dedicated export/import browser test still covers real file download.
  await page.evaluate(()=>{
    const original=URL.createObjectURL.bind(URL);
    const anchorClick=HTMLAnchorElement.prototype.click;
    // This test checks the actual configuration payload, not the operating
    // system's download destination. The separate real download test is unchanged.
    HTMLAnchorElement.prototype.click=function(){
      if(this.download==='playground-config.json' && this.href.startsWith('blob:')) return;
      return anchorClick.call(this);
    };
    window.__mhrnTestExport=[];
    URL.createObjectURL=blob=>{
      if(blob instanceof Blob && blob.type.includes('json')) blob.text().then(text=>window.__mhrnTestExport.push(text));
      return original(blob);
    };
  });
  const exportSettings=async()=>{
    const previous=await page.evaluate(()=>window.__mhrnTestExport.length);
    await page.locator('#pg-workspace-export').click();
    await expect.poll(()=>page.evaluate(()=>window.__mhrnTestExport.length)).toBe(previous+1);
    const data=await page.evaluate(()=>JSON.parse(window.__mhrnTestExport.at(-1)));
    expect(data.schema).toBe('mhrn-playground-config-v1');
    return data.settings;
  };
  await page.locator('#pg-user-preset-select').selectOption('izhikevich_reference');
  await expect(page.locator('#pg-neuron-model')).toHaveValue('izhikevich_rs');
  expect((await exportSettings()).neuron_model).toBe('izhikevich_rs');
  await expect(page.locator('#pg-neuron-model option[value="izhikevich_fs"]')).toHaveCount(1);
  await page.locator('#pg-user-preset-select').selectOption('open_loop_baseline');
  await expect(page.locator('#pg-action-loop-enabled')).not.toBeChecked();
  await expect(page.locator('#pg-reward-enabled')).not.toBeChecked();
  await expect(page.locator('#pg-target-encoding')).toHaveValue('none');
  expect(await exportSettings()).toMatchObject({action_loop_enabled:false,reward_signal_enabled:false,target_encoding:'none'});
  await page.locator('#pg-user-preset-select').selectOption('minimal_closed_loop');
  await expect(page.locator('#pg-action-loop-enabled')).toBeChecked();
  await expect(page.locator('#pg-reward-enabled')).toBeChecked();
  expect(await exportSettings()).toMatchObject({action_loop_enabled:true,reward_signal_enabled:true});
  // PAN feedback is independently configurable; do not confuse it with the action loop preset.
  await selectRoute(page,'playground','pan');
  for (const id of ['pg-pan-enabled','pg-pan-closed-loop','pg-pan-feedback-gain','pg-pan-feedback-delay','pg-pan-feedback-source','pg-pan-feedback-target','pg-pan-feedback-nonlinearity','pg-pan-feedback-threshold','pg-pan-feedback-saturation']) {
    await expect(page.locator(`#${id}`)).toBeVisible();
  }
  await page.locator('#pg-pan-closed-loop').uncheck();
  await expect(page.locator('#pg-pan-closed-loop')).not.toBeChecked();
  await selectRoute(page,'playground','builder');
  expect((await exportSettings()).pan_closed_loop).toBe(false);
  await selectRoute(page,'playground','pan');
  await page.locator('#pg-pan-closed-loop').check();
  await expect(page.locator('#pg-pan-closed-loop')).toBeChecked();
  await selectRoute(page,'playground','cuda');
  await expect(page.locator('#pg-cuda-builder-parity')).toBeVisible();
  await selectRoute(page,'playground','pan-live');
  await expect(page.locator('#pg-live-open')).toBeVisible();
  await expect(page.locator('#pg-run')).toBeEnabled();
  await selectRoute(page,'playground','run');
  await expect(page.locator('#pg-result-summary')).toContainText('Noch kein Lauf');
  expect(writes).toEqual([]);
});


test('gate distinguishes passed science and CI from blocked global release readiness', async ({page}) => {
  const actual = await page.request.get('http://127.0.0.1:4174/api/gate/status');
  expect(actual.ok()).toBe(true);
  const data=await actual.json();
  const isolated={...data,overall:'passed',scientific_gate:{...data.scientific_gate,overall:'passed'},ci_status:{...data.ci_status,status:'passed'},release_readiness:{...data.release_readiness,ready:false,overall:'not_ready',blockers:['Global runtime/package deployment scope is not verified']}};
  await page.route('**/api/gate/status',route=>route.fulfill({json:isolated}));
  await page.goto('http://127.0.0.1:4174/');
  await selectRoute(page,'release','gate');
  await page.locator('#gate-refresh').click();
  await expect(page.locator('#gate-scientific')).toHaveText('passed');
  await expect(page.locator('#gate-ci')).toHaveText('passed');
  await expect(page.locator('#gate-overall')).toHaveText('not_ready');
  await expect(page.locator('#gate-release-blockers')).toContainText('Global runtime/package deployment scope is not verified');
});


test('existing Embodiment controls and self-model remain reachable via direct historic links and back', async ({page}) => {
  const writes=[];page.on('request',req=>{if(['POST','PUT','PATCH','DELETE'].includes(req.method()))writes.push(req.url());});
  await page.goto('http://127.0.0.1:4174/#mhrn/old/wesen-self');
  await expect(page.locator('#wesen-self-svg')).toBeVisible();
  await expect(page.locator('#wesen-self-metrics')).toBeVisible();
  await selectRoute(page,'old','wesen-connections');
  await expect(page.locator('#connection-graph')).toBeVisible();
  await selectRoute(page,'old','wesen-pipeline');
  await expect(page.locator('#pipe-encoder')).toBeVisible();
  await expect(page.locator('#pipe-decoder')).toBeVisible();
  await selectRoute(page,'old','wesen-clock');
  await expect(page.locator('#runtime-clock-target')).toBeVisible();
  await page.goBack();
  await expect(page.locator('#pipe-encoder')).toBeVisible();
  await page.goBack();
  await expect(page.locator('#connection-graph')).toBeVisible();
  await page.goBack();
  await expect(page.locator('#wesen-self-svg')).toBeVisible();
  await expect(page.locator('#wesen-self-svg')).toHaveCount(1);
  expect(writes).toEqual([]);
});


test('Observatory and registered Experiment workflow retain visible content when alternating and using Back', async ({page}) => {
  const writes=[];page.on('request',req=>{if(['POST','PUT','PATCH','DELETE'].includes(req.method()))writes.push(req.url());});
  await page.goto('http://127.0.0.1:4174/#mhrn/science/observatory');
  await expect(page.locator('#mhrn-scientific-metrics')).toBeVisible();
  await selectRoute(page,'science','experiments');
  await expect(page.locator('#mhrn-experiment-lab')).toBeVisible();
  await expect(page.locator('#mhrn-scientific-metrics')).toBeHidden();
  await page.goBack();
  await expect(page.locator('#mhrn-scientific-metrics')).toBeVisible();
  await expect(page.locator('#mhrn-experiment-lab')).toBeHidden();
  expect(writes).toEqual([]);
});
