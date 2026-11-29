from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for name,vp in (('iphone',{'width':390,'height':760}),('small',{'width':360,'height':640}),('land',{'width':760,'height':390})):
        cx=b.new_context(viewport=vp,has_touch=True,is_mobile=True); pg=cx.new_page(); pg.on('pageerror',lambda e:print('ERR',e.stack[:300]))
        pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
        pg.goto('http://localhost:8767/#p3'); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(900)
        print(name,pg.evaluate("""(()=>{const g=s=>{const e=document.querySelector(s);if(!e)return null;const r=e.getBoundingClientRect();return {t:Math.round(r.top),b:Math.round(r.bottom),h:Math.round(r.height),w:Math.round(r.width)}};
          const H=innerHeight;const sl=g('#slider');return {H,pager:g('.pager'),slider:sl,sliderUp:sl?H-sl.b:null,prev:g('#prev'),prevUp:H-g('#prev').b,lastLine:(()=>{const ls=document.querySelectorAll('.page .art svg g.line');const l=ls[ls.length-1];return l?Math.round(l.getBoundingClientRect().bottom):null})(),lines:document.querySelectorAll('.page .art svg g.line').length}})()"""))
        pg.screenshot(path=f'/tmp/pg-{name}.png')
        cx.close()
    b.close()
