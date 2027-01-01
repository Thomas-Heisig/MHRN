import {test, expect} from '@playwright/test';
import {selectLabStage} from './routes.js';

test('prospective precision protocol loads exact frozen inputs, pending authority, and scoped supervisor display without starting',async({page})=>{
  const writes=[];
  page.on('request',req=>{if(['POST','PATCH','PUT','DELETE'].includes(req.method()))writes.push(req.url());});
  await page.goto('http://127.0.0.1:4174/');
  await selectLabStage(page,'question');
  await page.locator('#workflow-research-search').fill('RQ-EVAL-007');
  await expect(page.locator('[data-rq-id="RQ-EVAL-007"]')).toContainText('FREIGABE AUSSTEHEND');
  await page.locator('[data-rq-id="RQ-EVAL-007"]').click();
  await page.locator('#workflow-research-detail-use').click();
  await expect(page.locator('#workflow-protocol')).toHaveValue('brian2_precision_diagnostic_v2');
  await expect(page.locator('#workflow-seeds')).toHaveValue(Array.from({length:12},(_,i)=>930301+i).join(','));
  await expect(page.locator('#workflow-ticks')).toHaveValue('1000');
  await expect(page.locator('#workflow-seeds')).toBeDisabled();
  await expect(page.locator('#workflow-ticks')).toBeDisabled();
  await expect(page.locator('#workflow-hypothesis')).toHaveValue('H-EVAL-007-A');
  await expect(page.locator('#workflow-contract-eligibility')).toHaveText('LOKALE EINMALFREIGABE AUSSTEHEND');
  await expect(page.locator('#workflow-contract-content')).toContainText('nicht zusätzlich gestartet');
  const result=await page.evaluate(async()=>{
    const {resourceRecordText}=await import('/frontend/modules/experiment-resources.js');
    return resourceRecordText({status:'supervised_condition_samples',conditions:{first:{status:'completed',elapsed_seconds:3,peak_sampled_rss:1073741824},second:{status:'failed',elapsed_seconds:0,peak_sampled_rss:0}}});
  });
  expect(result).toContain('Protokollgebundene CPU-Prozessbaum-Supervision');
  expect(result).toContain('Wandzeit 3 s');
  expect(result).toContain('1 GiB');
  expect(result).toContain('RSS-Stichprobenmaximum Nicht erfasst');
  expect(result).toContain('keine Evidenz');
  expect(writes).toEqual([]);
});
