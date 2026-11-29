from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for name,vp in (('phone',{'width':390,'height':760}),('desk',{'width':1200,'height':800})):
        cx=b.new_context(viewport=vp); pg=cx.new_page(); pg.on('pageerror',lambda e:print('ERR',e.stack[:300]))
        pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
        pg.goto('http://localhost:8767/#p2'); pg.evaluate("localStorage.clear();localStorage.setItem('iqra-apptour','1')"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(500)
        pg.evaluate("const a=window.__iqra.act();const t=Date.now()-3600e3;a.s[t]={t:t,d:540,k:'r',r:[[7,18]],w:0,j:0,f:[]};a.kh.last=18;a.kh.t=1;")
        pg.click('#me-open'); pg.wait_for_timeout(700); print(name,'tabs',[x.inner_text() for x in pg.query_selector_all('#ac-tabs button')])
        pg.click('#ac-tabs button[data-v=goals]'); pg.wait_for_timeout(300)
        for i in range(2): pg.click(f'.chips button >> nth={i}'); pg.wait_for_timeout(150)
        pg.click('#ac-tabs button[data-v=home]'); pg.wait_for_timeout(300); print(' goals',len(pg.query_selector_all('.goal')),'| carry on:',pg.inner_text('#ac-body .card .btn.main')[:40])
        for v in ['log','khatma','hifz','stats','marks','notes']:
            pg.click(f'#ac-tabs button[data-v={v}]'); pg.wait_for_timeout(300)
        print(' all tabs ok')
        cx.close()
    b.close()
