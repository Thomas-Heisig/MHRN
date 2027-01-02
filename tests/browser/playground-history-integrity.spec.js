import { test, expect } from "@playwright/test";
import { readFile } from "node:fs/promises";
import path from "node:path";

// All requests are intercepted. No actual MHRN server, native ticks, GPU,
// persistent files, or canonical research artifacts are used in these tests.
const origin = "http://mhrn-playground-fixture.invalid";
const metaName = '<img src="fixture-missing" onerror="window.fixtureInjected=true">';
const staticRoot = path.resolve("src/dashboard/static");

async function fixture(page, { cap = false } = {}) {
  const calls = [];
  let tick = 0;
  let sandboxCalls = 0;
  let jobRoute = null;
  const options = (...names) => names.map(name => ({ name, label: name, available: true, executable: true }));
  await page.route(origin + "/**", async route => {
    const req = route.request(), url = new URL(req.url()), pathname = url.pathname;
    const json = (body,status=200) => route.fulfill({ status, contentType:"application/json", body:JSON.stringify(body) });
    if(pathname==="/")return route.fulfill({contentType:"text/html",body:`<!doctype html><html><body><main id="tab-playground"><header>Labor fixture</header></main><script type="module">import {initPlayground} from "/frontend/modules/playground.js"; window.MHRNWorkspaceArchitecture={selectRoute(){}}; await initPlayground();window.fixtureReady=true;</script></body></html>`});
    if(pathname.startsWith("/frontend/")) {
      const file=path.resolve(staticRoot,"."+pathname);
      if(!file.startsWith(staticRoot+path.sep))return route.abort();
      try{return route.fulfill({contentType:"application/javascript",body:await readFile(file,"utf8")});}catch{return route.abort();}
    }
    if(req.method()==="POST")calls.push({path:pathname,body:req.postDataJSON()});
    if(pathname==="/api/playground/catalog")return json({models:options("izhikevich_rs","pan_adex_5d"),synapses:options("static"),plasticity:options("none"),readouts:options("spike_count"),topologies:options("mhrn_5d"),stimuli:options("none"),limits:{n_neurons:1024,edges:20000,dimensions:32},neural_io:{codecs:[],decoders:[]}});
    if(pathname==="/api/playground/integration")return json({candidates:[]});
    if(pathname==="/api/playground/sessions"){
      const p=Number(url.searchParams.get("page")||1);
      return json({sessions:[{session_id:"PG-FIXTURE-"+p,name:p===1?metaName:"Archived fixture",storage:p===1?"active":"archive",created_at:"2027-01-01",class:"PLAYGROUND",readable:true,run_status:"completed"}],pagination:{page:p,pages:2,total:2,limit:100},retention:{auto_delete:false,active_days:30,active_max_files:200}});
    }
    if(pathname==="/api/playground/night")return json({});
    if(pathname==="/api/playground/cuda/status")return json({ptxas_available:true,cuda_driver_available:false,diagnostic_history:{status:"available",invalid:1,truncated:false,records:[{artifact_id:"a".repeat(32),artifact_sha256:"b".repeat(64),route:"/api/playground/cuda/smoke",execution_status:"completed",outcome:"passed",completed_at:"2027-01-02T12:00:00Z",git_commit:"fixture-head",working_tree_digest:"c".repeat(64),device_model:"Test GPU"}]}});
    if(pathname==="/api/playground/jobs/start"){jobRoute=req.postDataJSON().route;return json({job_id:"fixture-job",status:"running"});}
    if(pathname==="/api/playground/jobs/fixture-job"){
      if(jobRoute==="/api/playground/robustness")return json({status:"completed",result:{classification:"PLAYGROUND_ROBUSTNESS",scientific_evidence:false,controls:{}}});
      const frame={joints:{head:{x:0,y:1}},posture_score:0.5,reward:0.2,pan_action:null};
      return json({status:"completed",result:{session_id:"PG-MOCK-RUN",run_status:"completed",manifest:{class:"PLAYGROUND",scientific_evidence:false},config:{ticks:2,n_neurons:4},metrics:{total_spikes:3},monitors:{tick_spike_counts:[1,2]},topology:{neuron_count:4,coordinates:[],edges:[]},analysis:{spike_time:{spectral_power:[{power:0.1},{power:0.2}]}},closed_loop:{action_history:[1,0],reward_history:[0.2,0.3]},sandbox:{world:frame,frames:[frame,{...frame,pan_action:1}],ticks:2,backend:"CPU_REFERENCE"}}});
    }
    if(pathname==="/api/playground/live/create"){
      if(cap)return json({error:"maximum live Playground sessions reached"},409);
      const config=req.postDataJSON();
      return json({session_id:"fixture",live_mode:config.sandbox_enabled?"embodied":"neural",config,state:{tick:0,total_spikes:0}});
    }
    if(pathname==="/api/playground/live/fixture/step"){
      tick+=req.postDataJSON().ticks;return json({tick,total_spikes:14,chunk_ticks:req.postDataJSON().ticks});
    }
    if(pathname==="/api/playground/live/fixture/sandbox"){
      sandboxCalls++;
      if(sandboxCalls>1)return json({error:"fixture body unavailable"},503);
      tick+=req.postDataJSON().ticks;
      return json({pan:{tick,total_spikes:11,chunk_ticks:req.postDataJSON().ticks},world:{joints:{},posture_score:0.5},reward:0.2});
    }
    // Fail any unexpected API request rather than reaching real infrastructure.
    return json({error:"unmocked fixture request"},404);
  });
  await page.goto(origin+"/");
  await page.waitForFunction(()=>window.fixtureReady===true);
  // The minimal catalog fixture does not install the full default preset.
  // Provide enough channels for the actual guided-workspace posture controls.
  await page.locator("#pg-input-channels").evaluate(el=>{el.value="8";el.dispatchEvent(new Event("change",{bubbles:true}));});
  return calls;
}

test("persistent session metadata renders as literal text and archived pages remain accessible", async({page})=>{
  const calls=await fixture(page);
  await expect(page.locator("#pg-session-list article strong")).toHaveText(metaName);
  await expect(page.locator("#pg-session-list img")).toHaveCount(0);
  expect(await page.evaluate(()=>window.fixtureInjected)).toBeUndefined();
  await expect(page.locator("#pg-session-list .pg-neutral-note")).toContainText("keine automatische Löschung");
  await page.locator("#pg-session-list").getByRole("button",{name:"Weiter",exact:true}).click();
  await expect(page.locator("#pg-session-list article strong")).toHaveText("Archived fixture");
  await expect(page.locator("#pg-session-list article small")).toContainText("Archiv");
  expect(calls).toEqual([]);
});

test("embodied live tick uses only sandbox, preserves actual frame on pause and failure",async({page})=>{
  const calls=await fixture(page);
  await page.locator("#pg-sandbox-enabled").evaluate(el=>el.checked=true);
  await page.locator("#pg-group-5").evaluate(el=>el.open=true);
  await page.locator("#pg-live-open").click();
  await expect(page.locator("#pg-live-monitor")).toBeVisible();
  await page.locator("#pg-live-monitor-step").click();
  await expect(page.locator("#pg-live-monitor-tick")).toHaveText("8");
  await expect(page.locator("#pg-live-monitor-spikes")).toHaveText("11");
  await expect(page.locator("#pg-live-monitor-reward")).toHaveText("0.200");
  expect(calls.map(c=>c.path)).toEqual(["/api/playground/live/create","/api/playground/live/fixture/sandbox"]);
  await page.locator("#pg-live-monitor-pause").click();
  await expect(page.locator("#pg-live-monitor-tick")).toHaveText("8");
  const spectrum=page.locator('button[data-pg-live-expand="spectrum"]');
  await expect(spectrum).toContainText("Live nicht gemessen");
  expect(await spectrum.locator("canvas").evaluate(canvas=>Array.from(canvas.getContext("2d").getImageData(0,0,canvas.width,canvas.height).data).some(v=>v!==0))).toBe(false);
  await page.locator("#pg-live-monitor-step").click();
  await expect(page.locator("#pg-live-monitor-status")).toContainText("fixture body unavailable");
  await expect(page.locator("#pg-live-monitor-tick")).toHaveText("8");
  await expect(page.locator("#pg-live-monitor-spikes")).toHaveText("11");
});

test("neural-only live tick never moves the sandbox and unknown reward stays unknown",async({page})=>{
  const calls=await fixture(page);
  await page.locator("#pg-sandbox-enabled").evaluate(el=>el.checked=false);
  await page.locator("#pg-group-5").evaluate(el=>el.open=true);
  await page.locator("#pg-live-open").click();
  await page.locator("#pg-live-monitor-step").click();
  await expect(page.locator("#pg-live-monitor-tick")).toHaveText("32");
  await expect(page.locator("#pg-live-monitor-reward")).toHaveText("—");
  expect(calls.map(c=>c.path)).toEqual(["/api/playground/live/create","/api/playground/live/fixture/step"]);
});

test("session limit never implicitly stops other sessions",async({page})=>{
  const calls=await fixture(page,{cap:true});
  await page.locator("#pg-group-5").evaluate(el=>el.open=true);
  await page.locator("#pg-live-open").click();
  await expect(page.locator("#pg-live-state")).toContainText("Bestehende Sessions bleiben erhalten");
  expect(calls.map(c=>c.path)).toEqual(["/api/playground/live/create"]);
});


test("valid completed body response reveals recorded frame replay; robustness keeps frozen source intact",async({page})=>{
  await fixture(page);
  await page.evaluate(()=>window.MHRNPlayground.run());
  await expect(page.locator("#pg-status")).toContainText("Lauf abgeschlossen");
  await expect(page.locator("#pg-run-sandbox-panel")).toBeVisible();
  await expect(page.locator("#pg-run-sandbox-frame")).toHaveAttribute("max","1");
  await page.locator("#pg-run-sandbox-frame").fill("0");
  await expect(page.locator("#pg-run-sandbox-state")).toContainText('"pan_action": null');
  expect(await page.evaluate(()=>window.MHRNPlayground.frozenReference.actions)).toEqual([1,0]);
  await page.evaluate(()=>window.MHRNPlayground.runRobustness());
  await expect(page.locator("#pg-result-summary")).toContainText("Robustheitskontrollen abgeschlossen");
  expect(await page.evaluate(()=>window.MHRNPlayground.frozenReference.actions)).toEqual([1,0]);
  expect(await page.evaluate(()=>window.MHRNPlayground.lastResult.classification)).toBe("PLAYGROUND_ROBUSTNESS");
});


test("run report presents measured values and keeps missing values and raw JSON separate", async ({page}) => {
  await fixture(page);
  await page.evaluate(() => window.MHRNPlayground.run());
  await expect(page.locator("#pg-status")).toContainText("Lauf abgeschlossen");
  const spike = page.locator("#pg-analysis-spike").locator("..").locator("..");
  await expect(spike.locator("dl.pg-analysis-values")).toBeVisible();
  await expect(spike.locator("dt").first()).toHaveText(/Spikes gesamt|Total spikes/);
  await expect(spike.locator("dd").first()).toHaveText("3");
  await expect(spike.locator("dd").nth(1)).toHaveText(/Nicht gemessen|Not measured/);
  const rawDetails = page.locator("#pg-analysis-spike").locator("..");
  await expect(rawDetails).not.toHaveAttribute("open", "");
  await expect(page.locator("#pg-analysis-spike")).not.toBeVisible();
  await rawDetails.locator("summary").click();
  await expect(page.locator("#pg-analysis-spike")).toBeVisible();
  await expect(page.locator("#pg-analysis-spike")).toContainText("spectral_power");
  await expect(page.locator("#pg-result-summary")).toContainText(/Backend nicht ausgewiesen|Backend not reported/);
  await expect(page.locator("#pg-result-summary")).not.toContainText("CPU-Referenz");
  await page.setViewportSize({width:390,height:844});
  expect(await spike.evaluate(el => el.scrollWidth <= el.clientWidth + 1)).toBe(true);
});



test("preset comparison displays differences without applying configuration",async({page})=>{
  await fixture(page);
  await page.locator("#pg-neurons").fill("96");
  await page.locator("#pg-neurons").press("Tab");
  const button=page.locator('[data-compare="izhikevich_reference"]');
  await expect(button).toBeVisible();
  await button.click();
  const comparison=page.locator("#pg-workspace-comparison");
  await expect(comparison).toBeVisible();
  await expect(comparison.getByRole("status")).toContainText("nichts angewendet");
  await expect(comparison.getByRole("columnheader",{name:"Aktuell"})).toBeVisible();
  await expect(comparison.getByRole("rowheader",{name:"n_neurons"})).toBeVisible();
  await expect(page.locator("#pg-neurons")).toHaveValue("96");
});


test("CUDA history shows checksummed past receipt without claiming current GPU parity",async({page})=>{
  const calls = await fixture(page);
  await page.locator("#pg-group-5 > summary").click();
  const view = page.locator("#pg-cuda-diagnostic-history");
  await expect(view).toContainText("1 verifizierbare Belege");
  await expect(view).toContainText("keine Freigabe des aktuellen Quellstands");
  await expect(view).toContainText("Test GPU");
  await expect(view.getByRole("link",{name:"Beleg (JSON)"})).toHaveAttribute("href", "/api/playground/cuda/diagnostics/"+"a".repeat(32));
  await expect(view).toContainText("fixture-head");
  expect(calls).toEqual([]);
});
