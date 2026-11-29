from playwright.sync_api import sync_playwright
def tap(pg,x,y,ms=60):
    pg.evaluate("""([x,y])=>{const el=document.elementFromPoint(x,y);const o={bubbles:true,cancelable:true,composed:true,clientX:x,clientY:y,pointerId:1,pointerType:'touch',isPrimary:true};el.dispatchEvent(new PointerEvent('pointerdown',o));window.__t=[el,o];}""",[x,y])
    pg.wait_for_timeout(ms)
    pg.evaluate("()=>{const [el,o]=window.__t;el.dispatchEvent(new PointerEvent('pointerup',o));el.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,clientX:o.clientX,clientY:o.clientY}));}")
    pg.wait_for_timeout(400)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for name,vp,touch in (('phone',{'width':390,'height':760},True),('desk',{'width':1300,'height':850},False)):
        cx=b.new_context(viewport=vp,has_touch=touch,is_mobile=touch); pg=cx.new_page(); pg.on('pageerror',lambda e:print('ERR',e.stack[:300]))
        pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
        pg.goto('http://localhost:8767/#p3'); pg.evaluate("localStorage.clear();localStorage.setItem('iqra-apptour','1');localStorage.setItem('iqra-presshint','3')"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(900)
        print(name,'bar:',pg.evaluate("[...document.querySelectorAll('.bar>button')].filter(b=>b.getClientRects().length).map(b=>b.id+'@'+Math.round(b.getBoundingClientRect().left))"))
        print(' dock visible:',pg.evaluate("getComputedStyle(document.querySelector('#dock')).opacity"),'| no pager at foot:',pg.evaluate("!document.querySelector('body>nav.pager')"))
        if touch:
            tap(pg,195,400); print(' after tap dock:',pg.evaluate("getComputedStyle(document.querySelector('#dock')).opacity"), pg.evaluate("[...document.querySelectorAll('#dock button')].map(b=>b.innerText.trim())"))
        pg.screenshot(path=f'/tmp/lay-{name}.png')
        pg.click('#find-open'); pg.wait_for_timeout(500)
        print(' find panel h:',pg.evaluate("Math.round(document.querySelector('#find').getBoundingClientRect().height)"),'| page visible under:',pg.evaluate("document.querySelector('#find').getBoundingClientRect().bottom < innerHeight"))
        pg.fill('#slider','300'); pg.dispatch_event('#slider','input'); pg.wait_for_timeout(120); print(' where while dragging:',pg.inner_text('#where'))
        pg.wait_for_timeout(900); print(' page now:',pg.evaluate("location.hash"))
        pg.screenshot(path=f'/tmp/find-{name}.png')
        pg.select_option('#to-surah','18'); pg.wait_for_timeout(900); print(' surah jump ->',pg.evaluate("location.hash"),'find closed',pg.evaluate("document.querySelector('#find').hidden"))
        pg.click('#find-open'); pg.wait_for_timeout(300); pg.click('#idx-open'); pg.wait_for_timeout(500); print(' index opens:',pg.evaluate("document.querySelector('#index').classList.contains('open')"))
        cx.close()
    b.close()
