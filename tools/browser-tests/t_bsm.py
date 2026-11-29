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

from playwright.sync_api import sync_playwright
RUN = r"""
async (sc) => { const {FOL,folHeard}=window.__iqra;
  const g = (s,a) => FOL.rows.findIndex(r => r[0]===s && r[1]===a);
  const units = (s,a) => Array.from(FOL.U.slice(FOL.start[g(s,a)], FOL.start[g(s,a)+1]));
  const seq = (list) => list.flatMap(([s,a1,a2]) => { let o=[]; for (let a=a1;a<=a2;a++) o=o.concat(units(s,a)); return o; });
  const noisy = (u) => u.filter((x,i)=>i%19!==7).map((x,i)=>i%29===11?2+((x+5)%28):x);
  const feed = async (H) => { FOL.seen = 0; FOL.cut = 0; FOL.take = { startPos: FOL.pos, away:false, fin:null }; for (let n=5; n<H.length+5; n+=5) { const toks=H.slice(0,Math.min(n,H.length)).map(id=>({id})); folHeard({tokens:toks, settled:toks.length, isFinal:n>=H.length}); await new Promise(r=>setTimeout(r,15)); } };
  Object.assign(FOL, { pos:null, seen:0, cut:0, bad:0, walked:0, away:null, edge:null, now:null, done:new Map(), full:new Set(), gs:new Set(), fb:new Map(), g1:null, g2:null });
  const bsm = units(1,1), log = [];
  for (const part of sc) { await feed(noisy(part === 'B' ? bsm : seq([part]))); await new Promise(r=>setTimeout(r,700)); log.push([JSON.stringify(part), FOL.now, !!FOL.away, location.hash]); }
  return log;
}
"""
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
    cases={
     'fatiha, pause, basmala+baqara in a new take':(1,[[1,1,7],'B',[2,1,4]]),
     'fatiha+basmala+baqara in one take':(1,[[[1,1,7],'B',[2,1,4]]]),
     'fatiha then baqara with no basmala':(1,[[1,1,7],[2,1,4]]),
     'ikhlas, basmala, falaq, basmala, nas':(604,[[112,1,4],'B',[113,1,5],'B',[114,1,6]]),
     'anfal end, tawba (no basmala)':(187,[[8,74,75],[9,1,2]]),
     'baqara end, basmala, al imran':(49,[[2,285,286],'B',[3,1,4]]),
    }
    for name,(page,sc) in cases.items():
        cx=b.new_context(viewport={'width':390,'height':760}); cx.grant_permissions(['microphone']); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(e.stack[:300]))
        pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
        pg.route('**/web.quranlab.ai/**',lambda r:r.fulfill(status=200,content_type='text/javascript',body=MOCK))
        pg.goto(f'http://localhost:8767/#p{page}'); pg.evaluate("localStorage.clear();localStorage.setItem('iqra-qlkey','qlk_test')"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(400)
        pg.evaluate("window.__ran=1"); pg.click('#ts-go'); pg.wait_for_timeout(1500); pg.click('#ts-begin'); pg.wait_for_timeout(600)
        # a nested list = fed as one take
        flat=[]
        for part in sc:
            if isinstance(part,list) and part and isinstance(part[0],list): flat.append(('one',part))
            else: flat.append(('p',part))
        if flat[0][0]=='one':
            res=pg.evaluate("""async (parts)=>{const {FOL,folHeard}=window.__iqra;const g=(s,a)=>FOL.rows.findIndex(r=>r[0]===s&&r[1]===a);const units=(s,a)=>Array.from(FOL.U.slice(FOL.start[g(s,a)],FOL.start[g(s,a)+1]));let H=[];for(const p of parts){if(p==='B')H=H.concat(units(1,1));else for(let a=p[1];a<=p[2];a++)H=H.concat(units(p[0],a));}
              H=H.filter((x,i)=>i%19!==7);Object.assign(FOL,{pos:null,seen:0,cut:0,bad:0,walked:0,away:null,edge:null,now:null,done:new Map(),full:new Set(),gs:new Set(),fb:new Map(),g1:null,g2:null});FOL.take={startPos:null,away:false,fin:null};
              for(let n=5;n<H.length+5;n+=5){const toks=H.slice(0,Math.min(n,H.length)).map(id=>({id}));folHeard({tokens:toks,settled:toks.length,isFinal:n>=H.length});await new Promise(r=>setTimeout(r,15));}
              await new Promise(r=>setTimeout(r,800));return [[ 'all',FOL.now,!!FOL.away,location.hash,FOL.take.extra]]}""",flat[0][1])
        else:
            res=pg.evaluate(RUN,[p for _,p in flat])
        print(name); [print('   ',r) for r in res]; print('   ',errs) if errs else None
        cx.close()
    b.close()
