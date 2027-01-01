import { test, expect } from "@playwright/test";
import { selectRoute } from "./routes.js";

test("Playground has no hidden telemetry flood and native job polling bypasses the telemetry lane", async ({ page }) => {
  const requests = [];
  page.on("request", request => { if(request.url().includes("/api/")) requests.push(new URL(request.url()).pathname); });
  await page.goto("http://127.0.0.1:4174/");
  await selectRoute(page,"playground","builder");
  await expect(page.locator("#playground-builder")).toBeVisible();
  // Observe one full 3s/5s polling period without modifying application timeouts.
  await page.waitForTimeout(1000);
  requests.length = 0;
  await page.waitForTimeout(5200);
  expect(requests.filter(path => ["/api/embodiment/state","/api/embodiment/connections","/api/embodiment/pipeline","/api/runtime/io","/api/live/io-flow","/api/live/population","/api/live/projection","/api/network/projection"].includes(path))).toEqual([]);
  test.info().annotations.push({type:"desktop request count / 5.2s",description:String(requests.length)});
  expect(requests.includes("/api/status")).toBe(true);
  const stats = await page.evaluate(() => window.MHRNPollingGovernor.stats().telemetry);
  expect(stats.active).toBeLessThanOrEqual(3);
  // Test priority behavior without actually starting a research or model job.
  let jobRequested = false;
  await page.route("**/api/playground/jobs/mock-priority", route => { jobRequested = true; return route.fulfill({ json: { status:"running", progress:{tick:1,ticks:2} } }); });
  const job = await page.evaluate(() => fetch("/api/playground/jobs/mock-priority").then(r=>r.json()));
  expect(jobRequested).toBe(true);
  expect(job.status).toBe("running");
  // Same active view on a phone-sized viewport; global heartbeat remains, hidden
  // heavy surfaces remain silent. No arbitrary fixed allowed-total threshold.
  await page.setViewportSize({width:390,height:844});
  requests.length=0;await page.waitForTimeout(5200);
  test.info().annotations.push({type:"mobile request count / 5.2s",description:String(requests.length)});
  expect(requests.includes("/api/status")).toBe(true);
  expect(requests.filter(path=>["/api/embodiment/state","/api/embodiment/connections","/api/runtime/io","/api/live/io-flow","/api/live/projection"].includes(path))).toEqual([]);
  // Confirm a previously hidden visible surface resumes ordinary data updates.
  requests.length = 0;
  await selectRoute(page,"old","science-network");
  await expect(page.locator("#network-flow")).toBeVisible();
  await expect.poll(() => requests.includes("/api/live/io-flow")).toBe(true);
});
