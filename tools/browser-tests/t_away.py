from playwright.sync_api import sync_playwright
import re
MOCK=re.search(r'MOCK=r"""(.*?)"""',open('/home/claude/tools/t_follow.py').read(),re.S).group(1).replace("setTimeout(r,40)","setTimeout(r,window.__slow||40)")
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
    for jump in (False,True):
        cx=b.new_context(viewport={'width':1200,'height':820}); cx.grant_permissions(['microphone']); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
        pg.route('**/web.quranlab.ai/**',lambda r:r.fulfill(status=200,content_type='text/javascript',body=MOCK))
        pg.goto('http://localhost:8767/#p3'); pg.evaluate("localStorage.clear();localStorage.setItem('iqra-qlkey','qlk_test')"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(500)
        pg.evaluate("window.__script=[[2,8],[2,9],[6,12],[6,13],[2,10],[2,11]];window.__slow=120")
        pg.click('#ts-go'); pg.wait_for_timeout(1200); pg.click('#ts-begin')
        seen=[]; clicked=False
        for i in range(80):
            pg.wait_for_timeout(150)
            st=pg.inner_text('#ts-status'); h=pg.evaluate("location.hash")
            if not seen or seen[-1]!=(st,h): seen.append((st,h))
            if jump and not clicked and pg.is_visible('#ts-jump'): pg.screenshot(path='/home/claude/tools/away.png'); pg.click('#ts-jump'); clicked=True
        for x in seen: print('  ',x[1],'|',x[0][:110])
        rd=pg.evaluate("[...document.querySelectorAll('.art g.word.rd')].map(e=>e.dataset.wordKey)")
        ay=sorted(set(k.rsplit(':',1)[0] for k in rd)); print(' jump' if jump else ' stay','revealed ayahs on screen',ay,errs)
        cx.close()
    b.close()
