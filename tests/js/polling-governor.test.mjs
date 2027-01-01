import test from "node:test";
import assert from "node:assert/strict";
import { createTelemetryScheduler, visiblePoll } from "../../src/dashboard/static/frontend/core/polling-governor.js";
const origin = "http://127.0.0.1:1234";
const wait = () => new Promise(resolve => setImmediate(resolve));
function fixture(max = 3) {
  const calls = [];
  const resolver = new Map();
  const native = (url, init) => {const key = new URL(url,origin).href; calls.push({key,init}); return new Promise((resolve,reject) => resolver.set(key,{resolve,reject}));};
  const scheduler = createTelemetryScheduler(native,origin,max);
  return {calls,resolver,scheduler};
}
const answer = (fixtures, path, body = {real:true}) => fixtures.resolver.get(new URL(path,origin).href).resolve(new Response(JSON.stringify(body),{headers:{"Content-Type":"application/json"}}));

test("identical telemetry GETs share pending result, not a stale cache", async () => {
  const f=fixture();
  const first=f.scheduler.fetch("/api/status",{cache:"no-store"});
  const second=f.scheduler.fetch("/api/status",{headers:{Accept:"application/json"}});
  await wait();assert.equal(f.calls.length,1);answer(f,"/api/status",{tick:42});
  assert.deepEqual(await (await first).json(),{tick:42});assert.deepEqual(await (await second).json(),{tick:42});
  await wait();assert.equal(f.scheduler.stats().coalesced,1);assert.equal(f.scheduler.stats().pending,0);
  const third=f.scheduler.fetch("/api/status");await wait();assert.equal(f.calls.length,2);answer(f,"/api/status",{tick:43});assert.deepEqual(await (await third).json(),{tick:43});
});

test("only three telemetry lanes, essential status ahead of queue, active job and POST bypass", async () => {
  const f=fixture();
  const paths=["/api/gate/status","/api/embodiment/state","/api/live/io-flow","/api/live/population","/api/status"];
  const promises=paths.map(path=>f.scheduler.fetch(path));
  await wait();assert.equal(f.calls.length,3);assert.equal(f.scheduler.stats().queued,2);assert.equal(f.scheduler.stats().backgroundActive,2);assert.ok(f.calls.some(call=>call.key.endsWith("/api/status")));
  const job=f.scheduler.fetch("/api/playground/jobs/active");const post=f.scheduler.fetch("/api/playground/jobs/start",{method:"POST",body:"{}"});
  assert.equal(f.calls.length,5);answer(f,"/api/playground/jobs/active",{status:"running"});answer(f,"/api/playground/jobs/start",{job_id:"new"});
  assert.equal((await (await job).json()).status,"running");assert.equal((await (await post).json()).job_id,"new");
  answer(f,"/api/gate/status");await promises[0];await wait();assert.ok(f.calls.some(call=>call.key.endsWith("/api/live/io-flow")));assert.ok(!f.calls.some(call=>call.key.endsWith("/api/live/population")));
  answer(f,"/api/status");await promises[4];await wait();assert.ok(!f.calls.some(call=>call.key.endsWith("/api/live/population")));answer(f,"/api/embodiment/state");await promises[1];await wait();answer(f,"/api/live/population");answer(f,"/api/live/io-flow");
  await Promise.all(promises);await wait();assert.equal(f.scheduler.stats().active,0);
});

test("signals, authentication, cross-origin and different queries never collapse; failed request retries", async () => {
  const f=fixture();
  const a=f.scheduler.fetch("/api/live/projection?kind=activity");const b=f.scheduler.fetch("/api/live/projection?kind=weight");
  const c=f.scheduler.fetch("/api/status",{signal:new AbortController().signal});
  const d=f.scheduler.fetch("/api/health",{headers:{Authorization:"Bearer fixture"}});
  const e=f.scheduler.fetch("https://other.invalid/api/status");
  await wait();assert.equal(f.calls.length,5);assert.equal(f.scheduler.stats().active,2);
  answer(f,"/api/live/projection?kind=activity");answer(f,"/api/live/projection?kind=weight");answer(f,"/api/status");answer(f,"/api/health");answer(f,"https://other.invalid/api/status");await Promise.all([a,b,c,d,e]);
  const failed=f.scheduler.fetch("/api/status");await wait();f.resolver.get(origin+"/api/status").reject(Error("fixture offline"));await assert.rejects(failed,/fixture offline/);await wait();
  const retry=f.scheduler.fetch("/api/status");await wait();answer(f,"/api/status",{tick:17});assert.deepEqual(await (await retry).json(),{tick:17});
});

test("visible poll is disabled while hidden and skips overlapping work", async () => {
  let visible=false,runs=0,release;
  const callback=visiblePoll(()=>{runs+=1;return new Promise(resolve=>{release=resolve;});},()=>visible);
  await callback();assert.equal(runs,0);
  visible=true;const first=callback();await callback();assert.equal(runs,1);release();await first;
  visible=false;await callback();assert.equal(runs,1);
  visible=true;const next=callback();assert.equal(runs,2);release();await next;
});

test("route entry refreshes visible surface immediately, global heartbeat survives route change, cleared timer cannot fire", async () => {
  const { installPollingGovernor } = await import("../../src/dashboard/static/frontend/core/polling-governor.js");
  const previous = {window:globalThis.window,document:globalThis.document,MutationObserver:globalThis.MutationObserver,requestAnimationFrame:globalThis.requestAnimationFrame};
  let mutation, visible=false, globalTicks=0, viewTicks=0, next=1;
  const timers=new Map();const delayed=[];
  try {
    globalThis.document={body:{},hidden:false,addEventListener(){}};
    globalThis.window={location:{origin},fetch:async()=>new Response("{}"),setInterval:fn=>{const id=next++;timers.set(id,fn);return id;},clearInterval:id=>timers.delete(id),setTimeout:fn=>{delayed.push(fn);return next++;}};
    globalThis.MutationObserver=class {constructor(fn){mutation=fn;} observe(){}};
    globalThis.requestAnimationFrame=fn=>{fn();return next++;};
    installPollingGovernor();
    const globalHandle=window.setInterval(()=>{globalTicks+=1;},3000);
    const viewHandle=window.setInterval(visiblePoll(()=>{viewTicks+=1;},()=>visible),3000);
    assert.equal(timers.size,1);
    // Initial shared cadence: only the global owner runs.
    for (const tick of timers.values()) tick();while(delayed.length) delayed.shift()();await wait();
    assert.equal(globalTicks,1);assert.equal(viewTicks,0);
    visible=true;mutation();await wait();assert.equal(viewTicks,1);assert.equal(globalTicks,1);
    // A scheduled stagger must not execute a cleared timer.
    for(const tick of timers.values())tick();window.clearInterval(viewHandle);while(delayed.length)delayed.shift()();await wait();
    assert.equal(viewTicks,1);assert.equal(globalTicks,2);window.clearInterval(globalHandle);assert.equal(timers.size,0);
  } finally {for(const [key,value] of Object.entries(previous)) { if(value===undefined) delete globalThis[key]; else globalThis[key]=value; }}
});

test("shared gate owner coalesces consumers and clears failed source receipts", async () => {
  const previousWindow = globalThis.window;
  const previousFetch = globalThis.fetch;
  let requests = 0;
  let resolve;
  try {
    globalThis.window = {location:{hostname:"localhost"}};
    globalThis.fetch = () => { requests++; return new Promise(r => { resolve = r; }); };
    const { fetchSharedGateStatus } = await import("../../src/dashboard/static/state-store.js");
    const first = fetchSharedGateStatus(3000);
    const second = fetchSharedGateStatus(15000);
    assert.equal(first, second);
    assert.equal(requests, 1);
    resolve(new Response(JSON.stringify({ci_status:{status:"passed"}}), {status:200}));
    const receipt = await first;
    assert.equal(receipt.value.ci_status.status, "passed");
    assert.ok(receipt.observedAt > 0);
    assert.equal(await fetchSharedGateStatus(15000), receipt);
    const refresh = fetchSharedGateStatus(0);
    assert.equal(requests, 2);
    resolve(new Response("offline", {status:503}));
    const failed = await refresh;
    assert.equal(failed.value, null);
    assert.equal(failed.observedAt, 0);
    assert.match(failed.error, /503/);
    assert.equal((await fetchSharedGateStatus(15000)).value, null);
    const retry = fetchSharedGateStatus(0);
    assert.equal(requests, 3);
    resolve(new Response(JSON.stringify({ci_status:{status:"failed"}}),{status:200}));
    assert.equal((await retry).value.ci_status.status, "failed");
  } finally {
    globalThis.window = previousWindow;
    globalThis.fetch = previousFetch;
  }
});
