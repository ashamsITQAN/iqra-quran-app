from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':900,'height':800}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    for page,key in [(17,'2:109'),(16,'2:102'),(3,'2:7'),(18,'2:114')]:
        pg.goto(f'http://localhost:8767/#p{page}'); pg.reload(); pg.wait_for_selector(f'g.ayah-mark[data-ayah-key="{key}"]'); pg.wait_for_timeout(700)
        pg.evaluate("localStorage.setItem('iqra-mode','1')")
        pg.locator(f'g.ayah-mark[data-ayah-key="{key}"]').first.click(force=True); pg.wait_for_timeout(700)
        print(page,key,pg.evaluate("[...document.querySelectorAll('.ayah-block svg')].map(s=>s.querySelectorAll('g.word').length+'w/'+Math.round(parseFloat(s.style.width))+'%')"))
        if page==17: pg.locator('#sheet').screenshot(path='/home/claude/tools/ablock17.png')
    print(errs); b.close()
