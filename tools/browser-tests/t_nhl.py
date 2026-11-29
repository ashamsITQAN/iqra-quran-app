import json,time
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for name,vp in (('phone',{'width':390,'height':760}),('desk',{'width':1300,'height':850})):
        cx=b.new_context(viewport=vp); pg=cx.new_page(); pg.on('pageerror',lambda e:print('ERR',e.stack[:400]))
        pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
        now=int(time.time()*1000)
        notes={'ayah:2:3':{'t':'x','page':2,'surah':2,'u':now,'c':now},'word:2:5:2':{'t':'x','page':2,'surah':2,'text':'w','u':now,'c':now},'surah:2':{'t':'x','page':2,'surah':2,'u':now,'c':now},'page:2':{'t':'x','page':2,'surah':2,'u':now,'c':now}}
        pg.goto('http://localhost:8767/#p2'); pg.evaluate("n=>{localStorage.clear();localStorage.setItem('iqra-notes',JSON.stringify(n))}",notes); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(700)
        print(name,pg.evaluate("({ay:document.querySelectorAll('g.ayah-fragment.noted').length,w:document.querySelectorAll('g.word.notedw').length,ban:document.querySelectorAll('.banner.noted').length,pg:document.querySelectorAll('.foot button.noted').length,one:document.body.classList.contains('one'),foot:[...document.querySelectorAll('.page .foot')].map(f=>getComputedStyle(f).justifyContent)})"))
        pg.screenshot(path=f'/tmp/nhl-{name}.png')
        cx.close()
    b.close()
