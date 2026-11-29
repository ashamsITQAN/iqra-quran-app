from playwright.sync_api import sync_playwright
from PIL import Image
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); out=[]
    cx=b.new_context(viewport={'width':360,'height':700},device_scale_factor=3,is_mobile=True,has_touch=True); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8767/#p3'); pg.wait_for_selector('g.word .hit'); pg.evaluate("document.querySelector('#sync-chip').hidden=false"); pg.wait_for_timeout(300)
    print(pg.evaluate("[...document.querySelectorAll('.bar .btn')].map(b=>{const r=b.getBoundingClientRect();return [b.id,Math.round(r.left),Math.round(r.right)]})"))
    pg.screenshot(path='/home/claude/tools/b1.png',clip={'x':0,'y':0,'width':360,'height':52})
    pg.click('#theme-go'); pg.wait_for_timeout(300); print('dark',pg.evaluate("document.documentElement.dataset.theme"),pg.get_attribute('#theme-go','aria-label'))
    pg.screenshot(path='/home/claude/tools/b2.png',clip={'x':0,'y':0,'width':360,'height':52})
    pg.click('#theme-go'); pg.wait_for_timeout(200); print('light',pg.evaluate("document.documentElement.dataset.theme"))
    pg.click('#hifz-open'); pg.wait_for_timeout(300); print('hifz',pg.evaluate("document.querySelector('#hifz').classList.contains('open')")); pg.keyboard.press('Escape')
    pg.click('#idx-open'); pg.wait_for_timeout(300); print('index',pg.evaluate("document.querySelector('#index').classList.contains('open')"),errs)
    a,c=Image.open('/home/claude/tools/b1.png'),Image.open('/home/claude/tools/b2.png'); o=Image.new('RGB',(a.width,a.height*2)); o.paste(a,(0,0)); o.paste(c,(0,a.height)); o.save('/home/claude/tools/bar-icons.png'); b.close()
