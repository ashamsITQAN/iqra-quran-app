import json
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':390,'height':760},accept_downloads=True); pg=cx.new_page(); pg.on('pageerror',lambda e:print('ERR',e.stack[:400]))
    pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
    pg.goto('http://localhost:8767/'); pg.evaluate("localStorage.clear()"); pg.goto('http://localhost:8767/'); pg.wait_for_selector('g.word .hit'); print('first open',pg.evaluate('location.hash'))
    pg.goto('http://localhost:8767/#p77'); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(300)
    pg.goto('about:blank'); pg.goto('http://localhost:8767/'); pg.wait_for_selector('g.word .hit'); print('reopen without hash ->',pg.evaluate('location.hash'))
    pg.goto('about:blank'); pg.goto('http://localhost:8767/#p5'); pg.wait_for_selector('g.word .hit'); print('link #p5 ->',pg.evaluate('location.hash'))
    pg.evaluate("localStorage.setItem('iqra-hzsets',JSON.stringify([{name:'س١',r1:9}]));localStorage.setItem('iqra-theme','dark');localStorage.setItem('iqra-qlkey','SECRET');localStorage.setItem('iqra-fanar-token','TOK')")
    pg.reload(); pg.wait_for_selector('g.word .hit'); pg.click('#set-open'); pg.click('#set-tabs button[data-v=mine]')
    with pg.expect_download() as d: pg.click('#mine-save')
    path=d.value.path(); j=json.load(open(path)); print('prefs keys',sorted(j['prefs'].keys())); assert 'qlkey' not in j['prefs'] and 'fanar-token' not in j['prefs']
    pg.evaluate("localStorage.clear()"); pg.goto('http://localhost:8767/#p9'); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.click('#set-open'); pg.click('#set-tabs button[data-v=mine]')
    pg.set_input_files('#mine-file',path); pg.wait_for_timeout(600); print('note:',pg.inner_text('#mine-note')); pg.wait_for_timeout(2500); pg.wait_for_selector('g.word .hit')
    print('after restore theme',pg.evaluate("localStorage.getItem('iqra-theme')"),'hzsets',pg.evaluate("localStorage.getItem('iqra-hzsets')"))
    b.close()
