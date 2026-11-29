from playwright.sync_api import sync_playwright
from PIL import Image
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':390,'height':800},device_scale_factor=2,is_mobile=True,has_touch=True); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(e.stack[:700]))
    pg.goto('http://localhost:8767/?tour#p465'); pg.wait_for_selector('#tour:not([hidden])',timeout=15000); pg.wait_for_timeout(400)
    shots=[]
    def snap(n): f=f'/home/claude/tools/tour-{n}.png'; pg.screenshot(path=f); shots.append(f)
    snap(1); print(pg.inner_text('#tour-text'),'|',pg.inner_text('#tour-n'))
    pg.click('#tour-next'); pg.wait_for_timeout(300); pg.click('#tour-next'); pg.wait_for_timeout(300); snap(2); print(pg.inner_text('#tour-text'))
    n=0
    while pg.evaluate("!document.querySelector('#tour').hidden") and n<12: pg.click('#tour-next'); pg.wait_for_timeout(150); n+=1
    print('ended after',n,'more; again?',pg.evaluate("localStorage.getItem('iqra-apptour')"))
    pg.click('#ts-go'); pg.wait_for_selector('#tour:not([hidden])'); pg.wait_for_timeout(400); snap(3); print(pg.inner_text('#tour-text'))
    pg.click('#tour-skip'); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('#ts-status').textContent='جاهز. اضغط الزر الأحمر «ابدأ التلاوة» واسمح بالميكروفون.';const b=document.querySelector('#ts-begin');b.hidden=false;b.disabled=false"); pg.wait_for_timeout(700); snap(4)
    pg.click('#ts-eye'); pg.wait_for_timeout(500); print('eye',pg.get_attribute('#ts-eye','aria-label'),pg.evaluate("document.body.classList.contains('ts-hide')"))
    print(pg.evaluate("(()=>{const t=document.querySelector('#ts-bar').getBoundingClientRect(),a=document.querySelector('.art').getBoundingClientRect();return ['bar h',t.height|0,'art',a.width|0,a.height|0,[...document.querySelectorAll('#ts-bar > *')].filter(e=>e.getClientRects().length).map(e=>e.id+':'+(e.getBoundingClientRect().left|0))]})()"),errs)
    ims=[Image.open(f) for f in shots]; o=Image.new('RGB',(sum(i.width for i in ims),ims[0].height)); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width
    o.resize((o.width//2,o.height//2)).save('/home/claude/tools/tour-all.png'); b.close()
