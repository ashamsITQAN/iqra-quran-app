from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':900,'height':800}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8767/#p3'); pg.evaluate("localStorage.setItem('iqra-touch','ayah');localStorage.removeItem('iqra-ayat')"); pg.reload(); pg.wait_for_selector('g.word'); pg.wait_for_timeout(900)
    pg.locator('g.ayah-mark[data-ayah-key="2:7"]').first.click(force=True); pg.wait_for_timeout(1500)
    print(pg.evaluate("[...document.querySelectorAll('#sh-body .aq')].map(e=>e.textContent)"), pg.evaluate("document.querySelector('#sh-body p.text').textContent.includes('{7}')"))
    pg.locator('#sheet').screenshot(path='/home/claude/tools/ayat.png')
    pg.keyboard.press('Escape'); pg.evaluate("localStorage.setItem('iqra-ayat','0')"); pg.reload(); pg.wait_for_selector('g.word'); pg.wait_for_timeout(900)
    pg.locator('g.ayah-mark[data-ayah-key="2:7"]').first.click(force=True); pg.wait_for_timeout(1200)
    print('off:',pg.evaluate("document.querySelectorAll('#sh-body .aq').length"), errs); b.close()
