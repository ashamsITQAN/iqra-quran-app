from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for (w,h) in [(390,760),(1200,820)]:
        cx=b.new_context(viewport={'width':w,'height':h}); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}')); pg.route('**/dev.surahapp.com/**',lambda r:r.fulfill(status=404,body='{}'))
        pg.goto('http://localhost:8767/#p3'); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(500)
        pg.click('#set-open'); pg.wait_for_timeout(200)
        print(w,'tabs',pg.locator('#set-tabs button').all_inner_texts())
        for sec in ['mushaf','look','recite','content','mine']:
            pg.click(f'#set-tabs button[data-v="{sec}"]'); pg.wait_for_timeout(250)
            vis=[k for k in ['mushaf','look','recite','content','mine'] if pg.is_visible('#set-'+k)]
            print('  ',sec,'→ visible',vis,'|',pg.locator('#set-'+sec+' h3, #set-'+sec+' legend').all_inner_texts()[:9])
            pg.screenshot(path=f'/home/claude/tools/set-{sec}-{w}.png')
        pg.click('#set-tabs button[data-v="content"]'); pg.click('#set-sub button[data-v="ayah"]'); pg.wait_for_timeout(200); print('   content/ayah labels',pg.locator('#set-projects label').count())
        pg.click('#set-tabs button[data-v="mushaf"]'); pg.click('#seg-view button[data-v="tafsir"]'); pg.wait_for_timeout(1500)
        print('   tv options',pg.locator('#tv-list label').all_inner_texts(),'mode row hidden',not pg.is_visible('#mode-row'))
        pg.locator('#tv-list label',has_text='معاني المفردات').locator('input').check(); pg.wait_for_timeout(1500)
        pg.click('#set-close'); pg.wait_for_timeout(500)
        info=pg.evaluate("({ayahs:document.querySelectorAll('.tv-ayah').length,quotes:document.querySelectorAll('.tv-quote .ayah-block svg').length,cards:[...document.querySelectorAll('.tv-ayah')].slice(0,3).map(a=>[...a.querySelectorAll('.tv-card')].map(c=>c.querySelector('h4').textContent+': '+c.querySelector('.tv-body').innerText.slice(0,40).replace(/\\n/g,' '))),scroll:document.querySelector('#stage').scrollHeight>document.querySelector('#stage').clientHeight,hscroll:document.documentElement.scrollWidth>innerWidth})")
        print('   ',info)
        pg.screenshot(path=f'/home/claude/tools/tv-{w}.png')
        pg.locator('.tv-quote').nth(1).click(); pg.wait_for_timeout(700); print('   sheet open',pg.evaluate("document.querySelector('#sheet').classList.contains('open')"),pg.inner_text('#sheet .big')[:40],'strips',pg.locator('#sh-body .ayah-block svg').count())
        pg.keyboard.press('Escape'); pg.click('#next'); pg.wait_for_timeout(1200); print('   next',pg.evaluate("location.hash"),pg.locator('.tv-ayah').count(),errs)
        cx.close()
    b.close()
