from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1200,'height':820}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8767/#p17'); pg.evaluate("localStorage.setItem('iqra-touch','ayah');localStorage.setItem('iqra-mode','2')"); pg.reload(); pg.wait_for_selector('g.word[data-word-key="2:109:8"]'); pg.wait_for_timeout(1000)
    for page,key in [(17,'2:109:8'),(18,'2:114:5')]:
        pg.locator(f'g.word[data-word-key="{key}"] .hit').first.hover(force=True); pg.wait_for_timeout(200)
        a=':'.join(key.split(':')[:2])
        print(key, pg.evaluate(f"(()=>{{const t=getComputedStyle(document.documentElement);const lit=[...document.querySelectorAll('g.word')].filter(w=>getComputedStyle(w.querySelector('.hit')).fill!=='rgba(0, 0, 0, 0)'&&getComputedStyle(w.querySelector('.hit')).fill!=='transparent').map(w=>w.dataset.wordKey.split(':').slice(0,2).join(':'));return [lit.length,[...new Set(lit)],document.querySelectorAll('g.word[data-word-key^=\"{a}:\"]').length]}})()"))
    pg.mouse.move(5,5); pg.wait_for_timeout(200); print('after leave',pg.evaluate("document.querySelectorAll('.hov').length"))
    pg.evaluate("localStorage.setItem('iqra-touch','word')"); pg.reload(); pg.wait_for_selector('g.word[data-word-key="2:109:8"]'); pg.wait_for_timeout(900)
    pg.locator('g.word[data-word-key="2:109:8"] .hit').first.hover(force=True); pg.wait_for_timeout(200)
    print('word mode lit', pg.evaluate("[...document.querySelectorAll('g.word')].filter(w=>!/rgba\\(0, 0, 0, 0\\)|transparent/.test(getComputedStyle(w.querySelector('.hit')).fill)).length"), errs); b.close()
