import json,re
from playwright.sync_api import sync_playwright
MOCK="window.QuranLab={TajweedClient:{create:async()=>{customElements.get('quranlab-sharing-settings')||customElements.define('quranlab-sharing-settings',class extends HTMLElement{connectedCallback(){this.textContent='[SDK sharing settings]'}});return {sharing:{isAvailable:true,isOn:false}}}}};"
files={}  # id -> {name,body}
log=[]
def drive(route):
    r=route.request; u=r.url; m=r.method; log.append(m+' '+u.split('googleapis.com')[1][:70])
    if m=='GET' and 'alt=media' in u:
        fid=re.search(r'files/([^?]+)',u).group(1); f=files[fid]
        return route.fulfill(status=200,body=f['body'],content_type='application/json' if f['name'].endswith('json') else 'audio/mp4',headers={'access-control-allow-origin':'*'})
    if m=='GET':
        q=r.url
        if 'iqra-rec-' in q: fs=[{'id':i,'name':f['name'],'size':str(len(f['body']))} for i,f in files.items() if f['name'].startswith('iqra-rec-')]
        else: fs=[{'id':i} for i,f in files.items() if f['name']=='iqra-quran-data.json']
        return route.fulfill(status=200,body=json.dumps({'files':fs}),content_type='application/json',headers={'access-control-allow-origin':'*'})
    if m=='POST' and 'multipart' in u:
        b=r.post_data_buffer; meta=json.loads(re.search(rb'\r\n\r\n(\{.*?\})\r\n--',b,re.S).group(1)); fid='f%d'%(len(files)+1); body=b.split(b'\r\n\r\n',2)[2].rsplit(b'\r\n--',1)[0]; files[fid]={'name':meta['name'],'body':body}
        return route.fulfill(status=200,body=json.dumps({'id':fid}),content_type='application/json',headers={'access-control-allow-origin':'*'})
    if m=='POST' and 'resumable' in u:
        meta=json.loads(r.post_data); fid='f%d'%(len(files)+1); files[fid]={'name':meta['name'],'body':b''}
        return route.fulfill(status=200,body='',headers={'access-control-allow-origin':'*','access-control-expose-headers':'Location','Location':'https://www.googleapis.com/upload/put/'+fid})
    if m=='PUT':
        fid=u.rsplit('/',1)[1]; files[fid]['body']=r.post_data_buffer; return route.fulfill(status=200,body='{}',headers={'access-control-allow-origin':'*'})
    if m=='PATCH':
        fid=re.search(r'files/([^?]+)',u).group(1); files[fid]['body']=r.post_data_buffer; return route.fulfill(status=200,body='{}',content_type='application/json',headers={'access-control-allow-origin':'*'})
    if m=='DELETE':
        fid=re.search(r'files/([^?]+)',u).group(1); files.pop(fid,None); return route.fulfill(status=204,body='',headers={'access-control-allow-origin':'*'})
    if m=='OPTIONS': return route.fulfill(status=204,headers={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*','access-control-expose-headers':'Location'})
    route.fulfill(status=404,body='{}')
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def dev(name):
        cx=b.new_context(viewport={'width':390,'height':760}); pg=cx.new_page(); pg.on('pageerror',lambda e:print('ERR',name,e.stack[:300]))
        pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}')); pg.route('**/web.quranlab.ai/**',lambda r:r.fulfill(status=200,content_type='text/javascript',body=MOCK)); pg.route('**/*googleapis.com/**',drive); pg.route('**/accounts.google.com/**',lambda r:r.fulfill(status=200,content_type='text/javascript',body=''))
        pg.goto('http://localhost:8767/#p2'); pg.evaluate("localStorage.clear();localStorage.setItem('iqra-qlkey','qlk_test');localStorage.setItem('iqra-recbk','1')"); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(300); return pg
    A=dev('A')
    A.evaluate("""async()=>{const q=window.__iqra;const a=q.act();a.s['1000']={t:1000,d:60,k:'h',r:[[7,9]],w:0,j:3,h:2,f:['2:3:2'],fl:[['2:3:2','vowel_sub','فتحة','كسرة','يُؤْمِنُونَ'],['2:3:4','word','','','الصَّلَاةَ']]};a.s['2000']={t:2000,d:600,k:'r',r:[[7,20]],w:0,j:0,f:[]};
      await q.recPut('1000',new Blob([new Uint8Array(50000)],{type:'audio/mp4;codecs=mp4a.40.2'}));await q.recPut('2000',new Blob([new Uint8Array(5000000)],{type:'audio/mp4'}));localStorage.setItem('iqra-activity',JSON.stringify(a));q.drive('tok');await q.sync();}""")
    A.wait_for_timeout(500)
    print('after A sync:',{i:(f['name'],len(f['body'])) for i,f in files.items()})
    A.click('#set-go') if A.query_selector('#set-go') else None
    B=dev('B'); B.evaluate("async()=>{const q=window.__iqra;q.drive('tok');await q.sync();}"); B.wait_for_timeout(500)
    print('B keys:',B.evaluate("window.__iqra.recKeys()"),'B sessions:',B.evaluate("Object.keys(window.__iqra.act().s)"))
    # delete on B -> removed remotely
    B.evaluate("async()=>{const q=window.__iqra;q.act().s['2000']={del:true,t:2000};await q.sync();}"); B.wait_for_timeout(300)
    print('after delete:',[f['name'] for f in files.values()])
    print([l for l in log if 'rec' in l or 'upload' in l][:12])
    # settings UI
    B.evaluate("document.querySelector('#theme-go')"); 
    btn=[x for x in ['#set-open','#settings-go','#set-go'] if B.query_selector(x)]
    print('settings button',btn)
    A.click('#set-open'); A.click('#set-tabs button[data-v=mine]'); A.wait_for_timeout(400); print('rec-status:',A.inner_text('#rec-status'),'| dr:',A.inner_text('#dr-status'))
    A.screenshot(path='/tmp/mine.png')
    A.click('#set-tabs button[data-v=recite]'); A.click('#ql-share-go'); A.wait_for_timeout(500); print('share box:',A.inner_text('#ql-share-box'),'| note:',A.inner_text('#ql-share-note')); A.screenshot(path='/tmp/recite.png')
    A.evaluate("document.querySelector('#settings .x, #settings [data-close]')?.click()"); A.keyboard.press('Escape'); A.wait_for_timeout(200)
    A.click('#ts-go'); A.wait_for_timeout(300); A.click('#ts-act'); A.wait_for_timeout(600)
    A.evaluate("document.querySelectorAll('#ac-tabs button').forEach(b=>console.log(b.dataset.v))")
    for v in A.evaluate("[...document.querySelectorAll('#ac-tabs button')].map(b=>b.dataset.v)"):
        A.click(f'#ac-tabs button[data-v={v}]'); A.wait_for_timeout(300)
        if A.query_selector('details.ac-fl'):
            A.click('details.ac-fl summary'); A.wait_for_timeout(200); print('tab',v,':',A.inner_text('details.ac-fl')); A.screenshot(path='/tmp/act.png'); break
    b.close()
