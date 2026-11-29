from playwright.sync_api import sync_playwright
import json
fx=json.load(open('/home/claude/iqra-quran-app/tests/fixtures/engine-vectors/747b7b4cff040efbd46b2ef709f9344c35771b109a4ca1bee1e52b65a5bd991c.json'))
case=[c for c in fx['cases'] if c['id']=='c16_l64/Husary_112001_vsub2'][0]
names=["","|"]+list("ءبتثجحخدذرزسشصضطظعغفقكلمنهوي")+["ن̃","a","i","u","aa","ii","uu","?"]
MOCK="window.__fx="+json.dumps({'cal':fx['calibration'],'heads':case['heads'],'units':case['input']['units'],'words':case['input']['words'],'names':names})+r""";
(()=>{let rowsP=fetch('data/search.json').then(r=>r.json());const strip=w=>[...w.normalize('NFD')].filter(c=>c>='ء'&&c<='ي');
const fake=(words)=>{const units=[],wd=[];words.forEach((w,i)=>{if(i){units.push(1);wd.push(i-1)}strip(w).forEach(c=>{units.push(2+(c.charCodeAt(0)%28));wd.push(i)})});return{units,words:wd,wordCount:words.length}};
const b64=(s)=>{const bin=atob(s),u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);return new Float32Array(u.buffer)};
const F=window.__fx;const real=()=>({units:F.units,words:F.words,wordCount:Math.max(...F.words)+1});
window.__pushed=0;window.__takes=0;
window.QuranLab={TajweedClient:{create:async(o)=>({prefetch:async(p)=>({complete:true}),diagnose:async()=>({context:'c16_l64',key:{accepted:true}}),
 model:async()=>{const rows=await rowsP;const by=new Map(rows.map(r=>[r[0]+':'+r[1],r]));const U=(s,a)=>s===112&&a===1?real():fake(by.get(s+':'+a)[3]);
  return{defaultContext:'c16_l64',tokens:{blank:0,wordBar:1,count:38,name:(i)=>F.names[i]},sampleClips:[{name:'c'}],calibration:{text:F.cal,sha256:'x'},
  reference:{isDownloaded:true,fetch:async()=>{},units:async(s,a)=>U(s,a)},
  session:(opt)=>{window.__takes++;let done=false;const script=(window.__script||[[112,1],[112,2]])[window.__takes-1];const all=script?U(script[0],script[1]).units:[];
   return{push:(b)=>{window.__pushed+=b.length},reportRecited:(...a)=>{(window.__rep=window.__rep||[]).push(a)},
    chunks:(async function*(){let n=0;while(!done){await new Promise(r=>setTimeout(r,90));n=Math.min(all.length,n+5);const toks=all.slice(0,n).map(id=>({id}));yield{decoded:{text:'x',tokens:toks,words:[],settled:n>=all.length?toks.length:Math.max(0,toks.length-2),isFinal:false}}}})(),
    finish:async()=>{done=true;const hs={};Object.entries(F.heads).forEach(([k,h])=>{hs[k]={frames:h.frames,classes:h.classes,values:b64(h.float32le_base64)}});return{get:(n)=>script&&script[0]===112&&script[1]===1?hs[n]:null}},cancel:async()=>{done=true}}}}}})}};})();
"""
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
    cx=b.new_context(viewport={'width':390,'height':760}); cx.grant_permissions(['microphone']); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:print('  console:',m.text[:200]) if m.type in('warning','error') and 'quranlab' in m.text.lower()+'engine' else None)
    pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
    pg.route('**/web.quranlab.ai/**',lambda r:r.fulfill(status=200,content_type='text/javascript',body=MOCK))
    pg.goto('http://localhost:8767/#p604'); pg.evaluate("localStorage.clear();localStorage.setItem('iqra-qlkey','qlk_test');localStorage.setItem('iqra-tsrec','1')"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(500)
    pg.click('#ts-go'); pg.wait_for_timeout(1500); pg.click('#ts-begin')
    for i in range(14):
        pg.wait_for_timeout(700)
        print(i, pg.inner_text('#ts-status')[:60],'| takes',pg.evaluate("window.__takes"),'pushed',pg.evaluate("window.__pushed"),'| fb',pg.inner_text('#ts-fb') if pg.is_visible('#ts-fb') else '-','| rd',pg.locator('.art g.word.rd').count())
        if pg.is_visible('#ts-fb') and i>8: break
    print('rep',pg.evaluate("JSON.stringify(window.__rep||null)"),'fb words',pg.evaluate("[...document.querySelectorAll('.art g.word.fb')].map(e=>e.dataset.wordKey)"))
    if pg.is_visible('#ts-fb'):
        pg.click('#ts-fb'); pg.wait_for_timeout(300); print(pg.inner_text('#fb-list')); pg.screenshot(path='/home/claude/tools/fb.png'); pg.click('#fb-close')
    pg.click('#ts-end'); pg.wait_for_timeout(1500)
    act=json.loads(pg.evaluate("localStorage.getItem('iqra-activity')")); print('sessions',[(v['k'],v['r'],v.get('j'),v.get('f')) for v in act['s'].values()])
    print('recordings',pg.evaluate("new Promise(r=>{const q=indexedDB.open('iqra-recordings',1);q.onsuccess=()=>{const g=q.result.transaction('rec').objectStore('rec').getAll();g.onsuccess=()=>r(g.result.map(b=>[b.type,b.size]))}})"))
    pg.click('#idx-open') if pg.locator('#idx-open').count() else pg.evaluate("document.querySelector('#ts-go')")
    print('errors',errs); b.close()
