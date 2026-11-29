from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':390,'height':800},is_mobile=True,has_touch=True); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(e.stack[:300]))
    pg.goto('http://localhost:8767/#p4'); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(400)
    pg.click('#hifz-open'); pg.wait_for_timeout(400); pg.select_option('#hz-surah','2'); pg.wait_for_timeout(200)
    v=lambda s: pg.input_value(s)
    print('start',v('#hz-from'),v('#hz-to'))
    pg.click('#hz-to'); 
    for _ in range(3): pg.keyboard.press('End'); pg.keyboard.press('Backspace')
    print('after 3 backspaces: [%s]'%v('#hz-to'))
    pg.keyboard.type('٥'); print('typed ٥:',v('#hz-to')); pg.keyboard.press('Tab'); pg.wait_for_timeout(200); print('after leave',v('#hz-from'),v('#hz-to'))
    pg.click('#hz-to'); pg.keyboard.type('١٢'); print('focus selects, typed 12:',v('#hz-to'))
    pg.click('#hz-to'); pg.keyboard.type('999'); pg.keyboard.press('Tab'); pg.wait_for_timeout(200); print('999 clamped to',v('#hz-to'))
    pg.click('#hz-to'); pg.keyboard.press('Backspace'); pg.keyboard.press('Tab'); pg.wait_for_timeout(200); print('left empty ->',v('#hz-to'),errs)
    b.close()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=b.new_page(viewport={'width':390,'height':800})
    pg.goto('http://localhost:8767/#p4'); pg.wait_for_selector('g.word .hit'); pg.click('#idx-open'); pg.wait_for_timeout(300); pg.fill('#idx-num','٢٥٥'); pg.keyboard.press('Enter'); pg.wait_for_timeout(600); print('jump',pg.evaluate("location.hash"))
    pg.click('#hifz-open'); pg.wait_for_timeout(300); pg.select_option('#hz-surah','2'); pg.fill('#hz-from','٣'); pg.fill('#hz-to','٧'); pg.fill('#hz-r1','٤'); pg.keyboard.press('Tab'); pg.wait_for_timeout(300)
    print(pg.input_value('#hz-from'),pg.input_value('#hz-to'),pg.input_value('#hz-r1'),'|',pg.evaluate("localStorage.getItem('iqra-hifz')")[:120]); b.close()
