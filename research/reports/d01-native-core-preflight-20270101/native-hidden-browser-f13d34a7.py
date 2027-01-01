from playwright.sync_api import sync_playwright
from pathlib import Path
import json
qa=Path(r'C:\Users\T_hei\MHRN-Alpha7-Git-QA-20270101\overnight-qa-20270101')
errors=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    page=browser.new_page(viewport={"width":1440,"height":920})
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.on("dialog",lambda d:d.accept())
    page.goto("http://127.0.0.1:52445/network-configurator-preview.html",wait_until="networkidle")
    page.locator("#regions .card").first.wait_for()
    page.locator("#d01-live summary").click()
    page.wait_for_function("document.getElementById(\"d01-status\").textContent.includes(\"Noch nicht gestartet\")")
    assert page.locator("#d01-progress-bars progress").count()==0
    page.locator("#hidden-example").click()
    page.get_by_text("Echte Native-Core-Koinzidenzschicht",exact=True).wait_for()
    page.locator("#validate").click()
    page.wait_for_function("!document.getElementById('native-run').disabled")
    page.locator("#native-run").click()
    page.wait_for_function("document.getElementById('native-raw').textContent.includes('LOCAL_NATIVE_CORE_ENGINEERING_PREVIEW')")
    native=json.loads(page.locator("#native-raw").text_content())
    assert len(native["neurons"])==38 and len(native["edges"])==224 and native["hidden_counts"]==[0,4,0,0]
    assert page.locator("#native-graph circle").count()==38 and page.locator("#native-graph line").count()==224
    assert native["action"] is None and native["scientific_evidence"] is False
    assert page.get_by_role("button",name="Gewichte als Folgeepisode übernehmen").is_enabled()
    page.locator("#native-expand").click()
    page.screenshot(path=str(qa/"native-hidden-desktop-f13d34a7.png"),full_page=True)
    page.locator("#native-expand").click()
    page.get_by_role("button",name="Validierte Anfangsgewichte übernehmen").click()
    s=json.loads(page.locator("#draft").input_value())["regions"][0]["settings"]
    assert s["weights"]==native["effective"]["weights"]
    assert page.locator("#native-run").is_disabled()
    w=page.get_by_role("spinbutton",name="Core K0 Gewicht",exact=True)
    w.fill("61")
    w.press("Tab")
    assert json.loads(page.locator("#draft").input_value())["regions"][0]["settings"]["weights"][0]==61
    # Ensure second page edits use real index mapping.
    page.get_by_role("button",name="→",exact=True).click()
    assert page.get_by_role("spinbutton",name="Core K16 Gewicht",exact=True).is_visible()
    # Pure engineering case (supra-threshold readout) tests explicit post-commit reward.
    draft=json.loads(page.locator("#draft").input_value())
    draft["regions"][0]["settings"].update(learning=True,scalar=1,weights=[60.0]*128+[100.0]*96)
    page.locator("#draft").fill(json.dumps(draft))
    page.locator("#apply").click()
    page.locator("#validate").click()
    page.wait_for_function("!document.getElementById('native-run').disabled")
    page.locator("#native-run").click()
    page.wait_for_function("JSON.parse(document.getElementById('native-raw').textContent).post_commit_scalar===1")
    after=json.loads(page.locator("#native-raw").text_content())
    assert after["weight_updates"]>0 and all(t["reward"] is None for t in after["ticks"])
    page.locator("#hidden-next").click()
    s2=json.loads(page.locator("#draft").input_value())["regions"][0]["settings"]
    assert s2["episode"]==1 and s2["weights"]==after["next_episode_state"]["weights"]
    assert page.locator("#native-run").is_disabled()
    page.set_viewport_size({"width":390,"height":844})
    page.wait_for_timeout(200)
    dims=page.evaluate("({viewport:document.documentElement.clientWidth,document:document.documentElement.scrollWidth})")
    page.screenshot(path=str(qa/"native-hidden-mobile-f13d34a7.png"),full_page=True)
    assert dims["document"]<=dims["viewport"]+2,dims
    assert not errors,errors
    result={"classification":"ENGINEERING_BROWSER_QA_ONLY","source":"f13d34a7","native_neurons":38,"native_edges":224,"hidden_counts":native["hidden_counts"],"spike_count":native["spike_count"],"post_commit_scalar":after["post_commit_scalar"],"weight_updates":after["weight_updates"],"followup_episode":s2["episode"],"trace_sha256":[native["trace_sha256"],after["trace_sha256"]],"mobile":dims,"page_errors":errors,"passed":True}
    (qa/"native-hidden-browser-f13d34a7.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result,indent=2))
    browser.close()
