import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";

const code = fs.readFileSync(new URL("../../src/dashboard/static/scientific-progress.js", import.meta.url), "utf8");
const ctx = vm.createContext({document: {readyState: "loading", addEventListener() {}}});
vm.runInContext(code, ctx);
const run = (expression) => vm.runInContext(expression, ctx);

test("unassessed scientific score is not a fake zero or a chart fill", () => {
    assert.equal(run("percent(null)"), "nicht bewertet");
    assert.equal(run("averageScientificScore([{score: null}, {score: 0.2}])"), null);
    assert.doesNotMatch(run("scientificStageBar(null)"), /scientific-stage-fill/);
    assert.match(run("statusMarkup('unassessed')"), /nicht bewertet/);
});

test("real research values retain numerical render and bar", () => {
    assert.equal(run("percent(0)"), "0%");
    assert.equal(run("percent(0.925)"), "92.5%");
    assert.ok(Math.abs(run("averageScientificScore([{score:0.2},{score:0.4}])") - 0.3) < 1e-12);
    assert.match(run("scientificStageBar(0.925)"), /width:92.5%/);
});
