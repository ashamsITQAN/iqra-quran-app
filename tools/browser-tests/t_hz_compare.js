// Runs the same memorising session (al-Fatiha 1-3, fake audio and timings) on public/index-old.html and public/index.html
// and compares what the player shows, state by state. Make index-old.html with: git show <rev>:public/index.html > public/index-old.html
const {chromium}=require('playwright');
const FAKE=`(()=>{const P=HTMLMediaElement.prototype;const st=new WeakMap();const g=(el)=>{let s=st.get(el);if(!s){s={t:0,rate:1,paused:true,src:'',iv:null};st.set(el,s)}return s};
Object.defineProperty(P,'currentTime',{get(){return g(this).t},set(v){g(this).t=v}});
Object.defineProperty(P,'playbackRate',{get(){return g(this).rate},set(v){g(this).rate=v}});
Object.defineProperty(P,'duration',{get(){return 60}});Object.defineProperty(P,'ended',{get(){return g(this).t>=60}});Object.defineProperty(P,'paused',{get(){return g(this).paused}});
Object.defineProperty(P,'src',{get(){return g(this).src},set(v){g(this).src=v;setTimeout(()=>this.dispatchEvent(new Event('loadedmetadata')),5)}});
P.play=function(){const s=g(this);s.paused=false;clearInterval(s.iv);s.iv=setInterval(()=>{s.t+=0.1*s.rate},10);return Promise.resolve()};P.pause=function(){const s=g(this);s.paused=true;clearInterval(s.iv)};P.load=function(){};})();`;
(async()=>{const b=await chromium.launch();const out={};
for(const file of ['index-old.html','index.html']){const p=await b.newPage({viewport:{width:1200,height:850}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.addInitScript(FAKE);
await p.addInitScript(()=>{localStorage.setItem('iqra-apptour','1');localStorage.setItem('iqra-reciters2',JSON.stringify({t:Date.now(),list:[{id:'99',name:'قارئ تجريبي',timed:true}]}));});
await p.route('**/api.cms.itqan.dev/**',r=>{const u=r.request().url();if(/recitations\/99\//.test(u))return r.fulfill({contentType:'application/json',body:JSON.stringify({results:[{surah_number:1,audio_url:'http://localhost:8767/fake.mp3',duration_ms:60000,ayahs_timings:[1,2,3,4,5,6,7].map(a=>({ayah_key:'1:'+a,start_ms:(a-1)*1000,end_ms:a*1000}))}]})});return r.fulfill({status:404,body:'{}'})});
await p.goto('http://localhost:8767/'+file+'#p1');await p.waitForTimeout(1500);
await p.click('#hifz-open');await p.waitForTimeout(800);
await p.evaluate(()=>{const set=(id,v)=>{const e=document.querySelector(id);e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}));e.dispatchEvent(new Event('input',{bubbles:true}))};set('#hz-surah','1');set('#hz-from','1');set('#hz-to','3');set('#hz-reciter','99');set('#hz-r1','2');set('#hz-r2','1');set('#hz-r3','1');set('#hz-gap','0.5');set('#hz-unit','1')});
await p.waitForTimeout(800);const est=await p.textContent('#hz-est');
await p.click('#hz-start');await p.waitForSelector('#player:not([hidden])',{timeout:8000}).catch(()=>{});const toast0=await p.textContent('#toast');const seen=[toast0];let last='';
for(let i=0;i<1500;i++){const s=await p.evaluate(()=>{const v=id=>(document.querySelector(id)||{}).textContent||'';return document.querySelector('#player').hidden?'END':v('#pl-step')+' | '+v('#pl-rep')+' | '+v('#pl-phase')});if(s!==last){seen.push(s);last=s}if(s==='END')break;await p.waitForTimeout(25)}
out[file]={est,seen,errs};await p.close()}
console.log('estimate old:',out['index-old.html'].est,'\nestimate new:',out['index.html'].est);
console.log('same transcript:',JSON.stringify(out['index-old.html'].seen)===JSON.stringify(out['index.html'].seen), out['index.html'].seen.length,'states');
console.log(out['index.html'].seen.join('\n'));console.log('errors',out['index-old.html'].errs,out['index.html'].errs);await b.close()})();
