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
    page.locator("#native-example").click()
    page.locator("#native-editor").wait_for(state="visible")
    assert page.get_by_role("button",name="+ Neuron",exact=True).is_visible()
    page.locator("#validate").click()
    page.wait_for_function("!document.getElementById('native-run').disabled")
    page.locator("#native-run").click()
    page.locator("#native-view").wait_for(state="visible")
    page.wait_for_function("document.getElementById('native-raw').textContent.includes('trace_sha256')")
    r=json.loads(page.locator("#native-raw").text_content())
    assert r["spike_count"]==2 and r["ticks"][0]["spikes"]==["0"] and r["ticks"][1]["spikes"]==["1"]
    assert page.locator("#native-graph circle").count()==2
    assert page.locator("#native-graph line").count()==1
    page.locator("#native-tick").fill("2")
    assert "2 / 8" in page.locator("#native-time").inner_text()
    assert not page.locator("#json-panel").evaluate("el=>el.open")
    page.locator("#native-expand").click()
    assert page.locator("#native-expand").get_attribute("aria-expanded")=="true"
    page.screenshot(path=str(qa/"native-preview-desktop-17f9444f.png"),full_page=True)
    page.locator("#native-expand").click()
    page.get_by_role("button",name="+ Neuron",exact=True).click()
    page.get_by_role("button",name="+ Synapse",exact=True).click()
    draft=json.loads(page.locator("#draft").input_value())["regions"][0]["settings"]
    assert draft["n_neurons"]==3 and len(draft["external"])==24 and len(draft["sources"])==2 and draft["offsets"]==[0,0,1,2],draft
    weight=page.get_by_role("spinbutton",name="K0 Gewicht",exact=True)
    weight.fill("0")
    weight.press("Tab")
    assert json.loads(page.locator("#draft").input_value())["regions"][0]["settings"]["weights"][0]==0
    assert page.locator("#native-run").is_disabled()
    page.locator("#validate").click()
    page.wait_for_function("!document.getElementById('native-run').disabled")
    page.locator("#native-run").click()
    page.wait_for_function("JSON.parse(document.getElementById('native-raw').textContent).neuron_ids.length===3")
    r2=json.loads(page.locator("#native-raw").text_content())
    assert r2["spike_count"]==1 and r2["ticks"][1]["spikes"]==[],r2
    page.get_by_role("button",name="Plastizität hinzufügen",exact=True).click()
    plan=json.loads(page.locator("#draft").input_value())["regions"][0]["settings"]
    assert plan["synapses"]["stdp"] and len(plan["rewards"])==8
    page.get_by_role("spinbutton",name="Reward",exact=True).fill("0.5")
    page.get_by_role("spinbutton",name="Reward",exact=True).press("Tab")
    assert json.loads(page.locator("#draft").input_value())["regions"][0]["settings"]["rewards"][0]==0.5
    page.locator("#validate").click()
    page.wait_for_function("!document.getElementById('native-run').disabled")
    page.locator("#native-run").click()
    page.wait_for_function("JSON.parse(document.getElementById('native-raw').textContent).effective.synapses!==null")
    r3=json.loads(page.locator("#native-raw").text_content())
    assert r3["ticks"][0]["reward"]==0.5 and r3["edges"][0]["eligibility"] is not None
    page.set_viewport_size({"width":390,"height":844})
    page.wait_for_timeout(300)
    dimensions=page.evaluate("({viewport:document.documentElement.clientWidth,document:document.documentElement.scrollWidth})")
    page.screenshot(path=str(qa/"native-preview-mobile-17f9444f.png"),full_page=True)
    assert dimensions["document"]<=dimensions["viewport"]+2,dimensions
    assert not errors,errors
    result={"classification":"ENGINEERING_BROWSER_QA_ONLY","source":"17f9444f","two_cell_spikes":r["spike_count"],"edited_three_cell_spikes":r2["spike_count"],"plastic_preview_reward":r3["ticks"][0]["reward"],"trace_sha256":[r["trace_sha256"],r2["trace_sha256"],r3["trace_sha256"]],"mobile":dimensions,"page_errors":errors,"passed":True}
    (qa/"native-browser-17f9444f.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result,indent=2))
    browser.close()
