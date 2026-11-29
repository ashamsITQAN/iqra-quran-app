import time
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for name,vp in (('p360',{'width':360,'height':740}),('desk',{'width':1300,'height':850})):
        cx=b.new_context(viewport=vp); pg=cx.new_page(); pg.on('pageerror',lambda e:print('ERR',e.stack[:400]))
        pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
        now=int(time.time()*1000)
        notes={'ayah:2:3':{'t':'نص','title':'عنوان','tags':['تدبر'],'page':2,'surah':2,'u':now,'c':now}}
        pg.goto('http://localhost:8767/#p2'); pg.evaluate("n=>{localStorage.clear();localStorage.setItem('iqra-notes',JSON.stringify(n));localStorage.setItem('iqra-marks',JSON.stringify({read:{key:'2:20',page:4,t:Date.now()}}))}",notes); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(400)
        pg.evaluate("const a=window.__iqra.act();const t=Date.now()-3600e3;a.s[t]={t:t,d:540,k:'r',r:[[7,18]],w:0,j:0,f:[]};a.kh.last=18;a.kh.t=1;")
        bar=pg.evaluate("(()=>{const bs=[...document.querySelectorAll('.bar .btn')].filter(x=>x.getClientRects().length);return {n:bs.length,minL:Math.min(...bs.map(x=>x.getBoundingClientRect().left)),maxR:Math.max(...bs.map(x=>x.getBoundingClientRect().right)),w:innerWidth,sw:document.documentElement.scrollWidth}})()"); print(name,'bar',bar)
        pg.screenshot(path=f'/tmp/me-bar-{name}.png',clip={'x':0,'y':0,'width':vp['width'],'height':60})
        pg.click('#idx-open'); pg.wait_for_timeout(300); print(' index tabs',[x.inner_text() for x in pg.query_selector_all('#idx-tabs button') if x.is_visible()],len(pg.query_selector_all('#idx-list li'))); pg.click('#idx-close')
        pg.click('#me-open'); pg.wait_for_timeout(700); print(' me tabs',[x.inner_text() for x in pg.query_selector_all('#ac-tabs button')]); pg.screenshot(path=f'/tmp/me-home-{name}.png')
        pg.click('#ac-body .card h4 .btn >> nth=0'); pg.wait_for_timeout(300); print(' ->',pg.get_attribute('#ac-tabs button[aria-selected=true]','data-v'))
        pg.click('.chips button >> nth=0'); pg.wait_for_timeout(300); print(' goals',len(pg.query_selector_all('.goal')))
        for v in ['log','khatma','hifz','stats','marks','notes']:
            pg.click(f'#ac-tabs button[data-v={v}]'); pg.wait_for_timeout(350); print('  ',v,len(pg.inner_text('#ac-body')))
        pg.click('#ac-body .chips button >> nth=1'); pg.wait_for_timeout(300); print(' tag filter ok', pg.is_visible('#ac-body .gform select'))
        pg.click('#ac-body li:not(.card) button'); pg.wait_for_timeout(700); print(' open note -> sheet', pg.evaluate("document.querySelector('#sheet').classList.contains('open')"))
        cx.close()
    b.close()
