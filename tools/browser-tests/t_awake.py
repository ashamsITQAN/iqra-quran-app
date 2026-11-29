from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':390,'height':800},device_scale_factor=2,is_mobile=True,has_touch=True); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(e.stack[:400]))
    pg.add_init_script("window.__wl=[];Object.defineProperty(navigator,'wakeLock',{value:{request:async t=>{window.__wl.push(t);return {addEventListener(){},release:async()=>window.__wl.push('released')}}}})")
    pg.goto('http://localhost:8767/?tour#p4'); pg.wait_for_selector('#tour:not([hidden])',timeout=15000); pg.click('#tour-skip')
    pg.click('#set-open'); pg.wait_for_timeout(400); pg.locator('#set-awake').scroll_into_view_if_needed(); pg.check('#set-awake'); pg.wait_for_timeout(300)
    print('lock',pg.evaluate("window.__wl"),pg.inner_text('#awake-note')); pg.screenshot(path='/home/claude/tools/set-awake.png')
    pg.uncheck('#set-awake'); pg.wait_for_timeout(200); print('lock',pg.evaluate("window.__wl"))
    pg.click('#tour-app'); pg.wait_for_selector('#tour:not([hidden])',timeout=5000); print('tour again:',pg.inner_text('#tour-n'),'settings open',pg.evaluate("document.querySelector('#settings').classList.contains('open')"))
    pg.click('#tour-skip'); pg.click('#set-open'); pg.wait_for_timeout(300); pg.click('#tour-ts'); pg.wait_for_selector('#tour:not([hidden])',timeout=5000); print('ts tour:',pg.inner_text('#tour-text')[:30],errs)
    b.close()
