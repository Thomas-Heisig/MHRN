import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
import { createHash, webcrypto } from "node:crypto";

const url = new URL("../../src/dashboard/static/frontend/modules/science-transparency.js", import.meta.url);
const script = fs.readFileSync(url, "utf8").replace(/^import .*;$/gm, "").replace(/^export function /gm, "function ");
const ctx = vm.createContext({ crypto: webcrypto, TextEncoder, Uint8Array });
vm.runInContext(script, ctx);
const run = (expression) => vm.runInContext(expression, ctx);

test("Clean missing or changed history remains explicitly unassessed", async () => {
    assert.equal(await run("verifiedHistoricalAnalysis(undefined)"), false);
    assert.equal(await run("verifiedHistoricalAnalysis({path: EMPIRICAL_ANALYSIS, content:'changed'})"), false);
    const markup = run("historicalAnalysisMarkup(false)");
    assert.match(markup.baseline, /nicht bewertet/);
    assert.match(markup.dimensions, /nicht bewertet/);
    assert.doesNotMatch(markup.baseline + markup.dimensions, /data-open-research/);
});

test("Exact report identity rather than existence enables only historical claims", async () => {
    const fixture = "Synthetic report";
    ctx.fixture = { path: "experiments/EXP-EMP-20260910/ANALYSIS.md", content: fixture };
    ctx.fixtureHash = createHash("sha256").update(fixture).digest("hex");
    assert.equal(await run("verifiedHistoricalAnalysis(fixture, fixtureHash)"), true);
    assert.equal(await run("verifiedHistoricalAnalysis({...fixture, path:'other.md'}, fixtureHash)"), false);
    const markup = run("historicalAnalysisMarkup(true)");
    assert.match(markup.baseline, /historischer negativer Konformitätsbefund/);
    assert.match(markup.dimensions, /keine neue Messung/);
    assert.match(markup.baseline, /data-open-research/);
});

test("Research exact historical source digest matches when present", { skip: !fs.existsSync(new URL("../../research/experiments/EXP-EMP-20260910/ANALYSIS.md", import.meta.url)) }, async () => {
    const text = fs.readFileSync(new URL("../../research/experiments/EXP-EMP-20260910/ANALYSIS.md", import.meta.url), "utf8").replaceAll("\r\n", "\n");
    ctx.actual = { path: "experiments/EXP-EMP-20260910/ANALYSIS.md", content: text };
    assert.equal(await run("verifiedHistoricalAnalysis(actual)"), true);
});
