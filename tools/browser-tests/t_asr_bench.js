// Dictation model comparison in the browser (transformers.js): 40 FLEURS ar_eg dev sentences, word and letter error rates.
// Env: S (work dir with asr.html = asr-bench.html, asr-items.json, fleurs/ audio), N, MODELS (JSON [[id,{load,run,tps}]]), TAG.
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');(async()=>{const S=process.env.S,D=path.join(S,'fleurs');
const items=JSON.parse(fs.readFileSync(path.join(S,'asr-items.json'),'utf8')).slice(0,+(process.env.N||40));
const b=await chromium.launch();const ctx=await b.newContext();
await ctx.route('http://localhost:8767/__asr.html',r=>r.fulfill({path:path.join(S,'asr.html'),contentType:'text/html'}));
await ctx.route('http://localhost:8767/__fleurs/**',r=>r.fulfill({path:path.join(D,decodeURIComponent(r.request().url().split('/__fleurs/')[1])),contentType:'audio/wav'}));
const p=await ctx.newPage();p.on('console',m=>{if(/rror/.test(m.text()))console.error('console:',m.text().slice(0,200))});await p.goto('http://localhost:8767/__asr.html');await p.waitForFunction(()=>window.ready,null,{timeout:120000});
const M=JSON.parse(process.env.MODELS);const all=[];
for(const [model,opts] of M){console.error('model',model);const r=await p.evaluate(([m,i,o])=>window.asr(m,i,o),[model,items,opts]);all.push(r);fs.writeFileSync(path.join(S,'asr-'+(process.env.TAG||'run')+'.json'),JSON.stringify(all,null,1));
 if(r.error){console.log(model,'ERROR',r.error);continue}
 const norm=s=>s.replace(/[ً-ْٰـ]/g,'').replace(/[إأآٱ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/[^ء-ي\s]/g,' ').replace(/\s+/g,' ').trim();
 const ed=(a,b)=>{const d=Array.from({length:a.length+1},(_,i)=>[i]);for(let j=1;j<=b.length;j++)d[0][j]=j;for(let i=1;i<=a.length;i++)for(let j=1;j<=b.length;j++)d[i][j]=Math.min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+(a[i-1]===b[j-1]?0:1));return d[a.length][b.length]};
 let we=0,wn=0,ce=0,cn=0,ms=0,sec=0;for(const o of r.out){const R=norm(o.ref),H=norm(o.hyp);we+=ed(R.split(' '),H.split(' '));wn+=R.split(' ').length;ce+=ed([...R.replace(/ /g,'')],[...H.replace(/ /g,'')]);cn+=R.replace(/ /g,'').length;ms+=o.ms;sec+=o.sec}
 console.log(model,'| WER',(100*we/wn).toFixed(1)+'%','| CER',(100*ce/cn).toFixed(1)+'%','| speed',(ms/1000/sec).toFixed(2),'s per audio s | load',(r.loadMs/1000).toFixed(0)+'s');
 console.log('   e.g. ref:',r.out[0].ref,'\n        hyp:',r.out[0].hyp)}
await b.close()})();
