from playwright.sync_api import sync_playwright
from pathlib import Path
import json
qa=Path(r'C:\Users\T_hei\MHRN-Alpha7-Git-QA-20270101\overnight-qa-20270101')
errors=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    page=browser.new_page(viewport={"width":1440,"height":920})
    page.on("pageerror",lambda e: errors.append(str(e)));page.on("dialog",lambda d:d.accept())
    page.goto("http://127.0.0.1:52446/network-configurator-preview.html",wait_until="networkidle")
    page.locator("#regions .card").first.wait_for();page.locator("#hidden-example").click();page.locator("#hidden-plasticity-scope").wait_for();assert page.locator("#hidden-plasticity-scope").input_value()=="all"
    draft=json.loads(page.locator("#draft").input_value());draft["regions"][0]["settings"].update(seed=12345,learning=True,scalar=1,weights=[60.0]*128+[100.0]*96)
    page.locator("#draft").fill(json.dumps(draft));page.locator("#apply").click();page.locator("#validate").click();page.wait_for_function("!document.getElementById('native-run').disabled");page.locator("#native-run").click();page.wait_for_function("(()=>{try{return JSON.parse(document.getElementById('native-raw').textContent).plastic_edge_count===224}catch(e){return false}})()")
    full=json.loads(page.locator("#native-raw").text_content());assert full["weight_updates"]==56 and len(full["edges"])==224
    page.locator("#hidden-plasticity-scope").select_option("output_only");assert json.loads(page.locator("#draft").input_value())["regions"][0]["settings"]["plasticity_scope"]=="output_only";assert page.locator("#native-run").is_disabled()
    page.get_by_text("[fixiert]",exact=False).first.wait_for();page.locator("#validate").click();page.wait_for_function("!document.getElementById('native-run').disabled");page.locator("#native-run").click();page.wait_for_function("(()=>{try{return JSON.parse(document.getElementById('native-raw').textContent).plastic_edge_count===96}catch(e){return false}})()")
    masked=json.loads(page.locator("#native-raw").text_content());assert masked["weight_updates"]==24 and masked["ticks"]==full["ticks"];assert masked["effective"]["plasticity_scope"]=="output_only" and masked["resolved_sha256"]!=full["resolved_sha256"]
    assert all(not e["native_plasticity_enabled"] and e["initial_weight"]==e["final_weight"] for e in masked["edges"][:128]);assert all(e["native_plasticity_enabled"] for e in masked["edges"][128:]);assert masked["next_episode_state"]["weights"][128:]==full["next_episode_state"]["weights"][128:]
    assert page.locator("#native-graph circle").count()==38 and page.locator("#native-graph line").count()==224;assert masked["scientific_evidence"] is False
    page.locator("#native-expand").click();page.screenshot(path=str(qa/"mask-desktop-08f8cae2.png"),full_page=True);page.locator("#native-expand").click();page.locator("#hidden-next").click();s2=json.loads(page.locator("#draft").input_value())["regions"][0]["settings"];assert s2["episode"]==1 and s2["weights"]==masked["next_episode_state"]["weights"] and s2["plasticity_scope"]=="output_only"
    page.set_viewport_size({"width":390,"height":844});page.wait_for_timeout(200);dims=page.evaluate("({viewport:document.documentElement.clientWidth,document:document.documentElement.scrollWidth})");page.screenshot(path=str(qa/"mask-mobile-08f8cae2.png"),full_page=True);assert dims["document"]<=dims["viewport"]+2,dims;assert not errors,errors
    out={"classification":"ENGINEERING_BROWSER_QA_ONLY","source":"08f8cae2549ebd67ecfcd768f8bf5d20e8908c28","seed":12345,"actual_neurons":38,"actual_edges":224,"all_plastic_updates":56,"masked_updates":24,"fixed_edges":128,"plastic_edges":96,"same_ticks":True,"scope_persisted":True,"trace_sha256":[full["trace_sha256"],masked["trace_sha256"]],"mobile":dims,"page_errors":errors,"passed":True};(qa/"mask-browser-08f8cae2.json").write_text(json.dumps(out,indent=2),encoding="utf-8");print(json.dumps(out,indent=2));browser.close()