from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    for vw in [(1536,745),(390,760)]:
        cx=b.new_context(viewport={'width':vw[0],'height':vw[1]}); cx.add_init_script("try{localStorage.setItem('iqra-api','http://localhost:8768')}catch(e){}"); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto('http://localhost:8767/#p50'); pg.evaluate("localStorage.setItem('iqra-mode','2');localStorage.setItem('iqra-touch','ayah')"); pg.reload(); pg.wait_for_selector('g.word'); pg.wait_for_timeout(1000)
        st=lambda: pg.evaluate("(()=>{const p=document.querySelector('.page').getBoundingClientRect(),s=document.querySelector('#stage');return {pages:document.querySelectorAll('.page:not(.blank)').length,cut:p.height>s.clientHeight,textW:Math.round(document.querySelector('.art svg').getBoundingClientRect().width),stageH:s.clientHeight}})()")
        print(vw,'before',st())
        pg.locator('g.ayah-mark[data-ayah-key="3:2"]').first.click(force=True); pg.wait_for_timeout(600); pg.locator('#tabs button',has_text='التلاوة').click(); pg.wait_for_timeout(1500)
        pg.locator('.pl-entry button',has_text='السورة كاملة').click(); pg.wait_for_timeout(2500)
        print(' playing',st(),'player h',pg.evaluate("document.querySelector('#player').getBoundingClientRect().height|0"), pg.inner_text('#pl-step'))
        print(' shaded:',pg.evaluate("({seg:document.querySelectorAll('.seg,.segw').length, now:[...new Set([...document.querySelectorAll('g.ayah-fragment.now')].map(f=>f.dataset.ayahKey))]})"),errs)
        pg.screenshot(path=f'/home/claude/tools/listen-{vw[0]}.png'); cx.close()
    b.close()
