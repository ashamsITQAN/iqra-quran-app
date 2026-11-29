import re
src=open('/home/claude/tools/t_follow.py',encoding='utf-8').read()
exec(src[src.index('MOCK=r"""'):src.index('with sync_playwright()')])
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
    cx=b.new_context(viewport={'width':390,'height':760},device_scale_factor=2); cx.grant_permissions(['microphone']); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(e.stack[:300]))
    pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
    pg.route('**/web.quranlab.ai/**',lambda r:r.fulfill(status=200,content_type='text/javascript',body=MOCK))
    pg.goto('http://localhost:8767/#p2'); pg.evaluate("localStorage.clear();localStorage.setItem('iqra-qlkey','qlk_test')"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(400)
    pg.evaluate("window.__ran=1"); pg.click('#ts-go'); pg.wait_for_timeout(1500); pg.click('#ts-begin'); pg.wait_for_timeout(600)
    r=pg.evaluate("""async ()=>{const {FOL,folHeard,folHint}=window.__iqra;const g=(s,a)=>FOL.rows.findIndex(r=>r[0]===s&&r[1]===a);let H=[];for(const a of [1,2])H=H.concat(Array.from(FOL.U.slice(FOL.start[g(2,a)],FOL.start[g(2,a)+1])));H=H.concat(Array.from(FOL.U.slice(FOL.start[g(2,3)],FOL.start[g(2,3)]+9)));
      Object.assign(FOL,{pos:null,seen:0,cut:0,bad:0,walked:0,away:null,edge:null,now:null,done:new Map(),full:new Set(),gs:new Set(),fb:new Map(),g1:null,g2:null,hintAt:0});FOL.take={startPos:null};
      for(let n=5;n<H.length+5;n+=5){const toks=H.slice(0,Math.min(n,H.length)).map(id=>({id}));folHeard({tokens:toks,settled:toks.length,isFinal:n>=H.length});}
      await new Promise(r=>setTimeout(r,300)); folHint(); await new Promise(r=>setTimeout(r,200));
      const el=document.querySelector('.art g.word.hint'); const vis=el&&getComputedStyle(el.querySelector('path')).opacity; const k=el&&el.dataset.wordKey;
      await new Promise(r=>setTimeout(r,1900)); return {now:FOL.now,hide:document.body.classList.contains('ts-hide'),hinted:k,opacity:vis,after:document.querySelectorAll('.art g.word.hint').length,hints:FOL.hints}}""")
    print(r,errs)
    pg.click('#ts-end'); pg.click('#set-open'); pg.wait_for_timeout(300); pg.click('#set-tabs [data-v="recite"]'); print('setting visible',pg.is_visible('#set-tshint'),pg.is_checked('#set-tshint'))
    b.close()
