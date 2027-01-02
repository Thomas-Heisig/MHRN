import { test, expect } from '@playwright/test';
import { compareReleaseVersions, publishedSoftware, releaseLinks, percentScore } from '../../src/dashboard/static/frontend/core/release-presentation.js';

test('release history numeric order and published links do not promote the candidate', () => {
  const entry=(n) => ({version:`0.6.0-alpha.${n}`,status:'released',publication_state:{github_release:'published',github_tag:`v0.6.0-alpha.${n}`,zenodo:'published_verified',doi:`10.5281/zenodo.${n}`}});
  const candidate={version:'0.7.0-alpha.1',status:'release_candidate',publication_state:entry(11).publication_state};
  const oldTag={...entry(99),historical_tag_only:true};
  const rows=[entry(10),entry(6),candidate,entry(9),oldTag];
  expect(rows.slice(0,4).sort(compareReleaseVersions).map(r=>r.version)).toEqual(['0.6.0-alpha.6','0.6.0-alpha.9','0.6.0-alpha.10','0.7.0-alpha.1']);
  expect(publishedSoftware(rows).version).toBe('0.6.0-alpha.10');
  expect(releaseLinks(candidate)).toEqual({});
  expect(releaseLinks(oldTag)).toEqual({});
  expect(releaseLinks(entry(10)).doi).toBe('https://doi.org/10.5281/zenodo.10');
  expect(percentScore(.733)).toBe('73.3%');
  expect(percentScore(null)).toBe('nicht bewertet');
});