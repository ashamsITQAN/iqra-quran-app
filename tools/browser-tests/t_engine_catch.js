// Engine catch bench (Quran Lab's 'mutated' cases on professional recitation): one EveryAyah file per take, the documented
// engine on the true units (false flags) and on units with one planted change (catches). Serves engine-catch.html at /__bench.html.
// Env: S (work dir with audio/ and engine-catch.html copied as bench.html), AYAT (JSON [[s,a],...]), RECITERS, TAG.
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');(async()=>{const S=process.env.S,key=fs.readFileSync(process.env.HOME+'/.config/quranlab/dev-web-key','utf8').trim();
const ctx=await chromium.launchPersistentContext(path.join(S,'prof'),{});await ctx.route('http://localhost:8767/__bench.html',r=>r.fulfill({path:path.join(S,'bench.html'),contentType:'text/html'}));
await ctx.route('http://localhost:8767/__audio/**',r=>r.fulfill({path:path.join(S,'audio',decodeURIComponent(r.request().url().split('/__audio/')[1])),contentType:'audio/mpeg'}));
const p=await ctx.newPage();p.on('console',m=>{if(/done|rror/.test(m.text()))console.error(m.text().slice(0,200))});await p.goto('http://localhost:8767/__bench.html');
const items=[];for(const rec of (process.env.RECITERS||'Husary_128kbps,Minshawy_Murattal_128kbps,Alafasy_128kbps').split(','))for(const [s,a] of JSON.parse(process.env.AYAT))items.push({file:`${rec}/${String(s).padStart(3,'0')}${String(a).padStart(3,'0')}.mp3`,s,a});
const out=await p.evaluate(([k,i])=>window.bench(k,i),[key,items]);fs.writeFileSync(path.join(S,'bench-'+(process.env.TAG||'run')+'.json'),JSON.stringify(out,null,1));
const T={};let sites=0,ff=0;out.forEach(o=>{sites+=o.sites;ff+=o.baseFlags.length;o.muts.forEach(m=>{const t=T[m.type]||(T[m.type]={n:0,c:0,o:0});t.n++;if(m.caught)t.c++;t.o+=m.other})});
console.log('takes',out.length,'sites',sites,'false flags',ff,(100*ff/sites).toFixed(2)+'%');for(const [k,t] of Object.entries(T))console.log(k,'caught',t.c,'/',t.n,'other new flags',t.o);await ctx.close()})();
