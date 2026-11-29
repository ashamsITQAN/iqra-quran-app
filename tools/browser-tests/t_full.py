from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for vw in [(1200,820),(390,760),(844,390)]:
        pg=b.new_page(viewport={'width':vw[0],'height':vw[1]}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto('http://localhost:8767/#p17'); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_selector('g.word'); pg.wait_for_timeout(1000)
        sz=lambda: pg.evaluate("(()=>{const s=document.querySelector('.art svg').getBoundingClientRect();return [Math.round(s.width),Math.round(s.height),document.querySelectorAll('.page:not(.blank)').length,document.querySelector('#stage').clientHeight,document.documentElement.scrollWidth<=innerWidth]})()")
        before=sz(); print(vw,'header fits',pg.evaluate("document.querySelector('header.bar').scrollWidth<=document.querySelector('header.bar').clientWidth"))
        pg.click('#full-open'); pg.wait_for_timeout(900); print(' before',before,'full',sz(),'bars hidden',not pg.is_visible('header.bar'), not pg.is_visible('.pager'))
        pg.click('#full-next'); pg.wait_for_timeout(120); print(' anim',pg.evaluate("document.querySelector('#spread').className"),'badge',pg.inner_text('#full-where'),pg.evaluate("location.hash"))
        pg.wait_for_timeout(900); pg.screenshot(path=f'/home/claude/tools/full-{vw[0]}.png')
        pg.locator('g.ayah-mark').first.click(force=True); pg.wait_for_timeout(500); print(' sheet opens in full',pg.evaluate("document.querySelector('#sheet').classList.contains('open')")); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
        print(' still full after closing sheet',pg.evaluate("document.body.classList.contains('full')")); pg.keyboard.press('Escape'); pg.wait_for_timeout(700)
        print(' exited',not pg.evaluate("document.body.classList.contains('full')"),'size back',sz()[:2]==before[:2] or sz(), errs); pg.close()
    b.close()
