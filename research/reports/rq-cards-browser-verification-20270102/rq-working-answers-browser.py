from pathlib import Path
import json
from playwright.sync_api import sync_playwright
from src.research.registry import ResearchRegistry
from src.research.catalog_status import question_facets

root=Path(r'F:\MHRN\research')
static=Path.cwd()/'src/dashboard/static'
qa=Path(r'C:\Users\T_hei\MHRN-Alpha7-Git-QA-20270101\overnight-qa-20270101')
rows=question_facets(root,ResearchRegistry(root/'registry').load_all())
qs=[x for x in rows if x['id'] in ('RQ-GEN-001','RQ-TEMP-002','RQ-CNS-116','RQ-DET-001','RQ-EVAL-006','RQ-EVAL-002')]
assert len(qs)==6 and next(x for x in qs if x['id']=='RQ-GEN-001')['answer_state']=='bounded_data_candidate'
errors=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    page=browser.new_page(viewport={'width':390,'height':844})
    def route(r):
        from urllib.parse import urlparse
        path=urlparse(r.request.url).path
        if path=='/':
            r.fulfill(content_type='text/html',body='<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"><link rel="stylesheet" href="/frontend/styles/experiment-lab.css"></head><body><main class="experiment-lab-panel"><section id="workflow-research-results" class="research-catalog-results"></section></main></body></html>');return
        file=(static/path.lstrip('/')).resolve()
        if not file.is_relative_to(static.resolve()) or not file.is_file():
            r.abort();return
        r.fulfill(content_type='text/css' if file.suffix=='.css' else 'text/javascript',body=file.read_bytes())
    page.route('http://catalog-answer.test/**',route);page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://catalog-answer.test/')
    page.evaluate("""async questions=>{const {ExperimentWorkflowPanel}=await import('/experiment-workflow.js'); const panel=Object.create(ExperimentWorkflowPanel.prototype);Object.assign(panel,{elements:{},hypotheses:[],protocols:[],questions});panel._renderResearchCatalog();}""",qs)
    g=page.locator('[data-rq-id="RQ-GEN-001"]');assert '97,57 %' in g.inner_text() and 'Vorläufige DATA-Antwort' in g.inner_text() and 'menschliche Review offen' in g.inner_text() and 'kein EVID' in g.inner_text() and 'menschlicher Quellreview dokumentiert' not in g.inner_text()
    assert 'EVID-2026-20' in page.locator('[data-rq-id="RQ-TEMP-002"]').inner_text()
    assert 'Noch keine belastbare Antwort' in page.locator('[data-rq-id="RQ-CNS-116"]').inner_text()
    det=page.locator('[data-rq-id="RQ-DET-001"]').inner_text(); assert 'Begrenzte Arbeitsantwort' in det and 'Begrenzte Autorinterpretation dokumentiert' in det and '20/20' in det
    e18=page.locator('[data-rq-id="RQ-EVAL-006"]').inner_text(); assert 'Historischer EVID-18-Umfang' in e18 and 'keine neue Freigabe' in e18
    ev2=page.locator('[data-rq-id="RQ-EVAL-002"]').inner_text(); assert 'AI-DATA-Arbeitsantwort' in ev2 and '78,5%' in ev2.replace('78,5 %','78,5%') and 'fachliche Review offen' in ev2
    fits=page.evaluate("()=>[...document.querySelectorAll('.research-rq-answer')].every(e=>e.scrollWidth<=e.clientWidth+1&&e.getBoundingClientRect().right<=innerWidth)")
    assert fits and not errors,(fits,errors)
    page.screenshot(path=str(qa/'rq-working-answers-mobile.png'),full_page=True)
    page.set_viewport_size({'width':1440,'height':900})
    page.screenshot(path=str(qa/'rq-working-answers-desktop.png'),full_page=True)
    out={'classification':'ENGINEERING_BROWSER_QA_ONLY','actual_research_question':qs,'mobile_fits':fits,'page_errors':errors,'passed':True}
    (qa/'rq-working-answers-browser.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Actual Research data and bounded working answers visibly separated from reviewed EVID and unknown; 390px mobile pass')
    browser.close()
