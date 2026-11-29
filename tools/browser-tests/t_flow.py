from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for (w,h,page,z) in [(1200,820,7,1.6),(390,760,7,2.0),(1200,820,2,1.6),(390,760,176,3.0),(1200,820,604,2.4),(820,1100,50,1.2),(390,760,17,1.6)]:
        cx=b.new_context(viewport={'width':w,'height':h}); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
        pg.goto(f'http://localhost:8767/#p{page}'); pg.evaluate(f"localStorage.clear();localStorage.setItem('iqra-view','flow');localStorage.setItem('iqra-zoom','{z}');localStorage.setItem('iqra-topics','1')"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(900)
        info=pg.evaluate("""()=>{const svg=document.querySelector('.art svg'),sr=svg.getBoundingClientRect();const all=[...svg.querySelectorAll('g.word,g.ayah-mark,g.division-mark,g.sajdah-mark path,g.surah-name,g.basmalah')].map(e=>e.getBoundingClientRect()).filter(r=>r.width);
          const out=all.filter(r=>r.left<sr.left-1||r.right>sr.right+1||r.top<sr.top-1||r.bottom>sr.bottom+1).length;
          const ws=[...svg.querySelectorAll('g.word')];const order=ws.map(e=>e.dataset.wordKey.split(':').map(Number));
          // reading order: by row (top), then right to left
          const rs=ws.map(e=>{const r=e.querySelector('.hit').getBoundingClientRect();return [Math.round((r.top+r.bottom)/2),r.right,e.dataset.wordKey]});
          const sorted=[...rs].sort((a,b)=>a[0]-b[0]||b[1]-a[1]).map(x=>x[2]); const doc=ws.map(e=>e.dataset.wordKey);
          const key=k=>k.split(':').map(Number); const docSorted=[...doc].sort((a,b)=>{const x=key(a),y=key(b);return x[0]-y[0]||x[1]-y[1]||x[2]-y[2]});
          const stray=[...svg.querySelectorAll('#content path')].filter(p=>!p.closest('g.word,g.surah-name,g.basmalah')).length;
          return {vb:svg.getAttribute('viewBox'),art:document.querySelector('.art').style.height,words:ws.length,out,orderOK:JSON.stringify(sorted)==JSON.stringify(docSorted),stray,rows:svg.flowRows.length,scroll:document.querySelector('#stage').scrollHeight>document.querySelector('#stage').clientHeight,hscroll:document.documentElement.scrollWidth>innerWidth}}""")
        print(w,page,z,info,errs)
        pg.screenshot(path=f'/home/claude/tools/flow-{w}-{page}.png')
        cx.close()
    b.close()
