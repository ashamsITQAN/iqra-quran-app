from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=b.new_page(viewport={'width':1200,'height':850}); errs=[]; pg.on('pageerror',lambda e:errs.append(e.stack[:300]))
    pg.goto('http://localhost:8767/#p4'); pg.evaluate("localStorage.setItem('iqra-lang','fr')"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(500)
    pg.locator('.art g.word[data-word-key="2:20:5"]').click(force=True); pg.wait_for_timeout(1200)
    print('tabs',pg.inner_text('#tabs').replace('\n',' | ')[:200]); print('subs hidden',pg.evaluate("document.querySelector('#subtabs').hidden"),'selects in sheet',pg.evaluate("document.querySelectorAll('#sheet select').length")); print(pg.inner_text('#sh-body')[:160].replace('\n',' '))
    pg.keyboard.press('Escape'); pg.click('#set-open'); pg.wait_for_timeout(300); pg.click('#set-tabs [data-v="content"]'); pg.wait_for_timeout(300)
    print('lang row visible',pg.evaluate("!!document.querySelector('#set-lang-row').getClientRects().length"),'lang',pg.evaluate("localStorage.getItem('iqra-lang')"),errs)
    b.close()
