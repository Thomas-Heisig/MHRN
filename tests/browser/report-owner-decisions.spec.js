import { test, expect } from '@playwright/test';
import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';

test('report-level decisions show history separately with no canonical review controls',async({page})=>{
  const modulePath=resolve('src/dashboard/static/frontend/report-owner-decisions.js');
  const writes=[];
  page.on('request',req=>{if(req.method()!=='GET')writes.push(req.url());});
  await page.route('http://report-fixture.test/**',async route=>{
    const path=new URL(route.request().url()).pathname;
    if(path==='/')return route.fulfill({contentType:'text/html',body:'<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1"><section id="reports" style="overflow-wrap:anywhere"></section>'});
    if(path==='/module.js')return route.fulfill({contentType:'text/javascript',body:await readFile(modulePath)});
    return route.abort();
  });
  await page.setViewportSize({width:390,height:844});
  await page.goto('http://report-fixture.test/');
  await page.evaluate(async()=>{
    const {renderReportOwnerDecisions}=await import('/module.js');
    window.showReports=receipt=>renderReportOwnerDecisions(document.getElementById('reports'),receipt);
    window.showReports({status:'byte_verified',packet_count:1,event_count:2,items:[{packet_id:'FIXTURE',title:'Fixture <img src=x>',packet_path:'reports/fixture.json',packet_sha256:'a'.repeat(64),events:[{kind:'owner-sighting',decision:'Sighted fixture',recorded_at:'earlier',record_sha256:'b'.repeat(64)},{kind:'owner-interpretation',decision:'Accepted fixture',recorded_at:'later',scope:'Scope only',prior_sighting_bound:true,record_sha256:'c'.repeat(64)}]}]});
  });
  const panel=page.locator('#reports');
  await expect(panel).toContainText('1 Berichtspakete · 2');
  await panel.locator('summary').focus();await page.keyboard.press('Enter');
  await expect(panel).toContainText('Nur Sichtung · kein wissenschaftliches Urteil');
  await expect(panel).toContainText('Begrenzte Berichtsauslegung akzeptiert');
  await expect(panel).toContainText('Historie bewahrt');
  await expect(panel.locator('img,button,form')).toHaveCount(0);
  expect(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.evaluate(()=>window.showReports({status:'invalid',items:[{title:'should not appear'}]}));
  await expect(panel).toContainText('Registerprüfung fehlgeschlagen');
  await expect(panel).not.toContainText('should not appear');
  await page.evaluate(()=>window.showReports(null));
  await expect(panel).toContainText('Register nicht verfügbar');
  expect(writes).toEqual([]);
});

test('actual review inbox exposes read-only empty state alongside existing counters',async({page})=>{
  const writes=[];
  page.on('request',req=>{if(['POST','PUT','PATCH','DELETE'].includes(req.method()))writes.push(req.url());});
  await page.goto('http://127.0.0.1:4174/#mhrn/review/inbox');
  const panel=page.locator('#report-owner-decisions');
  await expect(panel).toBeVisible();
  await expect(panel).toContainText('Keine geprüften Berichtentscheidungen vorhanden');
  await expect(page.locator('#review-open-count')).toHaveText(/^\d+$/);
  await expect(page.locator('#review-completed-count')).toHaveText(/^\d+$/);
  await expect(panel.locator('button,form')).toHaveCount(0);
  expect(writes).toEqual([]);
});
