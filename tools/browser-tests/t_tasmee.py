from playwright.sync_api import sync_playwright
MOCK="""window.QuranLab={TajweedClient:{create:async(o)=>({key:o.key,prefetch:async(p)=>{p.onProgress({bytesDone:5,bytesTotal:10});return{complete:true}},diagnose:async()=>({key:{accepted:true}}),
 model:async()=>({sampleClips:[{name:'c'}],listen:async(opt)=>{let done=false;return{chunks:(async function*(){const mk=(n,f)=>({decoded:{text:'a b c'.split(' ').slice(0,n).join(' '),words:'a b c'.split(' ').slice(0,n).map((t,i)=>({text:t,tokens:[{}]})),settled:Math.max(0,n-1),isFinal:f}});yield mk(1,false);yield mk(2,false);while(!done&&!opt.from)await new Promise(r=>setTimeout(r,50));yield mk(3,true)})(),finish:async()=>{done=true},cancel:async()=>{done=true},reportRecited:(...a)=>{window.__rep=a}}}})})}};"""
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for (w,h,key) in [(390,760,''),(1200,820,'qlk_test')]:
        cx=b.new_context(viewport={'width':w,'height':h}); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
        pg.route('**/web.quranlab.ai/**',lambda r:r.fulfill(status=200,content_type='text/javascript',body=MOCK))
        pg.goto('http://localhost:8767/?quranlab-sample#p3'); pg.evaluate(f"localStorage.clear();localStorage.setItem('iqra-qlkey','{key}')"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(500)
        pg.click('#hifz-open'); pg.wait_for_timeout(600); pg.screenshot(path=f'/home/claude/tools/ts-hifz-{w}.png')
        pg.click('#hz-tasmee'); pg.wait_for_timeout(800)
        print(w,'open',pg.evaluate("document.querySelector('#tasmee').classList.contains('open')"),'|',pg.inner_text('#ts-what'),'|',pg.inner_text('#ts-status'),'| start disabled',pg.is_disabled('#ts-start'))
        if key:
            pg.click('#ts-start'); pg.wait_for_timeout(500); print(' during:',pg.inner_text('#ts-status'),'| heard:',pg.inner_text('#ts-heard'),'| tails',pg.locator('#ts-heard .tail').count(),'stop visible',pg.is_visible('#ts-stop'))
            pg.click('#ts-stop'); pg.wait_for_timeout(400); print(' after:',pg.inner_text('#ts-status'),'|',pg.inner_text('#ts-heard'),'| tails',pg.locator('#ts-heard .tail').count(),'rep',pg.evaluate("window.__rep"),'start visible',pg.is_visible('#ts-start'))
            pg.click('#ts-sample'); pg.wait_for_timeout(600); print(' sample:',pg.evaluate("JSON.stringify(window.__quranlab)"))
        pg.screenshot(path=f'/home/claude/tools/ts-{w}.png'); pg.click('#ts-close'); pg.wait_for_timeout(200); print(' closed',not pg.evaluate("document.querySelector('#tasmee').classList.contains('open')"),errs)
        cx.close()
    b.close()
