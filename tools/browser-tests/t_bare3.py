from playwright.sync_api import sync_playwright
def tap(pg,x,y,ms=60):
    pg.evaluate("""([x,y])=>{const el=document.elementFromPoint(x,y);const o={bubbles:true,cancelable:true,composed:true,clientX:x,clientY:y,pointerId:1,pointerType:'touch',isPrimary:true};el.dispatchEvent(new PointerEvent('pointerdown',o));window.__t=[el,o];}""",[x,y])
    pg.wait_for_timeout(ms)
    pg.evaluate("()=>{const [el,o]=window.__t;el.dispatchEvent(new PointerEvent('pointerup',o));el.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,clientX:o.clientX,clientY:o.clientY}));}")
    pg.wait_for_timeout(450)
INK="()=>{const a=document.querySelector('.page .art svg');const r=a.getBoundingClientRect();const ls=[...a.querySelectorAll('g.line')].map(l=>{const b=l.getBoundingClientRect();return [Math.round(b.top),Math.round(b.bottom)]});return {art:[Math.round(r.top),Math.round(r.bottom)],first:ls[0],last:ls[ls.length-1],n:ls.length,page:(()=>{const p=document.querySelector('.page').getBoundingClientRect();return [Math.round(p.top),Math.round(p.bottom)]})(),foot:(()=>{const f=document.querySelector('.page .foot').getBoundingClientRect();return [Math.round(f.top),Math.round(f.bottom),Math.round(f.height)]})(),pager:(()=>{const q=document.querySelector('.pager');const b=q.getBoundingClientRect();return [Math.round(b.top),Math.round(b.height),getComputedStyle(q).position,getComputedStyle(q).visibility]})()}}"
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True); pg=cx.new_page(); pg.on('pageerror',lambda e:print('ERR',e.stack[:300]))
    pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
    pg.goto('http://localhost:8767/#p3'); pg.evaluate("localStorage.clear();localStorage.setItem('iqra-presshint','3')"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(900)
    a=pg.evaluate(INK); print('shown ',a)
    pg.screenshot(path='/tmp/ov1.png')
    tap(pg,195,380); c=pg.evaluate(INK); print('hidden',c)
    print('SAME LINES:', a['first']==c['first'] and a['last']==c['last'] and a['art']==c['art'])
    pg.screenshot(path='/tmp/ov2.png')
    tap(pg,195,380); d=pg.evaluate(INK); print('back  ',d, 'same:',d['first']==a['first'] and d['last']==a['last'])
    print('bar covers foot:', d['pager'][0] <= d['foot'][0]+2 and d['last'][1] <= d['pager'][0])
    b.close()
