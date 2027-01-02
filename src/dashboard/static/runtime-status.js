// One authoritative /api/status receipt for overview, cockpit and footer.
import { readJson } from "./api-client.js";

export const RUNTIME_FRESH_MS = 30000;
let receipt = {value:null, observedAt:0, error:null};
let pending = null;
let generation = 0;
let attemptedAt = 0;

export function projectRuntime(status) {
  const runtime = status?.runtime;
  const state = runtime && Object.hasOwn(runtime,"observation_controller_state")
    ? runtime.observation_controller_state : runtime?.controller_state || runtime?.state || status?.status;
  const known = typeof state === "string" && state.length > 0 && state !== "unknown";
  const tick = status?.system?.tick ?? runtime?.tick;
  return {state:known ? state : "unknown", tick:known && Number.isFinite(tick) ? tick : null};
}
export function currentRuntimeReceipt() { return receipt; }
function publish(next) {
  receipt = next;
  window.dispatchEvent(new CustomEvent("mhrn:runtime-status", {detail:next}));
}
export function fetchSharedRuntimeStatus(maxAge=1000) {
  if (pending) return pending;
  if (attemptedAt && Date.now()-attemptedAt < maxAge) return Promise.resolve(receipt);
  const epoch=generation;
  const controller=new AbortController();
  const timeout=setTimeout(()=>controller.abort(),8000);
  pending=(async()=>{
    let next;
    try {
      const response=await fetch("/api/status",{cache:"no-store",signal:controller.signal});
      if(!response.ok) throw Error(`HTTP ${response.status}`);
      next={value:await readJson(response),observedAt:Date.now(),error:null};
    } catch(error) {
      next={value:null,observedAt:0,error:String(error)};
    } finally {clearTimeout(timeout);}
    pending=null;
    if(epoch!==generation) return fetchSharedRuntimeStatus(0);
    attemptedAt=Date.now();
    publish(next);
    return next;
  })();
  return pending;
}
// A successful command invalidates any pre-command response and requests a new
// observation. Command acknowledgement is never a substitute for telemetry.
export function refreshRuntimeAfterCommand() {
  generation++;
  attemptedAt=0;
  publish({value:null,observedAt:0,error:"awaiting post-command status"});
  return fetchSharedRuntimeStatus(0);
}
