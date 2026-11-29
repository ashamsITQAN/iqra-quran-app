import json,re
from playwright.sync_api import sync_playwright
NO="لا خلاف بين القراء في هذا الموضع"
def api(route):
    u=route.request.url; h={'Access-Control-Allow-Origin':'*','Content-Type':'application/json'}
    m=re.search(r'/api/v1/word/word-qeraat/(\d+)/(\d+)/',u)
    if not m: return route.fulfill(status=404,headers=h,body='{}')
    s,a=map(int,m.groups()); out=[]
    for i in range(1,16):
        c=NO+"\n---{عند الوصل}---\n"+NO
        if (a,i) in ((7,1),(9,4)): c="@ورش عن نافع/قرأ بتثليث مد البدل.@باقي الرواة/قرؤوا بقصر مد البدل.\n---{عند الوصل}---\n"+NO
        if (a,i)==(9,6): c="@نافع وَابن كثير وَأبو عمرو/قرأ (وما يُخَادِعُونَ) بضم الياء.@باقي الرواة/قرؤوا (وما يَخْدَعُونَ) بفتح الياء.\n---{عند الوصل}---\n@حمزة/قرأ بالسكت."
        out.append({'sura_number':s,'aya_number':a,'word_number':i,'word':'x','content':c})
    route.fulfill(status=200,headers=h,body=json.dumps(out))
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for touch in ['ayah','word']:
        pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=2); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}')); pg.route('**/dev.surahapp.com/**',api)
        pg.goto('http://localhost:8767/#p3'); pg.evaluate(f"localStorage.clear();localStorage.setItem('iqra-touch','{touch}')"); pg.reload(); pg.wait_for_selector('g.word'); pg.wait_for_timeout(900)
        print(touch,'off:',pg.evaluate("document.querySelectorAll('g.word.qr').length"))
        pg.click('#set-open'); pg.check('#set-qir'); pg.keyboard.press('Escape'); pg.wait_for_timeout(1500)
        print(' on:',pg.evaluate("[...document.querySelectorAll('g.word.qr')].map(g=>g.dataset.wordKey).join(' ')"),'lines',pg.evaluate("document.querySelectorAll('.qru').length"),pg.evaluate("getComputedStyle(document.querySelector('g.word.qr path')).fill"))
        pg.screenshot(path='/home/claude/tools/qir-page.png')
        pg.locator('g.word[data-word-key="2:9:6"] .hit').first.click(force=True); pg.wait_for_timeout(900)
        print(' tap khilaf word →',pg.inner_text('#sh-big'),'|',pg.inner_text('#sh-body .qir').replace('\n',' / ')[:230])
        pg.screenshot(path='/home/claude/tools/qir-word.png'); pg.keyboard.press('Escape')
        pg.locator('g.word[data-word-key="2:9:2"] .hit').first.click(force=True); pg.wait_for_timeout(800); print(' tap plain word →',pg.inner_text('#sh-big'),'| tabs',pg.locator('#tabs button').all_inner_texts())
        pg.locator('#tabs button',has_text='القراءات').click(); pg.wait_for_timeout(800)
        print(' tab:',(pg.inner_text('#sh-body .proj')[-150:]).replace('\n',' / '),'| rows',pg.locator('.wrow').count())
        if touch=='ayah': pg.screenshot(path='/home/claude/tools/qir-ayah.png')
        pg.keyboard.press('Escape'); pg.click('#set-open'); pg.uncheck('#set-qir'); pg.keyboard.press('Escape'); pg.wait_for_timeout(400); print(' off again',pg.evaluate("document.querySelectorAll('g.word.qr,.qru').length"),errs); pg.close()
    b.close()
