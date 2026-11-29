from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':390,'height':800},device_scale_factor=2,is_mobile=True,has_touch=True,color_scheme='dark'); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8767/#p4'); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(500)
    pg.click('#ts-go'); pg.wait_for_timeout(700)
    pg.click('#ts-help'); pg.wait_for_timeout(400); pg.screenshot(path='/home/claude/tools/ts-guide.png')
    pg.click('#tsg-ok'); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('#ts-prog').hidden=false;document.querySelector('#ts-prog').value=.45;document.querySelector('#ts-status').textContent='تنزيل نموذج التسميع لأول مرة (مرة واحدة فقط): ٤٥٪ — انتظر حتى يكتمل.';document.querySelector('#ts-begin').hidden=false;document.querySelector('#ts-begin').disabled=true")
    pg.wait_for_timeout(500); pg.screenshot(path='/home/claude/tools/ts-wait.png')
    pg.evaluate("document.querySelector('#ts-prog').hidden=true;document.querySelector('#ts-status').textContent='جاهز. اضغط الزر الأحمر «ابدأ التلاوة» واسمح بالميكروفون.';document.querySelector('#ts-begin').disabled=false;document.querySelector('#ts-begin-t').textContent='ابدأ التلاوة'")
    pg.wait_for_timeout(500); pg.screenshot(path='/home/claude/tools/ts-go.png')
    print(pg.evaluate("(()=>{const a=document.querySelector('.page').getBoundingClientRect(),t=document.querySelector('#ts-bar').getBoundingClientRect(),p=document.querySelector('.pager').getBoundingClientRect();return [a.bottom|0,t.top|0,t.bottom|0,p.top|0]})()"),errs)
    b.close()
