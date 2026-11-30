// Real-model follower measurement: EveryAyah recordings (unchanged files) fed through the app (window.__iqraFeed) with a
// Quran Lab development web key in ~/.config/quranlab/dev-web-key. Env: S (work dir), AUD (audio dir: <Reciter>/SSSAAA.mp3),
// RECITERS, CASES (JSON), SPEED, TAG. Reports per case: words recited and shown, words shown but not recited, alerts.
// Recitation-follower harness: real model, EveryAyah audio fed through the app's own path (test hook), one report per case.
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
const AUD=process.env.AUD, KEY=fs.readFileSync(process.env.HOME+'/.config/quranlab/dev-web-key','utf8').trim(), SPEED=+(process.env.SPEED||2);
const RECITERS=(process.env.RECITERS||'Husary_128kbps,Minshawy_Murattal_128kbps,Alafasy_128kbps').split(',');
// [name, page open, parts]; a part is an ayah number of al-Baqarah, or {pause: seconds}, or {half: ayah, pause} (pause inside the ayah)
const CASES=JSON.parse(process.env.CASES||'null')||[
 ['normal 2:1-5',2,[1,2,3,4,5]],
 ['skip 2:4',2,[1,2,3,5]],
 ['skip 2:10',3,[8,9,11]],
 ['repeat 2:3',2,[2,3,3,4]],
 ['start mid page 2:3',2,[3,4,5]],
 ['pause inside 2:3',2,[2,{half:3,pause:3},4]],
 ['far: kursi from page 362',362,[255]],
];
(async()=>{const ctx=await chromium.launchPersistentContext(path.join(process.env.S,'prof'),{viewport:{width:900,height:900},args:['--use-fake-ui-for-media-stream']});
await ctx.route('http://localhost:8767/__audio/**',r=>{const f=path.join(AUD,decodeURIComponent(r.request().url().split('/__audio/')[1]));r.fulfill({path:f,contentType:'audio/mpeg'})});
const out=[];
for(const rec of RECITERS) for(const [name,page,parts] of CASES){
 const p=await ctx.newPage();const say=[];
 await p.addInitScript(k=>{localStorage.setItem('iqra-qlkey',k);localStorage.setItem('iqra-apptour','1');localStorage.setItem('iqra-tstour','1');localStorage.setItem('iqra-tsfb','1')},KEY);
 await p.goto('http://localhost:8767/#p'+page);await p.waitForSelector('g.word .hit');
 const secs=await p.evaluate(async([rec,parts,speed])=>{const ac=new OfflineAudioContext(1,1,44100);const sa=x=>typeof x==='string'?x.split(':').map(Number):[2,x];const get=async x=>{const [su,a]=sa(x);const b=await (await fetch(`/__audio/${rec}/${String(su).padStart(3,'0')}${String(a).padStart(3,'0')}.mp3`)).arrayBuffer();return (await ac.decodeAudioData(b)).getChannelData(0)};
  const seg=[];for(const x of parts){if(x&&x.file){const b=await (await fetch('/__audio/'+x.file)).arrayBuffer();seg.push((await ac.decodeAudioData(b)).getChannelData(0));continue}if(typeof x!=='object')seg.push(await get(x));else if(x.cut){const d=await get(x.cut);seg.push(d.subarray(0,Math.floor(d.length*x.frac)))}else if(x.drop){const d=await get(x.drop);seg.push(d.subarray(0,Math.floor(d.length*x.f1)),d.subarray(Math.floor(d.length*x.f2)))}else if(x.half){const d=await get(x.half),h=d.length>>1;seg.push(d.subarray(0,h),new Float32Array(44100*x.pause),d.subarray(h))}else seg.push(new Float32Array(44100*x.pause))}
  const n=seg.reduce((t,s)=>t+s.length,0),all=new Float32Array(n);let o=0;for(const s of seg){all.set(s,o);o+=s.length}
  window.__iqraFeed={samples:all,rate:44100,speed};return n/44100},[rec,parts,SPEED]);
 await p.click('#ts-go');
 for(let i=0;i<300;i++){const ok=await p.evaluate(()=>{const b=document.querySelector('#ts-begin');return !b.hidden&&!b.disabled});if(ok)break;await p.waitForTimeout(500)}
 await p.click('#ts-begin');let last='';
 for(let i=0;i<(secs/SPEED+30)*4;i++){const s=await p.evaluate(()=>({t:document.querySelector('#ts-status').textContent,done:window.__iqraFeed.done}));if(s.t!==last){say.push(s.t);last=s.t}if(s.done&&!globalThis.tail)globalThis.tail=Date.now();if(globalThis.tail&&Date.now()-globalThis.tail>15000)break;await p.waitForTimeout(250)}
 globalThis.tail=0;
 const r=await p.evaluate((parts)=>{const {FOL}=window.__iqra;const rows=FOL.rows,ix=new Map(rows.map((x,i)=>[x[0]+':'+x[1],i]));
  const truth=new Set(),cutAyat=new Set();parts.forEach(x=>{if(x&&x.file){(x.ayat||[]).forEach(k=>{const g=ix.get(k);for(let w=1;w<=rows[g][3].length;w++)truth.add(k+':'+w)});return}let k=typeof x==='object'?(x.half||x.cut||x.drop):x;if(!k)return;if(typeof x==='object'&&(x.cut||x.drop))cutAyat.add(typeof k==='string'?k:'2:'+k);k=typeof k==='string'?k:'2:'+k;const g=ix.get(k);for(let w=1;w<=rows[g][3].length;w++)truth.add(k+':'+w)});
  const shown=new Set();FOL.done.forEach((v,k)=>{for(let w=v[0];w<=v[1];w++)if(!(FOL.skipW&&FOL.skipW.has(k+':'+w)))shown.add(k+':'+w)});
  const inCut=k=>cutAyat.has(k.split(':').slice(0,2).join(':'));const hit=[...truth].filter(k=>shown.has(k)&&!inCut(k)).length,fals=[...shown].filter(k=>!truth.has(k));const cutShown=[...shown].filter(inCut).length,cutTotal=[...truth].filter(inCut).length;
  const flags=[];(FOL.fb||new Map()).forEach((l,k)=>l.forEach(f=>flags.push(k+' '+f.cls)));return {heard:window.__iqraHeard,truth:truth.size-cutTotal,cutShown,cutTotal,judged:FOL.judged||0,flags,shown:shown.size,hit,falseShown:fals.length,falseAyat:[...new Set(fals.map(k=>k.split(':').slice(0,2).join(':')))],now:FOL.now,alerts:FOL.notes||0,hash:location.hash}},parts);
 await p.click('#ts-end').catch(()=>{});await p.close();
 const row={reciter:rec.split('_')[0],case:name,audio:Math.round(secs),...r,said:say.filter(t=>/تنبيه|لم أتعرّف|يوافق|لم أسمع|لم تُراجَع/.test(t)).map(t=>t.slice(0,90))};out.push(row);console.log(JSON.stringify(row));}
fs.writeFileSync(path.join(process.env.S,'follow-'+(process.env.TAG||'run')+'.json'),JSON.stringify(out,null,1));await ctx.close()})();
