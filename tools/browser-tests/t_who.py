from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':1300,'height':850}); pg=cx.new_page(); pg.on('pageerror',lambda e:print('ERR',e.stack[:400]))
    pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
    pg.goto('http://localhost:8767/?who#p2'); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(500)
    pg.click('g.word[data-word-key="2:3:2"] .hit'); pg.wait_for_timeout(500); pg.get_by_role('tab',name='تعليقاتي').click(); pg.wait_for_timeout(300)
    pg.click('.mynote textarea'); pg.wait_for_timeout(400); print('asked',pg.evaluate("document.querySelector('#whoami').classList.contains('open')")); pg.screenshot(path='/tmp/who.png')
    pg.fill('#who-name','أحمد شمس'); pg.click('#who-ok'); pg.wait_for_timeout(400)
    print('closed',not pg.evaluate("document.querySelector('#whoami').classList.contains('open')"),'focus back',pg.evaluate("document.activeElement.tagName"))
    pg.keyboard.type('تدبر تجريبي'); pg.wait_for_timeout(700); pg.click('.mynote .ntitle'); pg.wait_for_timeout(300); print('asked again?',pg.evaluate("document.querySelector('#whoami').classList.contains('open')"))
    print(pg.evaluate("localStorage.getItem('iqra-author')"), '| notes', pg.evaluate("Object.keys(JSON.parse(localStorage.getItem('iqra-notes')))"))
    b.close()
