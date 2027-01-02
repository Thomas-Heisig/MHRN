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
  expect(writes).toEqual([]);
});