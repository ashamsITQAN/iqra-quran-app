from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':900,'height':800})
    pg.goto('http://localhost:8767/#p3'); pg.reload(); pg.wait_for_selector('g.ayah-mark[data-ayah-key="2:7"]'); pg.wait_for_timeout(800)
    pg.locator('g.ayah-mark[data-ayah-key="2:7"]').first.click(force=True); pg.wait_for_timeout(1500)
    print(pg.evaluate("document.fonts.check('16px Amiri')"), pg.evaluate("getComputedStyle(document.querySelector('#sh-body .proj p:last-of-type, #sh-body .proj')).fontFamily"))
    pg.locator('#sheet').screenshot(path='/home/claude/tools/font.png'); b.close()
