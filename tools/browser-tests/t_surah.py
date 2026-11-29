import json,re
from playwright.sync_api import sync_playwright
def api(route):
    u=route.request.url; h={'Access-Control-Allow-Origin':'*','Content-Type':'application/json'}
    m=re.search(r'/api/v1/(aya|word)/([\w-]+)/(\d+)/(\d+)',u)
    if not m: return route.fulfill(status=404,headers=h,body='{}')
    kind,slug,s,a=m.groups()
    if kind=='aya':
        c={'eerab-aya':"{خَتَمَ اللَّهُ عَلَى قُلُوبِهِمْ (7)}\r\nخَتَمَ: فعل ماض مبنيّ على الفتح.\r\nاللهُ: لفظ الجلالة: فاعل مرفوع بالضمة."}[slug]
        return route.fulfill(status=200,headers=h,body=json.dumps({'content':c,'sura_number':int(s),'aya_number':int(a)}))
    c=(lambda i:"فِعْلٌ مَاضٍ مَبْنِيٌّ عَلَى الْفَتْحِ." if slug=='eerab-word' else "{خَتَمَ}: فِعْلٌ مَاضٍ لِلْغَائِبِ، عَلَى وَزْنِ: (فَعَلَ)، مِنْ مَادَّةِ: (ختم).")
    return route.fulfill(status=200,headers=h,body=json.dumps([{'sura_number':int(s),'aya_number':int(a),'word_number':i,'word':'x','content':c(i)} for i in range(1,13)]))
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':1000,'height':820},accept_downloads=True); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}')); pg.route('**/dev.surahapp.com/**',api)
    pg.goto('http://localhost:8767/#p3'); pg.evaluate("localStorage.clear();localStorage.setItem('iqra-touch','ayah')"); pg.reload(); pg.wait_for_selector('g.word'); pg.wait_for_timeout(800)
    pg.locator('g.ayah-mark[data-ayah-key="2:7"]').first.click(force=True); pg.wait_for_timeout(600)
    print('ayah tabs',pg.locator('#tabs button').all_inner_texts())
    pg.locator('#tabs button',has_text='اللغة').click(); pg.wait_for_timeout(600); print('subs',pg.locator('#subtabs button').all_inner_texts())
    for sub in pg.locator('#subtabs button').all_inner_texts():
        pg.locator('#subtabs button',has_text=sub).click(); pg.wait_for_timeout(700)
        print(' ',sub,'|',pg.inner_text('#sh-body .proj')[:170].replace('\n',' / '),'| aq',pg.locator('#sh-body .aq').count(),'| report hidden',not pg.is_visible('#sh-report'),'share',pg.is_visible('#sh-share'))
    pg.screenshot(path='/home/claude/tools/irab.png')
    pg.locator('#subtabs button',has_text='الصرف').click(); pg.wait_for_timeout(700); print('sarf rows',pg.locator('.wrow').count(), pg.locator('.wrow').first.inner_text().replace('\n',' | '))
    pg.keyboard.press('Escape'); pg.evaluate("localStorage.setItem('iqra-touch','word')"); pg.reload(); pg.wait_for_selector('g.word'); pg.wait_for_timeout(800)
    pg.locator('g.word[data-word-key="2:7:1"]').first.click(force=True); pg.wait_for_timeout(600); print('word tabs',pg.locator('#tabs button').all_inner_texts())
    pg.locator('#tabs button',has_text='اللغة').click(); pg.wait_for_timeout(400); print(' word subs',pg.locator('#subtabs button').all_inner_texts()); pg.locator('#subtabs button',has_text='الصرف').click(); pg.wait_for_timeout(600); print(' sarf:',pg.inner_text('#sh-body .proj')[:160].replace('\n',' / '))
    pg.locator('#subtabs button',has_text='إعراب').click(); pg.wait_for_timeout(600); print(' irab:',pg.inner_text('#sh-body .proj')[:160].replace('\n',' / '))
    pg.keyboard.press('Escape'); pg.click('#set-open'); pg.click('#set-tabs button[data-v="ayah"]'); pg.wait_for_timeout(300); print('settings has', [t for t in pg.locator('#set-content label, #set-content h3').all_inner_texts() if 'عراب' in t or 'نهج' in t][:4])
    print(errs); b.close()
