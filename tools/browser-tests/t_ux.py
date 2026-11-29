from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':390,'height':760}); pg=cx.new_page(); pg.on('pageerror',lambda e:print('ERR',e.stack[:400]))
    pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
    pg.goto('http://localhost:8767/#p2'); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(300)
    pg.click('#find-open')
    for q in ['الكهف','سورة يس','١٥','جزء 30','حزب ٧','صفحة 300','بقر','الرحمن الرحيم']:
        pg.fill('#q',q); pg.wait_for_timeout(700)
        print(q,'|',pg.inner_text('#find-info'),'|',[x.inner_text().replace('\n',' / ') for x in pg.query_selector_all('#results li.place')][:5], len(pg.query_selector_all('#results li')))
    pg.fill('#q','الكهف'); pg.wait_for_timeout(600); pg.click('#results li.place button'); pg.wait_for_timeout(900); print('after click',pg.evaluate('location.hash'))
    pg.click('#find-open'); pg.wait_for_timeout(200); print('recent',pg.inner_text('#find-recent')); pg.screenshot(path='/tmp/find.png'); pg.click('#find-close')
    # presets
    pg.click('#hifz-open'); pg.wait_for_timeout(800)
    pg.fill('#hz-r1','9'); pg.dispatch_event('#hz-r1','change'); pg.fill('#hz-set-name','مراجعة سريعة'); pg.click('#hz-set-save'); pg.wait_for_timeout(200)
    pg.fill('#hz-r1','2'); pg.dispatch_event('#hz-r1','change'); pg.fill('#hz-set-name','حفظ جديد'); pg.click('#hz-set-save')
    pg.select_option('#hz-set','0'); pg.wait_for_timeout(300); print('preset applied r1=',pg.input_value('#hz-r1'),'opts',pg.evaluate("[...document.querySelector('#hz-set').options].map(o=>o.text)"),'del visible',pg.is_visible('#hz-set-del'))
    pg.screenshot(path='/tmp/hz.png'); pg.click('#hz-set-del'); print('after del',pg.evaluate("[...document.querySelector('#hz-set').options].map(o=>o.text)")); pg.click('#hz-close')
    # continue
    pg.evaluate("const a=window.__iqra.act();a.s['1000']={t:Date.now()-5000,d:60,k:'h',r:[[7,9]],w:0,j:0,f:[]};a.kh.last=292;a.kh.t=1;")
    pg.click('#ts-go'); pg.wait_for_timeout(300); pg.click('#ts-act'); pg.wait_for_timeout(700); print('go:',pg.inner_text('.ac-go')); pg.screenshot(path='/tmp/acgo.png'); pg.click('.ac-go'); pg.wait_for_timeout(900); print('hash',pg.evaluate('location.hash'),'activity open',pg.evaluate("document.querySelector('#activity').classList.contains('open')"))
    b.close()
