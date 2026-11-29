from playwright.sync_api import sync_playwright
import json,subprocess,os
R='/home/claude/iqra-quran-app'
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':390,'height':760}); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
    pg.goto('http://localhost:8767/#p3'); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(1500)
    print('sw',pg.evaluate("navigator.serviceWorker.getRegistration().then(r=>!!(r&&(r.active||r.installing||r.waiting)))"))
    pg.evaluate("navigator.serviceWorker.register('sw.js').then(()=>navigator.serviceWorker.ready)"); pg.wait_for_timeout(1500); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(1500); print('controlled',pg.evaluate('!!navigator.serviceWorker.controller'))
    pg.click('#set-open'); pg.click('#set-tabs button[data-v="offline"]'); pg.wait_for_timeout(1200)
    print('rows',[t.replace('\n',' | ')[:90] for t in pg.locator('#off-list li').all_inner_texts()][:5],'|',pg.inner_text('#off-status')[:60])
    pg.screenshot(path='/home/claude/tools/off-1.png')
    for uid in ['tafsir-alsaadi','mushaf']:
        pg.locator(f'#off-list li[data-u="{uid}"] .btn').first.click()
        for i in range(120):
            pg.wait_for_timeout(1000); t=pg.locator(f'#off-list li[data-u="{uid}"] small').nth(1).inner_text()
            if 'منزَّل' in t and 'جارٍ' not in t: break
        print(uid,'→',t,'after',i+1,'s')
    print('usage',pg.inner_text('#off-status'))
    print('gz stored',pg.evaluate("caches.open('iqra-offline').then(c=>c.match('pages/300.svg')).then(async r=>[r.headers.get('x-iqra-enc'),(await r.blob()).size])"))
    # a source file changes: only it is fetched again
    f=R+'/public/content/tafsir-alsaadi/050.json'; orig=open(f,'rb').read(); open(f,'wb').write(orig+b'\n'); subprocess.run(['python3',R+'/scripts/offline.py',R+'/public'],capture_output=True)
    pg.locator('#set-tabs button[data-v="look"]').click(); pg.click('#set-tabs button[data-v="offline"]'); pg.wait_for_timeout(1500)
    print('after source change:',pg.locator('#off-list li[data-u="tafsir-alsaadi"] small').nth(1).inner_text())
    n=[]; pg.on('request',lambda r:n.append(r.url) if '?h=' in r.url else None)
    pg.evaluate("window.dispatchEvent(new Event('online'))"); pg.wait_for_timeout(3000)
    print('auto-sync fetched',[u.split('/')[-1] for u in n],'| now:',pg.locator('#off-list li[data-u="tafsir-alsaadi"] small').nth(1).inner_text())
    open(f,'wb').write(orig); subprocess.run(['python3',R+'/scripts/offline.py',R+'/public'],capture_output=True)
    cx.set_offline(True)
    print('offline svg',pg.evaluate("fetch('pages/300.svg?zz=1').then(r=>r.text()).then(t=>[t.length,t.slice(0,5)]).catch(e=>'ERR '+e.message)"),'json',pg.evaluate("fetch('content/tafsir-alsaadi/050.json?zz=1').then(r=>r.json()).then(j=>Object.keys(j).length).catch(e=>'ERR '+e.message)"),'not kept',pg.evaluate("fetch('content/ayah-text/051.json?zz=9').then(r=>r.status).catch(e=>'ERR')"))
    pg.click('#set-close'); pg.evaluate("location.hash='#p301'"); pg.wait_for_timeout(2500); print('offline page 301 words',pg.locator('.art g.word').count())
    cx.set_offline(False)
    pg.click('#set-open'); pg.click('#set-tabs button[data-v="offline"]'); pg.wait_for_timeout(1200); pg.locator('#off-list li[data-u="mushaf"] .btn',has_text='حذف').click(); pg.wait_for_timeout(2500)
    print('after delete',pg.locator('#off-list li[data-u="mushaf"] small').nth(1).inner_text(),'| kept keys',pg.evaluate("caches.open('iqra-offline').then(c=>c.keys()).then(k=>k.length)"),errs)
    b.close()
