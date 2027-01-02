import { test, expect } from "@playwright/test";
import { readFile } from "node:fs/promises";
import { resolve, extname } from "node:path";

const root = resolve("src/dashboard/static");
const origin = "http://dashboard-sample-metadata.test";
const fixturePoints = Array.from({length: 4}, (_, i) => ({
  neuron_id: i, x: i, y: i + 1, z: 0, d4: 0, d5: 1, value: i
}));

async function mockDashboard(page) {
  const calls = [];
  await page.route("**/*", async route => {
    const req = route.request(), url = new URL(req.url());
    if (url.origin !== origin) return route.abort();
    const path = url.pathname;
    if(path === "/api/snapshots") return route.fulfill({json: {snapshots: [
      {name: "actual.b5d", size_bytes: 432, tick: 0, created_at: "2027-01-02T10:00:00+00:00", metadata_source: "B5D header"},
      {name: "bad.b5d", size_bytes: 3, tick: null, created_at: null, metadata_source: "unavailable"}
    ]}});
    if(path === "/api/network/projection") return route.fulfill({json: {points:fixturePoints, network_tick: 10,
      sample_tick_start: 10, sample_tick_end: 10, sample_count: 4, total_count: 4, source: "live_runtime", sampling_method: "full population"}});
    if(path === "/api/network/synapses") return route.fulfill({json: {synapses: [], total: 0, returned: 0}});
    if(path === "/api/research/analysis-jobs" && req.method() === "POST") {
      const body = req.postDataJSON();
      calls.push(body);
      const method = body.method;
      return route.fulfill({json:{job:{status:"completed", method, job_id:"fixture", input:{source:"live_runtime",
        network_tick: 20, sample_tick_start: 20, sample_tick_end: 20, neuron_count: 4}, rows:fixturePoints.map(p=>({
          neuron_id:p.neuron_id, method, d1:p.x,d2:p.y,d3:p.z,d4:p.d4,d5:p.d5,
          x:p.x,y:p.y,spike_counter:p.value, cluster:method==="cluster_export"?0:null
        }))}}});
    }
    if(req.method() !== "GET") return route.abort();
    if(path.startsWith("/api/")) return route.fulfill({json: {}});
    const rel = path === "/" ? "index.html" : path.slice(1);
    const file = resolve(root, rel);
    if (!file.startsWith(root)) return route.abort();
    const mime = {".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json"};
    try {return route.fulfill({body: await readFile(file), contentType: mime[extname(file)] || "application/octet-stream"});}
    catch {return route.fulfill({status: 404, body:"Not found"});}
  });
  return calls;
}

test("actual snapshot route shows real header identity and missing metadata", async ({page}) => {
  await mockDashboard(page);
  await page.goto(origin+"/#mhrn/old/dashboard-snapshot");
  const history=page.locator("#mhrn-snapshot-history");
  await expect(history).toBeVisible();
  const actual=history.locator("tbody tr").filter({hasText:"actual.b5d"});
  await expect(actual).toContainText("432 Bytes");
  await expect(actual).toContainText("2027-01-02");
  await expect(actual.locator("td").nth(1)).toHaveText("0");
  await actual.locator("button").click();
  await expect(history.locator("#snapshot-history-detail-body")).toContainText("B5D header");
  await history.locator("tbody tr").filter({hasText:"bad.b5d"}).locator("button").click();
  await expect(history.locator("#snapshot-history-detail-body")).toContainText("nicht verfügbar");
  await expect(history.locator("#snapshot-history-detail-body")).toContainText("unavailable");
});

test("restored t-SNE profile is not the rendered PCA; only explicit request changes displayed method", async ({page}) => {
  const calls=await mockDashboard(page);
  await page.addInitScript(()=>localStorage.setItem("mhrn.neuron-model-viewer.profile.v1",JSON.stringify({
    method:"tsne",sample:"2000",dimensions:"2",interval:"0",view:"projection"
  })));
  await page.goto(origin+"/#mhrn/old/science-network");
  await expect(page.locator("#neuron-model-viewer")).toBeVisible();
  await expect(page.locator("#nmv-method")).toHaveValue("tsne");
  await expect(page.locator("#nmv-method-badge")).toContainText("PCA");
  await expect(page.locator("#nmv-request-meta")).toContainText("t-SNE · max. 2000");
  await expect(page.locator("#nmv-source-meta")).toContainText("tick 10 · sample 4");
  expect(calls).toEqual([]);
  await expect(page.locator("#nmv-rate-summary")).toContainText("n=4");
  await page.locator("#nmv-refresh").click();
  await expect(page.locator("#nmv-method-badge")).toContainText("t-SNE");
  await expect(page.locator("#nmv-source-meta")).toContainText("tick 20 · sample 4");
  expect(calls).toHaveLength(1);
  await expect(page.locator("#nmv-rate-summary")).toHaveAttribute("title", /tsne-Stichprobe/);
  expect(calls[0].max_points).toBe(2000);
  await page.locator("#nmv-method").selectOption("cluster_export");
  await expect(page.locator("#nmv-method-badge")).toContainText("t-SNE");
  await page.locator("#nmv-refresh").click();
  await expect(page.locator("#nmv-method-badge")).toContainText("KMeans (D1/D2)");
  await expect(page.locator("#nmv-canvas")).toHaveAttribute("aria-label",/D1 \/ D2/);
});