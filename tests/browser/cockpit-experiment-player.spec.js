import { test, expect } from "@playwright/test";
import { readFile } from "node:fs/promises";
import { resolve, extname } from "node:path";

const root = resolve("src/dashboard/static");
const origin = "http://experiment-player.test";
const fixture = (id, created_at, data = "DATA/runs_compact.json") => ({
  id, created_at, path: "experiments/" + id,
  manifest: {created_at, experiment_status: "completed", artifacts: {data}}
});
const records = [
  {seed: 11, condition: "control", metrics: {total_spikes: 0, window_spike_counts: [0, 0, 0]}},
  {seed: 12, condition: "treatment", metrics: {total_spikes: 8, window_spike_counts: {
    _projection: "bounded_sequence", head: [0, 1], tail: [2, 3], item_count: 7
  }}}
];
test("actual dashboard route selects latest saved experiment and supports bounded read-only playback", async ({page}) => {
  const writes = [];
  let local = [];
  let active = [fixture("older", "2026-12-01T10:00:00Z"), fixture("newest", "2027-01-02T10:00:00Z")];
  const archive = [{experiment_id: "archived", canonical_path: "experiments/archived",
    manifest: {created_at: "2026-11-02T10:00:00Z", artifacts: {data: "DATA/unsupported.gz"}},
    archived: true, available: true}];
  await page.route("**/*", async route => {
    const req = route.request(), url = new URL(req.url());
    if (req.method() !== "GET") {writes.push(req.url()); return route.abort();}
    if (url.origin !== origin) return route.abort();
    const path = url.pathname;
    if(path === "/api/research/experiments") return route.fulfill({json: {experiments: active}});
    if(path === "/api/research/experiments/archive") return route.fulfill({json: {experiments: archive}});
    if(path === "/api/research/reviews") return route.fulfill({json:{local_data_reviews:{status:"verified",items:local}}});
    if(path.endsWith("/reports/flut/recount.json")) { const content = JSON.stringify({results:[{seed:43601,arm:"hysteresis",delay:1,phases:[{true_credit:20,false_credit:-10,truth_exact:true},{true_credit:8,false_credit:-4,truth_exact:true},{true_credit:12,false_credit:-8,truth_exact:true}]}]}); return route.fulfill({json:{content,size_bytes:Buffer.byteLength(content)}}); }
    if(path.startsWith("/api/research-files/")) {
      const content = JSON.stringify(records);
      return route.fulfill({json: {content, size_bytes: Buffer.byteLength(content)}});
    }
    if(path.startsWith("/api/")) return route.fulfill({json: {}});
    const rel = path === "/" ? "index.html" : path.slice(1);
    const file = resolve(root, rel);
    if (!file.startsWith(root)) return route.abort();
    const mime = {".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json"};
    try {return route.fulfill({body: await readFile(file), contentType: mime[extname(file)] || "application/octet-stream"});}
    catch {return route.fulfill({status: 404, body:"Not found"});}
  });
  await page.addInitScript(() => localStorage.setItem("mhrn-ui-language-v1", "de"));
  await page.goto(origin + "/#mhrn/dashboard/overview");
  const player = page.locator("#cockpit-experiment-player");
  await expect(player).toBeVisible();
  await expect(player.locator("select")).toHaveValue("newest");
  await expect(player.locator("[data-player-frame]")).toContainText("Seed 11");
  await player.locator("[data-player-next]").click();
  await expect(player.locator("[data-player-frame]")).toContainText("Seed 12");
  await expect(player.locator("[data-player-trace] polyline")).toHaveCount(2);
  await expect(player.locator("[data-player-trace-label]")).toContainText("Mittelteil fehlt");
  await player.locator("[data-player-back]").click();
  await player.locator("[data-player-play]").click();
  await expect(player.locator("[data-player-frame]")).toContainText("Seed 12");
  await player.locator("select").selectOption("archived");
  await expect(player.locator("[data-player-controls]")).toBeHidden();
  await expect(player.locator("[data-player-status]")).toContainText("Keine unterstützten");
  active = [...active,fixture("later","2027-01-02T11:00:00Z")];
  await player.getByRole("button", {name: "Liste aktualisieren"}).click();
  await expect(player.locator("select")).toHaveValue("archived");
  await player.getByRole("button", {name: "Zum neuesten Experiment"}).click();
  await expect(player.locator("select")).toHaveValue("later");
  await expect(player.locator("[data-player-frame]")).toContainText("Seed 11");
  local = [{experiment_id:"EXP-LOCAL-FLUT004",registered_at:"2027-01-02T12:00:00Z", candidate_path:"reports/flut/CANDIDATE.json", replay_path:"reports/flut/recount.json", replay_format:"flut004_recount_phases"}];
  await player.getByRole("button", {name: "Liste aktualisieren"}).click();
  await expect(player.locator("select")).toHaveValue("EXP-LOCAL-FLUT004");
  await expect(player.locator("[data-player-frame]")).toContainText("Seed 43601");
  await expect(player.locator("[data-player-trace-label]")).toContainText("true_credit_by_phase");
  // Beginner UI-14: real archived replay, no duplicate panel or hidden playback.
  await page.evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight));
  await page.locator('[data-dashboard-view-choice="beginner"]').click();
  await expect(page.locator('#mhrn-beginner-title')).toBeFocused();
  await expect.poll(() => page.evaluate(() => window.scrollY)).toBe(0);
  await expect(player).toHaveCount(1);
  await expect(player).toBeHidden();
  // Only a genuine, recent runtime receipt may color the beginner summary.
  const receipts = await page.evaluate(() => {
    const status = {status:"running", runtime:{observation_controller_state:"stopped",observation_generation:"a".repeat(32)},system:{tick:4,spikes_last_tick:3,neurons:64,synapses:30}};
    const emit = stamp => window.dispatchEvent(new CustomEvent("mhrn:global-status",{detail:{status,statusObservedAt:stamp,gate:null,gateObservedAt:Date.now()}}));
    const read = () => ({runtime:document.getElementById("mhrn-beginner-status-runtime").textContent,flow:document.getElementById("mhrn-beginner-flow-time").textContent});
    emit(Date.now()-40_000); const stale=read();
    emit(Date.now()); const fresh=read();
    emit(undefined); const missing=read();
    return {stale,fresh,missing};
  });
  expect(receipts.stale.runtime).toBe("Unbekannt");
  expect(receipts.fresh.runtime).toBe("Gestoppt");
  expect(receipts.fresh.flow).toContain("4");
  expect(receipts.missing.runtime).toBe("Unbekannt");
  expect(receipts.missing.flow).not.toContain("4");
  await page.locator('#mhrn-beginner-replay summary').click();
  await expect(page.locator('#mhrn-beginner-replay-mount #cockpit-experiment-player')).toBeVisible();
  await expect(player.locator('select')).toHaveValue('EXP-LOCAL-FLUT004');
  await expect(player.locator('[data-player-trace-label]')).toContainText('true_credit_by_phase');
  await page.locator('[data-mhrn-language="en"]').click();
  await expect(page.locator('#mhrn-beginner-replay summary')).toHaveText('Explore recorded measurements');
  await expect(player.locator('[data-player-refresh]')).toHaveText('Refresh list');
  await expect(player.locator('[data-player-trace-label]')).toContainText('all recorded values');
  await page.locator('[data-dashboard-view-choice="expert"]').click();
  await expect(page.locator('#cockpit-summary #cockpit-experiment-player')).toHaveCount(1);
  await expect(player.locator('select')).toHaveValue('EXP-LOCAL-FLUT004');
  await expect(page.locator('[data-mhrn-group="simulation"]')).toContainText('Simulation & learning');
  await expect(page.locator('[data-mhrn-group="simulation"]')).toContainText('Neurons, dynamics, plasticity');
  await expect(page.locator('[data-mhrn-group="playground"]')).toContainText('Workshop');
  await page.locator('[data-mhrn-language="de"]').click();
  await expect(page.locator('[data-mhrn-group="simulation"]')).toContainText('Neuronen, Dynamik, Plastizität');

  // UI-08: actual applied colors, readable footer type, bounded small-screen chrome.
  for (const theme of ['dark','light']) {
    await page.evaluate(theme => {document.body.dataset.theme=theme;},theme);
    await expect(page.locator('body')).toHaveAttribute('data-theme',theme);
    await page.waitForTimeout(500);
    const result = await page.evaluate(() => {
      const parse = color => {
        const values = color.match(/-?\d*\.?\d+/g)?.map(Number) || [];
        if (color.startsWith('color(srgb')) return [...values.slice(0,3).map(v=>v*255),values[3]??1];
        return [values[0],values[1],values[2],values[3]??1];
      };
      const mix = (top,bottom) => top.slice(0,3).map((v,i)=>v*top[3]+bottom[i]*(1-top[3]));
      const lum = rgb => rgb.map(v=>v/255).map(v=>v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4).reduce((a,v,i)=>a+v*[.2126,.7152,.0722][i],0);
      const ratio = el => {
        const chain=[]; for (let p=el;p;p=p.parentElement) chain.unshift(p);
        let bg=[255,255,255]; for(const p of chain) bg=mix(parse(getComputedStyle(p).backgroundColor),bg);
        const a=lum(mix(parse(getComputedStyle(el).color),bg)),b=lum(bg);
        return (Math.max(a,b)+.05)/(Math.min(a,b)+.05);
      };
      const selectors=['[data-mhrn-group="simulation"] strong','[data-mhrn-group="simulation"] .mhrn-nav-copy span','[data-mhrn-group="playground"] .mhrn-nav-copy span','[data-mhrn-group="cockpit"] strong','#mhrn-cockpit-context [aria-current="page"]','[data-dashboard-view-choice="expert"]','#mhrn-global-status .kpi-tick b','#mhrn-global-status .kpi-tick strong','#cockpit-summary .cockpit-intro-actions button:first-child','#cockpit-summary .cockpit-intro-actions button:nth-child(2)'];
      return {contrasts:Object.fromEntries(selectors.map(s=>[s,ratio(document.querySelector(s))])),font:parseFloat(getComputedStyle(document.querySelector('#mhrn-global-status .kpi-tick strong')).fontSize)};
    });
    for (const [selector,value] of Object.entries(result.contrasts)) expect(value,`${theme}: ${selector}`).toBeGreaterThanOrEqual(4.5);
    expect(result.font).toBeGreaterThanOrEqual(12);
  }
  await page.setViewportSize({width:390,height:844});
  await expect.poll(()=>page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(392);
  await expect.poll(()=>page.evaluate(()=>document.querySelector('#mhrn-global-status').getBoundingClientRect().height)).toBeLessThanOrEqual(844*.4);
  await page.evaluate(()=>document.body.classList.add("accessibility-mode"));
  await expect(page.locator('body')).toHaveClass(/accessibility-mode/);
  const buttonSize = await page.locator('#footer-runtime-stop').evaluate(el=>({width:el.getBoundingClientRect().width,height:el.getBoundingClientRect().height}));
  expect(buttonSize.width).toBeGreaterThanOrEqual(44);
  expect(buttonSize.height).toBeGreaterThanOrEqual(44);
  expect(writes).toEqual([]);
});