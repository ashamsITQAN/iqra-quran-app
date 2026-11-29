from playwright.sync_api import sync_playwright
import time
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':390,'height':760},is_mobile=True,has_touch=True); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(e.stack[:300]))
    pg.goto('http://localhost:8767/#p4'); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(800)
    cdp=cx.new_cdp_session(pg)
    def touch(t,x,y): cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':x,'y':y}]})
    pg.evaluate("window.__log=[];window.__t0=0;(function f(){const s=document.querySelector('#spread'),cs=getComputedStyle(s);if(window.__t0)window.__log.push([Math.round(performance.now()-window.__t0),location.hash,cs.transform==='none'?0:Math.round(new DOMMatrix(cs.transform).e),(+cs.opacity).toFixed(2),cs.animationName,!!s.querySelector('g.word')]);requestAnimationFrame(f)})()")
    touch('touchStart',80,400)
    for i in range(1,9): touch('touchMove',80+25*i,400); pg.wait_for_timeout(20)
    pg.evaluate("window.__t0=performance.now()"); touch('touchEnd',0,0); pg.wait_for_timeout(900)
    log=pg.evaluate("window.__log"); out=[]; last=None
    for r in log:
        k=tuple(r[1:])
        if k!=last: out.append(r); last=k
    for r in out[:40]: print(r)
    print(errs)
    b.close()
