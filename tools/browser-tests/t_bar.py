from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for w in (320,360,390):
        cx=b.new_context(viewport={'width':w,'height':760},device_scale_factor=2,is_mobile=True,has_touch=True); pg=cx.new_page()
        pg.goto('http://localhost:8767/#p3'); pg.wait_for_selector('g.word .hit'); pg.evaluate("document.querySelector('#sync-chip').hidden=false"); pg.wait_for_timeout(300)
        print(w,pg.evaluate("[...document.querySelectorAll('.bar .btn')].map(b=>{const r=b.getBoundingClientRect();return [b.id,Math.round(r.left),Math.round(r.right)]})"))
        pg.screenshot(path=f'/home/claude/tools/bar-{w}.png',clip={'x':0,'y':0,'width':w,'height':60})
    b.close()
