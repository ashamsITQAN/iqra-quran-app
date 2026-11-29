from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':667,'height':375}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8767/#p3'); pg.evaluate("localStorage.setItem('iqra-mode','auto');localStorage.setItem('iqra-touch','ayah')"); pg.reload(); pg.wait_for_selector('g.word'); pg.wait_for_timeout(1200)
    print('pager in bar',pg.evaluate("document.querySelector('.pager').parentElement.tagName"), 'no h-overflow',pg.evaluate("document.documentElement.scrollWidth<=innerWidth"), pg.evaluate("document.querySelector('header.bar').scrollWidth<=document.querySelector('header.bar').clientWidth"))
    pg.locator('g.ayah-mark[data-ayah-key="2:7"]').first.click(force=True); pg.wait_for_timeout(1000)
    q="(()=>{const s=document.querySelector('#sheet').getBoundingClientRect(),k=[...document.querySelector('#sh-body').children].map(c=>[c.className.split(' ')[0],Math.round(c.getBoundingClientRect().width),c.clientHeight,c.scrollHeight]);return [Math.round(s.width),Math.round(s.height),k,document.querySelector('#sheet').scrollWidth<=document.querySelector('#sheet').clientWidth]})()"
    print(pg.evaluate(q)); pg.screenshot(path='/home/claude/tools/land2-sheet.png')
    for i in range(pg.locator('#tabs button').count()):
        pg.locator('#tabs button').nth(i).click(); pg.wait_for_timeout(500); print(pg.locator('#tabs button').nth(i).inner_text(), pg.evaluate(q)[2:])
    pg.locator('#levels button').nth(1).click(); pg.wait_for_timeout(500); print('surah level',pg.evaluate(q)[2:])
    pg.keyboard.press('Escape')
    pg.set_viewport_size({'width':375,'height':667}); pg.wait_for_timeout(900)
    print('portrait: pager parent',pg.evaluate("document.querySelector('.pager').parentElement.tagName+' prev:'+document.querySelector('.pager').previousElementSibling.id"), pg.evaluate("document.querySelector('.art svg').getBoundingClientRect().width|0"), pg.evaluate("getComputedStyle(document.querySelector('#slider')).display"))
    pg.locator('g.ayah-mark[data-ayah-key="2:7"]').first.click(force=True); pg.wait_for_timeout(800); print('portrait sheet display',pg.evaluate("getComputedStyle(document.querySelector('#sheet')).display"))
    print(errs); b.close()
