from playwright.sync_api import sync_playwright
import re,json
MOCK=re.search(r'MOCK=r"""(.*?)"""',open('/home/claude/tools/t_follow.py').read(),re.S).group(1)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
    for (w,h) in [(390,760),(1200,820)]:
        cx=b.new_context(viewport={'width':w,'height':h},accept_downloads=True); cx.grant_permissions(['microphone']); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
        pg.route('**/web.quranlab.ai/**',lambda r:r.fulfill(status=200,content_type='text/javascript',body=MOCK))
        pg.goto('http://localhost:8767/#p3'); pg.evaluate("localStorage.clear();localStorage.setItem('iqra-qlkey','qlk_test')"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(500)
        pg.click('#ts-go'); pg.wait_for_timeout(1200); pg.click('#ts-begin'); pg.wait_for_timeout(3500)
        print(w,'eye',pg.inner_text('#ts-eye'),'| hidden paths',pg.evaluate("getComputedStyle(document.querySelector('.art g.word:not(.rd) path')).opacity"))
        pg.click('#ts-eye'); pg.wait_for_timeout(200); print('  after eye:',pg.inner_text('#ts-eye'),pg.evaluate("getComputedStyle(document.querySelector('.art g.word:not(.rd) path')).opacity"),'marks rdm',pg.locator('.art g.ayah-mark.rdm').count())
        pg.screenshot(path=f'/home/claude/tools/act-follow-{w}.png')
        pg.click('#ts-begin'); pg.wait_for_timeout(3500)   # a second take, words shown
        pg.click('#ts-act'); pg.wait_for_timeout(900)
        print('  sub',pg.inner_text('#ac-sub'),'| stats:',pg.inner_text('#ac-body').replace('\n',' ')[:230])
        pg.screenshot(path=f'/home/claude/tools/act-stats-{w}.png')
        for t in ['khatma','hifz','log']:
            pg.click(f'#ac-tabs button[data-v="{t}"]'); pg.wait_for_timeout(500); print('  ',t,':',pg.inner_text('#ac-body').replace('\n',' ')[:260]); pg.screenshot(path=f'/home/claude/tools/act-{t}-{w}.png')
        act=json.loads(pg.evaluate("localStorage.getItem('iqra-activity')")); print('  stored sessions',[(v['k'],v['r'],v['w'],v['d']) for v in act['s'].values()],'kh',act['kh']['done'],act['kh']['last'])
        pg.locator('.ac-list .btn',has_text='افتح الموضع').first.click(); pg.wait_for_timeout(700); print('  opened',pg.evaluate("location.hash"),'modal closed',not pg.evaluate("document.querySelector('#activity').classList.contains('open')"))
        # backup round trip
        pg.click('#idx-open') if pg.locator('#idx-open').count() else None
        print('  export has activity',pg.evaluate("(()=>{try{return Object.keys(JSON.parse(localStorage.getItem('iqra-activity')).s).length}catch(e){return -1}})()"),errs)
        cx.close()
    b.close()
