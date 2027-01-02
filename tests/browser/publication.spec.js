import { test, expect } from '@playwright/test';
import { selectRoute } from './routes.js';

test.use({ baseURL: 'http://127.0.0.1:4174' });

for (const port of [4174, 4175]) {
 for (const popup of [true, false]) {
  test(`publication ${port} ${popup ? "popup" : "inline"}: current v1.8 and frozen v1.5 remain separately reachable`, async ({ page }) => {
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.goto(`http://127.0.0.1:${port}/`);
    await expect(page.locator('#mhrn-primary-navigation')).toBeVisible();
    await selectRoute(page, 'files', 'browse');
    await page.locator('#fm-popup-toggle').setChecked(popup);
    await page.getByRole('button', { name: 'Abhandlung lesen', exact: true }).click();
    const viewer = page.locator(popup ? '#fm-dialog-viewer' : '#fm-viewer');
    await expect(viewer).toBeVisible();
    await expect(viewer).toHaveAttribute('data-render-state', 'ready');
    await expect(viewer).toContainText('Edition 1.8');
    await viewer.locator('[data-file-path="publications/2026-09-17_recursive-epistemics_v1.8/MANUSCRIPT.md"]').first().click();
    await expect(viewer).toHaveAttribute('data-render-state', 'ready');
    await expect(viewer.locator('a[href="#part-ii"]')).toBeVisible();
    const toc = popup ? page.locator('#fm-toc-panel .fm-toc') : viewer.locator('.fm-inline-toc .fm-toc');
    await expect(toc).toBeVisible();
    const beforeHash = await page.evaluate(() => location.hash);
    await viewer.locator('a[href="#part-ii"]').click();
    await expect(viewer.locator('#part-ii + h2')).toBeFocused();
    await expect(viewer.locator('#part-ii + h2')).toBeInViewport();
    expect(await page.evaluate(() => location.hash)).toBe(beforeHash);
    if (popup) await page.locator("#fm-dialog-close").click();

    const currentApiResponse = await page.request.get(`http://127.0.0.1:${port}/api/publication/current`);
    const currentApiText = await currentApiResponse.text();
    expect(currentApiResponse.ok(), currentApiText).toBeTruthy();
    const currentApi = JSON.parse(currentApiText);
    expect(currentApi.edition).toBe('1.8');
    expect(currentApi.entrypoint_path).toContain('v1.8/MANUSCRIPT.md');
    expect(currentApi.document_title).toContain('Rekursive Epistemik');
    expect(currentApi.content).toContain('## Inhaltsverzeichnis');
    expect(currentApi.content).toContain('Teil XI');
    expect(currentApi.content).toContain('# Anhang — Quellen und Vorarbeiten');
    expect(currentApi.chapters).toHaveLength(11);
    expect(currentApi.papers.map(item => item.label)).toEqual(expect.arrayContaining([
      'MHRN Research Software Paper',
      'Topology & Propagation Dynamics',
      'Recursive Epistemics Methods Paper',
    ]));
    expect(currentApi.attachments.map(item => item.path)).toEqual(expect.arrayContaining([
      expect.stringContaining('CONTENT_INTEGRATION.md'),
      expect.stringContaining('RESEARCH_REGISTER.md'),
      expect.stringContaining('SOURCE_INDEX.md'),
      expect.stringContaining('REFERENCES.md'),
      expect.stringContaining('manifest.json'),
    ]));
    expect(currentApi.history.map(item => item.label)).toEqual(expect.arrayContaining([
      'Aktuelle Arbeitsfassung',
      'Frozen empirical baseline',
      'Vorgänger 1.7',
    ]));

    await page.evaluate(() => window.MHRNWorkspaceArchitecture?.selectRoute?.('publication', 'reader'));
    await expect(page.locator('body')).toHaveAttribute('data-current-area', 'publication');
    const publicationPanel = page.locator('#publication-panel');
    await expect(publicationPanel).toBeVisible();
    await page.evaluate(() => window.MHRNWorkspaceArchitecture?.selectRoute?.('publication', 'openscience'));
    const portalLinks = page.locator('.publication-network-links');
    await expect(portalLinks).toBeVisible();
    await expect(portalLinks.locator('[data-portal="orcid"]')).toHaveAttribute('href', 'https://orcid.org/0009-0002-9589-1872');
    await expect(portalLinks.locator('[data-portal="osf"]')).toHaveAttribute('href', 'https://osf.io/user/p34uq');
    await expect(portalLinks.locator('[data-portal="osf"]')).toContainText('Autorenprofil');
    await expect(portalLinks.locator('[data-portal="zenodo"]')).toHaveAttribute('href', 'https://zenodo.org/badge/latestdoi/1335973891');
    await expect(page.locator('.publication-network-links__doi img')).toHaveAttribute('src', 'https://zenodo.org/badge/1335973891.svg');
    await expect(portalLinks.locator('[data-portal="hf-source"]')).toHaveAttribute('href', 'https://huggingface.co/ThomasHeisig/MHRN');
    await expect(portalLinks.locator('[data-portal="hf-space"]')).toHaveAttribute('href', 'https://huggingface.co/spaces/ThomasHeisig/MHRN-Space');
    await expect(portalLinks.locator('[data-portal="hf-data"]')).toHaveAttribute('href', 'https://huggingface.co/datasets/ThomasHeisig/MHRN-Research-Data');
    await page.evaluate(() => window.MHRNWorkspaceArchitecture?.selectRoute?.('publication', 'paper'));
    const paperPanel = page.locator('#publication-paper-panel');
    await expect(paperPanel).toBeVisible();
    await expect(paperPanel.locator('[data-paper-file]')).toHaveCount(currentApi.papers.length);
    await paperPanel.locator('[data-paper-file]').first().click();
    await expect(page.locator('#fm-viewer-dialog')).toBeVisible();
    await expect(page.locator('#fm-dialog-viewer')).toHaveAttribute('data-render-state','ready');
    await expect(page.locator('body')).toHaveAttribute('data-current-area','publication');
    await expect(page.locator('body')).toHaveAttribute('data-current-route','paper');
    await page.locator('#fm-dialog-close').click();
    await expect(paperPanel).toBeVisible();
    await expect(paperPanel).toContainText('MHRN Research Software Paper');
    await expect(paperPanel).toContainText('Topology & Propagation Dynamics');
    await expect(paperPanel).toContainText('Recursive Epistemics Methods Paper');

    await page.evaluate(() => window.MHRNWorkspaceArchitecture?.selectRoute?.('publication', 'reader'));
    await expect(publicationPanel).toBeVisible();
    const readerLink = publicationPanel.locator('[data-pub-reader-link]').first();
    await expect(readerLink).toBeVisible();
    const readerPath = await readerLink.getAttribute('data-pub-reader-link');
    expect(readerPath).toBeTruthy();
    expect(readerPath).toContain('.md');

    const prefix = `http://127.0.0.1:${port}/api/files/preview/`;
    const catalogue = JSON.parse((await (await page.request.get(prefix + encodeURIComponent('publications/catalog.json') + '?source=research')).json()).content);
    const current = catalogue.publications.filter(item => item.current);
    expect(current).toHaveLength(1);
    expect(current[0].version).toBe('1.8');
    expect(current[0].edition_status).toBe('current_wip');
    expect(current[0].authority).toBe('interpretation_only_work_in_progress');
    expect(current[0].automatic_evidence_promotion).toBe(false);
    expect(current[0].entrypoint).toContain('v1.8/MANUSCRIPT.md');
    expect(current[0].predecessor).toBe('PUB-RECURSIVE-EPISTEMICS-20260915-V1.7');
    expect(current[0].inherits_empirical_edition).toBe('PUB-RECURSIVE-EPISTEMICS-20260913-V1.5');

    const currentManuscript = await page.request.get(prefix + encodeURIComponent(current[0].entrypoint) + '?source=research');
    expect(currentManuscript.ok()).toBeTruthy();
    const currentDescriptor = await currentManuscript.json();
    expect(typeof currentDescriptor.truncated).toBe('boolean');
    expect(currentDescriptor.read_only).toBe(true);
    expect(currentDescriptor.editable).toBe(false);

    const currentRaw = await page.request.get(
      `http://127.0.0.1:${port}/api/files/raw/${encodeURIComponent(current[0].entrypoint)}?source=research`,
    );
    expect(currentRaw.ok()).toBeTruthy();
    const currentRawText = await currentRaw.text();
    expect(currentRawText).toContain('Edition 1.8');
    expect(currentRawText).toContain('Frozen 1.5');
    expect(currentRawText).toContain('Stage 6');

    const currentManifest = JSON.parse((await (await page.request.get(prefix + encodeURIComponent(current[0].manifest) + '?source=research')).json()).content);
    expect(currentManifest.version).toBe('1.8');
    expect(currentManifest.edition_status).toBe('current_wip');
    expect(currentManifest.viewer_entrypoint).toBe('MANUSCRIPT.md');
    expect(currentManifest.historical_data_modified).toBe(false);
    expect(currentManifest.accepted_evidence).toBe(false);
    expect(currentManifest.automatic_evidence_promotion).toBe(false);
    expect(currentManifest.semantic_completeness_certified).toBe(false);

    const frozen = catalogue.publications.find(item => item.id === catalogue.frozen_empirical_baseline);
    expect(frozen.version).toBe('1.5');
    expect(frozen.edition_status).toBe('frozen_empirical_baseline');
    const base = frozen.snapshot + '/';
    const manifest = JSON.parse((await (await page.request.get(prefix + encodeURIComponent(base + 'manifest.json') + '?source=research')).json()).content);
    expect(manifest.section_count).toBe(69);
    expect(manifest.accepted_evidence).toBe(false);
    for (const name of manifest.section_order) {
      const response = await page.request.get(prefix + encodeURIComponent(base + name) + '?source=research');
      expect(response.ok(), name).toBeTruthy();
      const descriptor = await response.json();
      expect(descriptor.truncated, name).toBe(false);
      expect(descriptor.read_only, name).toBe(true);
      expect(descriptor.editable, name).toBe(false);
    }

    const frozenPointer = await page.request.get(prefix + encodeURIComponent('publications/FROZEN_V1.5.md') + '?source=research');
    expect(frozenPointer.ok()).toBeTruthy();
    expect((await frozenPointer.json()).content).toContain('Frozen empirical baseline');

    const historical = JSON.parse((await (await page.request.get(prefix + encodeURIComponent('publications/reader/manifest.json') + '?source=research')).json()).content);
    expect(historical.section_count).toBe(46);
    for (const section of historical.sections) {
      const response = await page.request.get(prefix + encodeURIComponent(`publications/reader/${section.path}`) + '?source=research');
      const descriptor = await response.json();
      expect(descriptor.truncated, section.path).toBe(false);
      expect(descriptor.read_only, section.path).toBe(true);
      expect(descriptor.content, section.path).toContain('Inhaltsuebersicht');
    }

    const write = await page.request.put(`http://127.0.0.1:${port}/api/files/document/` + encodeURIComponent(current[0].entrypoint) + '?source=research', {
      data: { action: 'write', content: 'unauthorized change', expected_sha256: 'invalid' },
    });
    expect(write.status()).toBe(403);
    expect(errors).toEqual([]);
  });
 }
}


for (const port of [4174, 4175]) {
  test(`publication ${port}: imprint/legal and plain-language subtabs expose public release identity`, async ({ page }) => {
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.goto(`http://127.0.0.1:${port}/`);

    const response = await page.request.get(`http://127.0.0.1:${port}/api/publication/imprint`);
    expect(response.ok()).toBeTruthy();
    const imprint = await response.json();
    expect(imprint.provider.name).toBe('Thomas Heisig');
    expect(imprint.project.short_name).toBe('MHRN');
    expect(imprint.project.orcid).toContain('0009-0002-9589-1872');
    expect(imprint.read_only).toBe(true);
    expect(imprint.public_internet_ready).toBe(false);
    expect(imprint.missing_required_fields).toEqual([]);
    expect(imprint.public_release_ready).toBe(true);
    expect(JSON.stringify(imprint)).toContain('t_heisig@gmx.de');
    expect(JSON.stringify(imprint)).not.toContain('news@thomas-heisig.de');

    await page.evaluate(() => window.MHRNWorkspaceArchitecture?.selectRoute?.('publication', 'imprint'));
    await expect(page.locator('body')).toHaveAttribute('data-current-area', 'publication');
    await expect(page.locator('#publication-imprint-panel')).toBeVisible();
    await expect(page.locator('#publication-imprint-panel')).toContainText(/Impressum|Legal Information|Legal Notice/);
    await expect(page.locator('#publication-imprint-panel')).toContainText('Thomas Heisig');
    await expect(page.locator('#publication-imprint-panel')).toContainText('Wolffsheide 10');
    await expect(page.locator('#publication-imprint-panel')).toContainText('t_heisig@gmx.de');
    await expect(page.locator('#publication-imprint-panel')).toContainText('Hosting-Datenschutz offen');

    await page.evaluate(() => window.MHRNWorkspaceArchitecture?.selectRoute?.('publication', 'overview'));
    await expect(page.locator('#publication-simple-panel')).toBeVisible();
    await expect(page.locator('#publication-simple-panel')).toContainText(/MHRN/);
    await expect(page.locator('#publication-simple-panel')).toContainText('methodischen Forschungsgegenstands');
    await expect(page.locator('#publication-simple-panel')).toContainText('unabhängige externe Replikation');
    await expect(page.locator('#publication-imprint-panel')).toContainText('0009-0002-9589-1872');

    await page.evaluate(() => window.MHRNWorkspaceArchitecture?.selectRoute?.('publication', 'reader'));
    await expect(page.locator('#publication-panel')).toBeVisible();
    await expect(page.locator('#publication-imprint-panel')).toBeHidden();
    expect(errors).toEqual([]);
  });
}

for (const switchSource of [false, true]) {
  test(`publication shortcut opens while directory data is pending (${switchSource ? 'switch source' : 'same source'})`, async ({ page }) => {
    let releaseDirectory;
    const directoryPending = new Promise(resolve => { releaseDirectory = resolve; });
    let held = 0;
    await page.route(/\/api\/files\/(tree|statistics)(\?|$)/, async route => {
      held += 1;
      await directoryPending;
      await route.continue().catch(() => {});
    });
    try {
      await page.goto('/');
      await selectRoute(page, 'files', 'browse');
      if (switchSource) {
        await page.locator('.fm-source-btn[data-source="docs"]').click();
      }
      await expect.poll(() => held).toBeGreaterThanOrEqual(switchSource ? 3 : 1);
      await page.locator('#fm-popup-toggle').setChecked(false);
      await page.getByRole('button', { name: 'Abhandlung lesen', exact: true }).click();
      const viewer = page.locator('#fm-viewer');
      await expect(viewer).toHaveAttribute('data-render-state', 'ready');
      await expect(viewer).toContainText('Edition 1.8');
      await expect(page.locator('.fm-source-btn[data-source="research"]')).toHaveClass(/active/);
      releaseDirectory();
      await expect(page.locator('#fm-tree')).toContainText('publications');
      await expect(viewer).toHaveAttribute('data-render-state', 'ready');
    } finally {
      releaseDirectory();
      await page.unrouteAll({ behavior: 'wait' });
    }
  });
}


test("all eleven release cards and the actual manuscript index navigate to their exact parts", async ({ page }) => {
  await page.goto("http://127.0.0.1:4174/");
  const parts = ["i","ii","iii","iv","v","vi","vii","viii","ix","x","xi"];
  for (const part of parts) {
    await selectRoute(page, "release", "publication");
    await page.locator(`[data-scientific-work-part="part-${part}"]`).click();
    await expect(page.locator("body")).toHaveAttribute("data-current-route", "reader");
    const heading=page.locator(`[data-pub-explicit-anchor="part-${part}"] + h1`);
    await expect(heading).toBeFocused();
    await expect(heading).toBeInViewport();
    await expect(page.locator(".pub-reader-part-index a")).toHaveCount(11);
  }
  await page.locator('.pub-reader-part-index [data-pub-anchor="part-i"]').click();
  await expect(page.locator('[data-pub-explicit-anchor="part-i"] + h1')).toBeFocused();
  await page.locator('#pub-reader-article [data-pub-anchor="part-viii"]').click();
  await expect(page.locator('[data-pub-explicit-anchor="part-viii"] + h1')).toBeFocused();
  await expect(page.locator("body")).toHaveAttribute("data-current-route", "reader");
});
