from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':390,'height':800},device_scale_factor=2,is_mobile=True,has_touch=True); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8767/#p4'); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(400)
    pg.click('#hifz-open'); pg.wait_for_timeout(500); pg.screenshot(path='/home/claude/tools/hz1.png')
    pg.click('#hz-help'); pg.wait_for_timeout(400); pg.screenshot(path='/home/claude/tools/hz2.png')
    pg.click('#hzg-ok'); pg.wait_for_timeout(300); print('guide closed, hifz open',pg.evaluate("[document.querySelector('#hzguide').classList.contains('open'),document.querySelector('#hifz').classList.contains('open'),document.querySelector('#veil').hidden]"),errs)
    from PIL import Image
    a,c=Image.open('/home/claude/tools/hz1.png'),Image.open('/home/claude/tools/hz2.png'); o=Image.new('RGB',(a.width*2,a.height)); o.paste(a,(0,0)); o.paste(c,(a.width,0)); o.save('/home/claude/tools/hz-guide.png'); b.close()
