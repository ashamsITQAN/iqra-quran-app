from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True)
    pg=cx.new_page(); pg.on('pageerror',lambda e:print('ERR',step,e.stack[:600]))
    step='load'; pg.goto('http://localhost:8767/#p4'); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(900)
    for p in (1,2,50,77,604,176,4):
        step=p; pg.evaluate(f"location.hash='#p{p}'"); pg.reload(); pg.wait_for_selector('.art svg'); pg.wait_for_timeout(900)
    step='full'; pg.click('#full-open'); pg.wait_for_timeout(900)
    step='word'; pg.locator('.art g.word').nth(20).click(force=True); pg.wait_for_timeout(900)
    b.close()
