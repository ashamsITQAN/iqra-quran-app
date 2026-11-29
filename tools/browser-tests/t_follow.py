from playwright.sync_api import sync_playwright
MOCK=r"""
(()=>{let rowsP=fetch('data/search.json').then(r=>r.json());const strip=w=>[...w.normalize('NFD')].filter(c=>c>='ء'&&c<='ي');
const unitsOf=(words)=>{const units=[],wd=[];words.forEach((w,i)=>{if(i){units.push(1);wd.push(i-1)}strip(w).forEach(c=>{units.push(2+(c.charCodeAt(0)%28));wd.push(i)})});return{units,words:wd,wordCount:words.length}};
window.QuranLab={TajweedClient:{create:async(o)=>({prefetch:async(p)=>{p.onProgress({bytesDone:5,bytesTotal:10});return{complete:true}},diagnose:async()=>({context:'c16_l64',key:{accepted:true}}),
 model:async()=>{const rows=await rowsP;const by=new Map(rows.map(r=>[r[0]+':'+r[1],r]));return{defaultContext:'c16_l64',calibration:null,tokens:{blank:0,wordBar:1,name:(i)=>String(i)},sampleClips:[{name:'c'}],
  reference:{isDownloaded:true,fetch:async()=>{},units:async(s,a)=>unitsOf(by.get(s+':'+a)[3])},
  session:(opt)=>{if(window.__ran){return{push(){},reportRecited(){},chunks:(async function*(){while(!window.__stop)await new Promise(r=>setTimeout(r,100))})(),finish:async()=>{window.__stop=1;return{get:()=>null}},cancel:async()=>{}}}window.__ran=1;let done=false;const script=window.__script||[[2,8],[2,9],[2,10]];let all=[];script.forEach(([s,a])=>{all.push(...unitsOf(by.get(s+':'+a)[3]).units)});
   // noise: drop every 17th unit, change every 23rd
   all=all.filter((u,i)=>i%17!==5).map((u,i)=>i%23===7&&u>1?2+((u+3)%28):u);
   return{chunks:(async function*(){for(let n=6;n<all.length+6&&!done;n+=6){await new Promise(r=>setTimeout(r,40));const toks=all.slice(0,Math.min(n,all.length)).map(id=>({id}));const fin=n>=all.length;yield{decoded:{text:'x',tokens:toks,words:[],settled:fin?toks.length:Math.max(0,toks.length-3),isFinal:fin}}}})(),
    push(){},finish:async()=>{done=true;return{get:()=>null}},cancel:async()=>{done=true},reportRecited:(...a)=>{window.__rep=a}}}}}})}};})();
"""
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
    for (w,h,view) in [(1200,820,'print'),(390,760,'print'),(390,760,'flow')]:
        cx=b.new_context(viewport={'width':w,'height':h}); cx.grant_permissions(['microphone']); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
        pg.route('**/web.quranlab.ai/**',lambda r:r.fulfill(status=200,content_type='text/javascript',body=MOCK))
        pg.goto('http://localhost:8767/#p1'); pg.evaluate(f"localStorage.clear();localStorage.setItem('iqra-qlkey','qlk_test');localStorage.setItem('iqra-view','{view}')"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(500)
        hdr=pg.evaluate("(()=>{const h=document.querySelector('header');return [h.scrollWidth,h.clientWidth,[...h.querySelectorAll('button')].every(b=>{const r=b.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth})]})()")
        pg.click('#ts-go'); pg.wait_for_timeout(1500)
        print(w,view,'header',hdr,'| bar:',pg.inner_text('#ts-status'),'| begin visible',pg.is_visible('#ts-begin'),'hidden words',pg.evaluate("document.body.classList.contains('ts-on')"))
        pg.screenshot(path=f'/home/claude/tools/fol-a-{w}-{view}.png')
        pg.click('#ts-begin'); pg.wait_for_timeout(4500)
        info=pg.evaluate("({page:location.hash,status:document.querySelector('#ts-status').textContent,now:FOL.now,done:[...FOL.done],rd:document.querySelectorAll('.art g.word.rd').length,words:document.querySelectorAll('.art g.word').length,rep:window.__rep||null})") if False else pg.evaluate("({page:location.hash,status:document.querySelector('#ts-status').textContent,rd:[...document.querySelectorAll('.art g.word.rd')].map(e=>e.dataset.wordKey),now:(document.querySelector('.art g.word.rdnow')||{dataset:{}}).dataset.wordKey})")
        rd=info['rd']; print('  page',info['page'],'|',info['status'],'| revealed',len(rd),rd[:3],rd[-3:],'now',info['now'])
        pg.screenshot(path=f'/home/claude/tools/fol-b-{w}-{view}.png')
        pg.click('#ts-end'); pg.wait_for_timeout(300); print('  ended: bar hidden',not pg.is_visible('#ts-bar'),'rd left',pg.locator('.art g.word.rd').count(),'ts-on',pg.evaluate("document.body.classList.contains('ts-on')"),errs)
        cx.close()
    b.close()
