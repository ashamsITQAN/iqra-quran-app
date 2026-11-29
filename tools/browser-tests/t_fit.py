from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for vw in [(390,760),(412,915),(360,640)]:
        cx=b.new_context(viewport={'width':vw[0],'height':vw[1]},device_scale_factor=2,has_touch=True,is_mobile=True)
        pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto('http://localhost:8767/#p4'); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(900)
        info=lambda: pg.evaluate("(()=>{const a=document.querySelector('.art').getBoundingClientRect(),p=document.querySelector('.page').getBoundingClientRect(),s=document.querySelector('#stage').getBoundingClientRect();const ws=[...document.querySelectorAll('g.word')].map(g=>g.getBoundingClientRect());return {art:[Math.round(a.width),Math.round(a.height)],page:[Math.round(p.top),Math.round(p.bottom)],stage:[Math.round(s.top),Math.round(s.bottom)],ink:[Math.round(Math.min(...ws.map(r=>r.left))),Math.round(Math.max(...ws.map(r=>r.right))),Math.round(Math.min(...ws.map(r=>r.top))),Math.round(Math.max(...ws.map(r=>r.bottom)))],sw:document.documentElement.scrollWidth,fit:document.body.classList.contains('fit')}})()")
        print(vw,info()); pg.screenshot(path=f'/home/claude/tools/fit-{vw[0]}.png')
        if vw[0]==390:
            for p in (1,2,50,77,604,176):
                pg.evaluate(f"location.hash='#p{p}'"); pg.reload(); pg.wait_for_selector('.art svg'); pg.wait_for_timeout(900); print(' p',p,info()['art'],info()['ink']); pg.screenshot(path=f'/home/claude/tools/fit-p{p}.png')
            pg.evaluate("location.hash='#p4'"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(700)
        pg.click('#full-open'); pg.wait_for_timeout(900); print(' full',info()); pg.screenshot(path=f'/home/claude/tools/fit-{vw[0]}-full.png')
        pg.locator('g.word').nth(20).click(force=True); pg.wait_for_timeout(600); print(' sheet',pg.evaluate("document.querySelector('#sheet').classList.contains('open')"),errs)
        cx.close()
    b.close()
