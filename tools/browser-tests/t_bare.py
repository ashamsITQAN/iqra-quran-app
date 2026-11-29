from playwright.sync_api import sync_playwright
def tap(pg,x,y,ms=60):
    pg.evaluate("""([x,y,ms])=>{const el=document.elementFromPoint(x,y);const o={bubbles:true,cancelable:true,composed:true,clientX:x,clientY:y,pointerId:1,pointerType:'touch',isPrimary:true};
      el.dispatchEvent(new PointerEvent('pointerdown',o));window.__t=[el,o,ms];}""",[x,y,ms])
    pg.wait_for_timeout(ms)
    pg.evaluate("()=>{const [el,o]=window.__t;el.dispatchEvent(new PointerEvent('pointerup',o));el.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,clientX:o.clientX,clientY:o.clientY}));}")
    pg.wait_for_timeout(350)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True); pg=cx.new_page(); pg.on('pageerror',lambda e:print('ERR',e.stack[:300]))
    pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
    pg.goto('http://localhost:8767/#p181'); pg.evaluate("localStorage.clear();localStorage.setItem('iqra-presshint','3')"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(600)
    h0=pg.evaluate("document.querySelector('#stage').clientHeight"); print('pager visible',pg.is_visible('.pager'),'stage',h0,'pad',pg.evaluate("getComputedStyle(document.querySelector('.pager')).paddingBottom"))
    tap(pg,195,400); print('after tap on ink: pager',pg.is_visible('.pager'),'bare',pg.evaluate("document.body.classList.contains('bare')"),'toast',pg.inner_text('#toast') if pg.is_visible('#toast') else '-')
    pg.wait_for_timeout(500); h1=pg.evaluate("document.querySelector('#stage').clientHeight"); print('stage grew',h1>h0,h1)
    pg.screenshot(path='/tmp/bare.png')
    tap(pg,195,400); print('tap again: pager',pg.is_visible('.pager'))
    # long press must still open content, not toggle
    pg.evaluate("""()=>{const el=document.querySelector('g.word .hit');const r=el.getBoundingClientRect();const o={bubbles:true,cancelable:true,composed:true,clientX:r.x+r.width/2,clientY:r.y+r.height/2,pointerId:2,pointerType:'touch',isPrimary:true};el.dispatchEvent(new PointerEvent('pointerdown',o));window.__p=[el,o];}""")
    pg.wait_for_timeout(700); pg.evaluate("()=>{const[el,o]=window.__p;el.dispatchEvent(new PointerEvent('pointerup',o));}"); pg.wait_for_timeout(700)
    print('long press -> sheet',pg.evaluate("document.querySelector('#sheet').classList.contains('open')"),'pager',pg.is_visible('.pager'))
    tap(pg,195,200); print('tap closes sheet',not pg.evaluate("document.querySelector('#sheet').classList.contains('open')"),'pager still',pg.is_visible('.pager'))
    # persistence
    tap(pg,195,400); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(500); print('after reload bare',pg.evaluate("document.body.classList.contains('bare')"),'pager',pg.is_visible('.pager'))
    # buttons still work
    pg.click('#idx-open'); pg.wait_for_timeout(400); print('index opens',pg.evaluate("document.querySelector('#index').classList.contains('open')")); pg.click('#idx-close')
    b.close()
