from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':390,'height':760},device_scale_factor=2,is_mobile=True,has_touch=True); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(e.stack[:300]))
    pg.add_init_script("const f=new EventTarget();f.height=760;f.width=390;f.offsetTop=0;f.scale=1;Object.defineProperty(window,'visualViewport',{value:f});window.__vv=f")
    pg.goto('http://localhost:8767/#p2'); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(400)
    pg.locator('.art g.word[data-word-key="2:3:2"]').click(force=True); pg.wait_for_timeout(900)
    pg.get_by_role('button',name='إبلاغ عن خطأ').click(); pg.wait_for_timeout(500)
    R=lambda s: pg.evaluate("s=>{const r=document.querySelector(s).getBoundingClientRect();return [Math.round(r.top),Math.round(r.bottom)]}",s)
    print('before',R('#report'))
    pg.evaluate("__vv.height=400;__vv.dispatchEvent(new Event('resize'))"); pg.wait_for_timeout(200)
    for sel in ('#rp-text','#rp-email','#rp-code'):
        if not pg.query_selector(sel): print('no',sel); continue
        pg.focus(sel); pg.wait_for_timeout(600); print(sel,'modal',R('#report'),'field',R(sel),'kb',pg.evaluate("document.body.classList.contains('kb')"))
    pg.screenshot(path='/home/claude/tools/kb.png',clip={'x':0,'y':0,'width':390,'height':400})
    pg.evaluate("document.activeElement.blur();__vv.height=760;__vv.dispatchEvent(new Event('resize'))"); pg.wait_for_timeout(500); print('after',R('#report'),pg.evaluate("document.body.classList.contains('kb')"),errs)
    b.close()
