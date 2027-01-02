import { test, expect } from '@playwright/test';
import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';

// Contract-only test: no simulator, no private files and no scientific runs.
test('central Research joins only explicit IDs and separates all review categories', async ({page}) => {
  const responses = {
    '/api/experiment/workflow/catalog': {questions:[{id:'RQ-1',label:'Question 1',status:'open',answer_summary:'Bounded DATA',evidence_ids:[]}],hypotheses:[]},
    '/api/research/experiments': {experiments:[{id:'EXP-1',path:'experiments/EXP-1',manifest:{research_questions:['RQ-1'],experiment_status:'completed',results:{protocol:'Test',run_count:2},artifacts:{raw_run_index:'DATA/runs_index.json'}}}]},
    '/api/research/experiments/archive': {experiments:[{experiment_id:'EXP-OLD',archived:true,canonical_path:'experiments/EXP-OLD'}]},
    '/api/research/experiment-series': {series:[]},
    '/api/research/reviews': {open:1,completed:1,items:[{experiment_id:'EXP-1',research_question_id:'RQ-1',artifact_path:'experiments/EXP-1/review_request.json'}],completed_items:[{experiment_id:'EXP-OLD',review_status:'rejected',review_path:'experiments/EXP-OLD/review.json.human-review.json'}],local_data_reviews:{status:'verified',items:[{experiment_id:'DATA-1',owner_decision:{decision:'approved',status:'accepted',decision_path:'reports/data/decision.json'}}]},report_owner_decisions:{status:'byte_verified',items:[{packet_id:'OLD-PACKET',title:'Prior interpretation',packet_path:'reports/old/packet.json',events:[]}]}},
    '/api/research/ai-reports': {reports:[]},
    '/api/research/external-review': {available:true,status:'pending',instrument_id:'review-1'},
  };
  await page.route('http://research-fixture.test/**',async route=>{
    const path=new URL(route.request().url()).pathname;
    if(path==='/')return route.fulfill({contentType:'text/html',body:'<!DOCTYPE html><body data-current-area="science"><main data-area-overview="science"></main></body>'});
    if(path==='/central-research.js')return route.fulfill({contentType:'text/javascript',body:await readFile(resolve('src/dashboard/static/frontend/central-research.js'))});
    if(Object.hasOwn(responses,path))return route.fulfill({json:responses[path]});
    return route.abort();
  });
  await page.clock.install();
  await page.goto('http://research-fixture.test/');
  await page.evaluate(async()=>{ const {initCentralResearch}=await import('/central-research.js'); initCentralResearch((a,r)=>{window.lastRoute=[a,r]}); });
  const panel=page.locator('#central-research');
  await expect(panel).toContainText('Bounded DATA');
  await panel.getByRole('button',{name:'Verknüpfte aktive Experimente'}).click();
  await expect(panel.locator('#central-research-results')).toContainText('EXP-1');
  await expect(panel.locator('[data-review-file="experiments/EXP-1/DATA/runs_index.json"]')).toHaveCount(1);
  await panel.locator('#central-research-search').fill('');
  await panel.locator('#central-research-category').selectOption('reviews');
  await expect(panel.locator('#central-research-results')).toContainText('EXP-1');
  await panel.locator('#central-research-category').selectOption('archived_reviews');
  await expect(panel.locator('#central-research-results')).toContainText('EXP-OLD');
  await expect(panel.locator('#central-research-results')).toContainText('rejected');
  await panel.locator('#central-research-category').selectOption('local');
  await expect(panel.locator('#central-research-results')).toContainText('DATA-1');
  await expect(panel.locator('#central-research-results')).not.toContainText('EXP-OLD');
  await panel.locator('#central-research-category').selectOption('owner');
  await expect(panel.locator('#central-research-results')).toContainText('OLD-PACKET');
  await panel.getByRole('button',{name:'Review Inbox (Prüfung)'}).click();
  expect(await page.evaluate(()=>window.lastRoute)).toEqual(['review','inbox']);
  responses['/api/research/reviews'].report_owner_decisions.items.push({packet_id:'NEW-PACKET',title:'New registered decision',packet_path:'reports/new/packet.json',events:[]});
  await page.clock.fastForward(61000);
  await expect(panel.locator('#central-research-results')).toContainText('NEW-PACKET');
  await expect(panel.locator('#central-research-category')).toHaveValue('owner');
});