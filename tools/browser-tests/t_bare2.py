from playwright.sync_api import sync_playwright
def tap(pg,x,y,ms=60):
    pg.evaluate("""([x,y])=>{const el=document.elementFromPoint(x,y);const o={bubbles:true,cancelable:true,composed:true,clientX:x,clientY:y,pointerId:1,pointerType:'touch',isPrimary:true};el.dispatchEvent(new PointerEvent('pointerdown',o));window.__t=[el,o];}""",[x,y])
    pg.wait_for_timeout(ms)
    pg.evaluate("()=>{const [el,o]=window.__t;el.dispatchEvent(new PointerEvent('pointerup',o));el.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,clientX:o.clientX,clientY:o.clientY}));}")
    pg.wait_for_timeout(350)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True); pg=cx.new_page(); pg.on('pageerror',lambda e:print('ERR',e.stack[:300]))
    pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
    pg.goto('http://localhost:8767/#p181'); pg.evaluate("localStorage.clear();localStorage.setItem('iqra-presshint','3')"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(600)
    print('pad',pg.evaluate("getComputedStyle(document.querySelector('.pager')).paddingBottom"),'| buttons bottom gap',pg.evaluate("innerHeight-document.querySelector('#next').getBoundingClientRect().bottom"))
    tap(pg,195,400); print('hidden',not pg.is_visible('.pager'))
    pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(500); print('after reload: bare',pg.evaluate("document.body.classList.contains('bare')"),'pager',pg.is_visible('.pager'))
    pg.screenshot(path='/tmp/bare2.png')
    tap(pg,195,400); print('back',pg.is_visible('.pager'))
    # a swipe must not toggle
    pg.evaluate("""()=>{const el=document.querySelector('#stage');const mk=(t,x)=>new PointerEvent(t,{bubbles:true,cancelable:true,clientX:x,clientY:400,pointerId:3,pointerType:'touch',isPrimary:true});el.dispatchEvent(mk('pointerdown',300));el.dispatchEvent(mk('pointermove',200));el.dispatchEvent(mk('pointermove',80));el.dispatchEvent(mk('pointerup',80));}""")
    pg.wait_for_timeout(900); print('after swipe: pager',pg.is_visible('.pager'),'page',pg.evaluate('location.hash'))
    b.close()
