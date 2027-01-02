import { test, expect } from "@playwright/test";
import { selectRoute } from "./routes.js";

test.beforeEach(async ({ page }) => {
  await page.goto(
    process.env.MHRN_PLAYGROUND_TEST_URL || "http://127.0.0.1:4174/",
  );
  await page.locator('[data-mhrn-language="de"]').click();
  await selectRoute(page, "playground", "builder");
  await expect(page.locator("#pg-groups")).toBeVisible();
});

test("PAN full profile is the initial default and restores its I/O payload", async ({
  page,
}) => {
  await expect(page.locator("#pg-user-preset-select")).toHaveValue(
    "pan_full_balanced",
  );
  await expect(page.locator("#pg-neurons")).toHaveValue("256");
  await expect(page.locator("#pg-ticks")).toHaveValue("2000");
  await expect(page.locator("#pg-pan-enabled")).toBeChecked();
  await expect(page.locator("#pg-neural-io-enabled")).toBeChecked();
  await expect(page.locator("#pg-input-channels")).toHaveValue("8");
  await expect(page.locator("#pg-offload-enabled")).not.toBeChecked();
  await expect(page.locator("#pg-neural-io-payload")).toHaveValue("0.5");
});

test("guided groups preserve controls and validate channel edits with undo", async ({
  page,
}) => {
  await expect(page.locator(".pg-group")).toHaveCount(6);
  await expect(page.locator("#pg-run")).toBeEnabled();
  await page.locator("#pg-group-3 > summary").click();
  const original = await page.locator("#pg-input-channels").inputValue();
  await page.locator("#pg-input-channels").fill("10");
  await page.locator("#pg-input-channels").press("Tab");
  await expect(page.locator("#pg-channel-rows tr")).toHaveCount(10);
  await page
    .getByRole("spinbutton", { name: "Kanal 0 Amplitude", exact: true })
    .fill("600");
  await expect(page.locator("#pg-run")).toBeDisabled();
  await expect(page.locator("#pg-validation")).toContainText("Amplitude");
  await page
    .getByRole("spinbutton", { name: "Kanal 0 Amplitude", exact: true })
    .fill("12");
  await page
    .getByRole("spinbutton", { name: "Kanal 0 Amplitude", exact: true })
    .press("Tab");
  await expect(page.locator("#pg-run")).toBeEnabled();
  expect(
    JSON.parse(await page.locator("#pg-input-amplitudes").inputValue())[0],
  ).toBe(12);
  await page.locator("#pg-workspace-undo").click();
  expect(
    JSON.parse(await page.locator("#pg-input-amplitudes").inputValue())[0],
  ).not.toBe(12);
  await page.locator("#pg-workspace-undo").click();
  await expect(page.locator("#pg-input-channels")).toHaveValue(original);
});

test("configuration export/import restores values and rejects malformed files", async ({
  page,
}) => {
  await page.locator("#pg-neurons").fill("96");
  await page.locator("#pg-neurons").press("Tab");
  const downloaded = page.waitForEvent("download");
  await page.locator("#pg-workspace-export").click();
  const file = await downloaded;
  const path = await file.path();
  await page.locator("#pg-neurons").fill("64");
  await page.locator("#pg-workspace-file").setInputFiles(path);
  await expect(page.locator("#pg-neurons")).toHaveValue("96");
  await page.locator("#pg-workspace-file").setInputFiles({
    name: "invalid.json",
    mimeType: "application/json",
    buffer: Buffer.from('{"bad":true}'),
  });
  await expect(page.locator("#pg-workspace-message")).toContainText(
    "Import fehlgeschlagen",
  );
  await expect(page.locator("#pg-neurons")).toHaveValue("96");
});

test("CPU run and CUDA compilation remain connected to the real server", async ({
  page,
}) => {
  await page.locator("#pg-neurons").fill("32");
  await page.locator("#pg-edges").fill("64");
  await page.locator("#pg-group-1 > summary").click();
  await page.locator("#pg-ticks").fill("16");
  await page.locator("#pg-ticks").press("Tab");
  await page.locator("#pg-run").click();
  await expect(page.locator("#pg-status")).toContainText("Lauf abgeschlossen");
  await expect(page.locator("#pg-result-summary")).toContainText("Session");
  await expect(page.locator("#pg-result-summary")).toContainText(
    "Reiz-Kontexte",
  );
  await expect(page.locator("#pg-metrics")).toContainText("Spikes");
  await selectRoute(page, "playground", "builder");
  await page.locator("#pg-group-5 > summary").click();
  await page.locator("#pg-cuda-compile").click();
  await expect(page.locator("#pg-cuda-compiler-state")).toContainText(
    "kernel_abi",
  );
});

test("presets, secondary pages and narrow layouts remain usable", async ({
  page,
}) => {
  await page.locator("#pg-workspace-preset-search").fill("minimal_closed_loop");
  const card = page
    .locator(".pg-preset-card:visible")
    .filter({ hasText: "minimal_closed_loop" })
    .first();
  await card.getByRole("button", { name: "Anwenden", exact: true }).click();
  await expect(page.locator("#pg-user-preset-select")).toHaveValue(
    "minimal_closed_loop",
  );
  await page.locator("#pg-group-5 > summary").click();
  await expect(page.locator("#pg-cuda-smoke")).toBeVisible();
  await expect(page.locator("#pg-cuda-rng")).toBeVisible();
  await selectRoute(page, "playground", "run");
  await expect(page.locator("#pg-result-summary")).toContainText(
    "Noch kein Lauf",
  );
  await selectRoute(page, "playground", "sessions");
  await expect(page.locator("#pg-workspace-session-search")).toBeVisible();
  await selectRoute(page, "playground", "catalog");
  await page
    .locator("#pg-workspace-catalog-search")
    .fill("not-a-real-component");
  await expect(page.locator("#pg-catalog-grid article:visible")).toHaveCount(0);
  await selectRoute(page, "playground", "builder");
  await page.setViewportSize({ width: 390, height: 844 });
  await expect(page.locator("#pg-workspace-export")).toBeVisible();
  expect(
    await page
      .locator("#pg-groups")
      .evaluate((e) => e.scrollWidth <= e.clientWidth + 1),
  ).toBe(true);
});

test("PAN, CUDA and PAN live controls have direct navigation without starting a run", async ({
  page,
}) => {
  await selectRoute(page, "playground", "pan");
  await expect(page.locator("#pg-pan-settings")).toBeVisible();
  await expect(page.locator("#pg-group-2")).toHaveAttribute("open", "");
  await expect(page.locator("#pg-pan-enabled")).toBeVisible();

  await selectRoute(page, "playground", "cuda");
  await expect(page.locator("#pg-cuda-controls")).toBeVisible();
  await expect(page.locator("#pg-group-5")).toHaveAttribute("open", "");
  await expect(page.locator("#pg-cuda-status")).toBeVisible();
  await expect(page.locator("#pg-cuda-builder-parity")).toBeVisible();

  await selectRoute(page, "playground", "pan-live");
  await expect(page.locator("#pg-pan-live-monitor")).toBeVisible();
  await expect(page.locator("#pg-live-open")).toBeVisible();
  await expect(page.locator("#pg-run")).toBeEnabled();
  await expect(page.locator("#pg-status")).not.toContainText("läuft");
});

test("recurrent CUDA diagnostic reports unavailability without a CPU success fallback", async ({
  page,
}) => {
  await page.route("**/api/playground/cuda/recurrent-parity", async (route) => {
    const payload = route.request().postDataJSON();
    expect(payload.n_neurons).toBe(129);
    expect(payload.ticks).toBe(100);
    await new Promise((resolve) => setTimeout(resolve, 350));
    await route.fulfill({
      status: 503,
      contentType: "application/json",
      body: JSON.stringify({
        error: "CUDA driver unavailable",
        run_evidence: {
          artifact_id: "a".repeat(32),
          artifact_url: `/api/playground/cuda/diagnostics/${"a".repeat(32)}`,
          persistence_status: "persisted",
          execution_status: "failed",
          started_at: "2026-10-04T12:00:00.000Z",
          completed_at: "2026-10-04T12:00:01.000Z",
          duration_seconds: 1,
          provenance: { git_commit: "abc123", working_tree_digest: "b".repeat(64) },
          hardware_identity: { status: "captured", model: "Test GPU", pci_bus_id: "0000:01:00.0" },
        },
      }),
    });
  });
  await page.locator("#pg-group-5 > summary").click();
  await page.locator("#pg-cuda-recurrent").click();
  await expect(page.locator("#pg-cuda-recurrent-state").locator("..").locator("[data-pg-run-status]")).toContainText("RUNNING");
  await expect(page.locator("#pg-cuda-recurrent-state")).toContainText(
    "CUDA driver unavailable",
  );
  const runStatus = page.locator("#pg-cuda-recurrent-state").locator("..").locator("[data-pg-run-status]");
  await expect(runStatus).toContainText("FAILED");
  await expect(runStatus).toContainText("Start");
  await expect(runStatus).toContainText("HEAD");
  await expect(runStatus).toContainText("Tree bbbbbbbbbbbb");
  await expect(runStatus.getByRole("link", { name: "JSON-Artefakt" })).toHaveAttribute(
    "href",
    `/api/playground/cuda/diagnostics/${"a".repeat(32)}`,
  );
  await page.locator("#pg-cuda-plasticity").click();
  await expect(page.locator("#pg-cuda-plasticity-state")).toContainText(
    "CUDA driver unavailable",
  );
});

test("Builder run renders the coupled PAN body and recorded frame replay", async ({
  page,
}) => {
  await page.locator("#pg-neurons").fill("32");
  await page.locator("#pg-edges").fill("64");
  await page.locator("#pg-group-1 > summary").click();
  await page.locator("#pg-ticks").fill("128");
  await page.locator("#pg-ticks").press("Tab");
  await page.locator("#pg-run").click();
  await expect(page.locator("#pg-run-sandbox-panel")).toBeVisible();
  await expect(page.locator("#pg-run-sandbox-state")).toContainText(
    "CPU_REFERENCE",
  );
  await expect(page.locator("#pg-run-sandbox-summary")).toContainText(
    "Haltung",
  );
  expect(
    await page
      .locator("#pg-run-sandbox-panel")
      .evaluate((el) => el.getBoundingClientRect().height),
  ).toBeLessThan(800);
  await expect(page.locator("#pg-run-sandbox-frame")).toHaveAttribute(
    "max",
    "127",
  );
  await page.locator("#pg-run-sandbox-frame").fill("0");
  await expect(page.locator("#pg-run-sandbox-state")).toContainText(
    '"pan_action": null',
  );
  await expect(page.locator("#pg-analysis-io")).toContainText("cue_decoding");
  await expect(page.locator("#pg-backend-components")).toContainText(
    "world posture sensors actuators reward",
  );
  await expect(page.locator("#pg-backend-components")).toContainText("CPU");
  await page.setViewportSize({ width: 390, height: 844 });
  expect(
    await page
      .locator("#playground-run .playground-analysis-card")
      .first()
      .evaluate((el) => el.getBoundingClientRect().right),
  ).toBeLessThanOrEqual(390);
});

test("CUDA Builder choice and D3 control use explicit endpoints without fallback", async ({
  page,
}) => {
  await page.locator("#pg-workspace-expand").click();
  await page.locator("#pg-neuron-backend").selectOption("cuda_membrane");
  let attempts = 0;
  await page.route("**/api/playground/run", async (route) => {
    attempts++;
    expect(route.request().postDataJSON().neuron_backend).toBe("cuda_membrane");
    await route.fulfill({
      status: 503,
      contentType: "application/json",
      body: JSON.stringify({ error: "GPU unavailable" }),
    });
  });
  await page.locator("#pg-run").click();
  await expect(page.locator("#pg-status")).toContainText("GPU unavailable");
  expect(attempts).toBe(1);
  await page.route("**/api/playground/cuda/builder-parity", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        passed: false,
        scope: "REAL_BUILDER_CUDA_MEMBRANE_CPU_SYNAPSES_AND_ENVIRONMENT",
      }),
    }),
  );
  await page.locator("#pg-cuda-builder-parity").click();
  await expect(page.locator("#pg-cuda-builder-parity-state")).toContainText(
    "REAL_BUILDER_CUDA_MEMBRANE",
  );
});

test("randomized cue selection and paired research controls are wired", async ({
  page,
}) => {
  await page.locator("#pg-workspace-expand").click();
  await page.locator("#pg-target-cue-control").selectOption("randomized");
  let polls = 0;
  await page.route("**/api/playground/jobs/start", async (route) => {
    const payload = route.request().postDataJSON();
    expect(payload.route).toBe("/api/playground/research/cue-controls");
    expect(payload.target_cue_control).toBe("randomized");
    await route.fulfill({ json: { job_id: "cue-test" } });
  });
  await page.route("**/api/playground/jobs/cue-test", async (route) => {
    polls++;
    await route.fulfill({
      json: polls === 1
        ? { status: "running", progress: { percent: 40, tick: 8, ticks: 20 } }
        : { status: "completed", progress: { percent: 100, tick: 20, ticks: 20 },
            result: {
              classification: "PLAYGROUND_CUE_INTERVENTION_SUITE",
              conditions: [],
              neural_learning_claim: false,
            } },
    });
  });
  await page.locator("#pg-cue-controls").click();
  await expect(page.locator("#pg-cue-controls-state")).toContainText(
    "PLAYGROUND_CUE_INTERVENTION_SUITE",
  );
  await expect(page.locator("#pg-cue-controls-state")).toContainText(
    '"neural_learning_claim": false',
  );
  expect(polls).toBeGreaterThanOrEqual(2);
  await expect(page.locator('[data-cancel-job="cue-test"]')).toHaveCount(0);
});

test("synaptic transfer control displays bounded interpretation", async ({
  page,
}) => {
  await page.locator("#pg-workspace-expand").click();
  await page.route("**/api/playground/jobs/start", async (route) => {
    expect(route.request().postDataJSON().route).toBe(
      "/api/playground/research/synaptic-transfer",
    );
    await route.fulfill({ json: { job_id: "transfer-test" } });
  });
  await page.route("**/api/playground/jobs/transfer-test", (route) =>
    route.fulfill({
      json: {
        status: "completed",
        progress: { percent: 100, tick: 20, ticks: 20 },
        result: {
          classification: "PLAYGROUND_SYNAPTIC_TRANSFER_PROBE",
          changed_pretraining_weights: 64,
          neural_transfer_claim: false,
          conditions: [],
        },
      },
    }),
  );
  await page.locator("#pg-synaptic-transfer").click();
  await expect(page.locator("#pg-transfer-summary")).toContainText(
    "64 veraenderte Gewichte",
  );
  await expect(page.locator("#pg-transfer-summary")).toContainText(
    "kein automatischer Nachweis",
  );
  await expect(page.locator("#pg-transfer-state")).toContainText(
    '"neural_transfer_claim": false',
  );
  await expect(page.locator('[data-cancel-job="transfer-test"]')).toHaveCount(0);
});

test("real CPU cue job publishes the measured protocol after completion", async ({ page }) => {
  await page.locator("#pg-workspace-expand").click();
  await page.locator("#pg-neurons").fill("32");
  await page.locator("#pg-edges").fill("64");
  await page.locator("#pg-ticks").fill("16");
  await page.locator("#pg-ticks").press("Tab");
  await page.locator("#pg-cue-controls").click();
  await expect(page.locator("#pg-cue-controls-state")).toContainText(
    "PLAYGROUND_CUE_INTERVENTION_SUITE",
    { timeout: 30000 },
  );
  const actual = JSON.parse(await page.locator("#pg-cue-controls-state").innerText());
  expect(actual.neural_learning_claim).toBe(false);
  expect(actual.conditions.length).toBeGreaterThan(0);
});

test("PAN state backend reaches the actual D3 request", async ({ page }) => {
  await page.locator("#pg-workspace-expand").click();
  await page.locator("#pg-neuron-backend").selectOption("cuda_pan");
  await page.route("**/api/playground/cuda/builder-parity", async (route) => {
    expect(route.request().postDataJSON().neuron_backend).toBe("cuda_pan");
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        passed: true,
        scope: "REAL_BUILDER_CUDA_PAN_SYNAPSES_RESIDENT_QUEUE_CPU_WORLD",
        full_gpu_pan: false,
      }),
    });
  });
  await page.locator("#pg-cuda-builder-parity").click();
  await expect(page.locator("#pg-cuda-builder-parity-state")).toContainText(
    "CUDA_PAN_SYNAPSES_RESIDENT_QUEUE",
  );
});

test("CUDA PAN preset restores the complete profile and CPU default", async ({
  page,
}) => {
  await page.locator("#pg-user-preset-select").selectOption("pan_cuda_hybrid");
  await expect(page.locator("#pg-neuron-backend")).toHaveValue("cuda_pan");
  await expect(page.locator("#pg-neurons")).toHaveValue("256");
  await expect(page.locator("#pg-sandbox-enabled")).toBeChecked();
  await page
    .locator("#pg-user-preset-select")
    .selectOption("pan_full_balanced");
  await expect(page.locator("#pg-neuron-backend")).toHaveValue("cpu");
});


test("Playground exposes controlled MHRN integration transfer", async ({
  page,
}) => {
  const panel = page.locator("#pg-mhrn-integration");
  await expect(panel).toBeVisible();
  await expect(panel).toContainText("MHRN Integration");
  await expect(panel).toContainText("Neural I/O Contracts");
  await expect(panel).toContainText("Neural I/O Codecs");
  await expect(panel).toContainText("Neural I/O Area Adapter");
  await expect(panel).toContainText("Structural Approval / Barrier");
  await expect(panel).toContainText("Wave 6 · Structural-Approval-Draft");
  await expect(panel).toContainText("Learning / Synapse Semantics");
  await expect(panel).toContainText("Wave 7 · Learning-Contract-Draft");

  const verify = panel.locator('[data-pg-transfer="neural_io_contracts"]');
  await expect(verify).toBeVisible();
  await verify.click();
  await expect(page.locator("#pg-mhrn-integration-state")).toContainText(
    "same_contract_object",
  );
  await expect(page.locator("#pg-mhrn-integration-state")).toContainText(
    "INTEGRATED",
  );

  const codecs = panel.locator('[data-pg-transfer="neural_io_codecs"]');
  await codecs.click();
  await expect(page.locator("#pg-mhrn-integration-state")).toContainText(
    "same_codec_function",
  );
  await expect(page.locator("#pg-mhrn-integration-state")).toContainText(
    "INTEGRATED",
  );

  const adapter = panel.locator('[data-pg-transfer="neural_io_adapter"]');
  await adapter.click();
  await expect(page.locator("#pg-mhrn-integration-state")).toContainText(
    "network_area_adapter_contract",
  );
  await expect(page.locator("#pg-mhrn-integration-state")).toContainText(
    "INTEGRATED",
  );
});


test("wrapped CUDA diagnostic publishes actual status and refreshes receipts", async ({page}) => {
  await selectRoute(page, "playground", "cuda");
  const badge=page.locator('[data-pg-run-status][data-for="pg-cuda-parity-state"]');
  await expect(badge).toContainText("PENDING");
  let requests=0;
  await page.route("**/api/playground/cuda/status", async route=>{
    requests++;
    await route.fulfill({json:{ptxas_available:true,cuda_driver_available:true,diagnostic_history:{status:"empty",records:[]},provenance:{git_commit:"fixture"}}});
  });
  await page.route("**/api/playground/cuda/smoke", route=>route.fulfill({json:{passed:true,gpu_repeat_exact:true,parity:{passed:true},run_evidence:{persistence_status:"persisted",artifact_url:"/api/playground/cuda/diagnostics/fixture",provenance:{git_commit:"fixture"}}}}));
  await page.locator("#pg-cuda-smoke").click();
  await expect(badge).toHaveAttribute("data-status","passed");
  await expect(badge).toContainText("PASSED");
  await expect(badge.getByRole("link",{name:"JSON-Artefakt"})).toBeVisible();
  await expect.poll(()=>requests).toBeGreaterThan(0);
});
