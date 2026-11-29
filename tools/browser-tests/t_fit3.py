from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':390,'height':800},device_scale_factor=2,has_touch=True,is_mobile=True)
    pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8767/#p4'); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(900)
    pg.click('#full-open'); pg.wait_for_timeout(800); pg.screenshot(path='/home/claude/tools/fit3-full.png')
    pg.locator('.art g.word[data-word-key="2:20:5"]').click(force=True); pg.wait_for_timeout(1500); pg.screenshot(path='/home/claude/tools/fit3-sheet.png')
    print('quote svg',pg.evaluate("(()=>{const q=document.querySelector('#sheet svg');return q&&[q.getBoundingClientRect().width|0,q.getBoundingClientRect().height|0]})()"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    # landscape: back to the plain page
    pg.set_viewport_size({'width':800,'height':390}); pg.wait_for_timeout(700); print('landscape fit',pg.evaluate("document.body.classList.contains('fit')"),pg.evaluate("document.querySelector('.art svg').getAttribute('viewBox')"))
    pg.set_viewport_size({'width':390,'height':800}); pg.wait_for_timeout(700); print('portrait fit',pg.evaluate("document.body.classList.contains('fit')"),pg.evaluate("document.querySelector('.art svg').getAttribute('viewBox')"),errs)
    b.close()
