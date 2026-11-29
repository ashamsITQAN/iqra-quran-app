import json,re
from playwright.sync_api import sync_playwright
drive={'file':None,'n':0}
def g(route):
    r=route.request; u=r.url; h={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*','Content-Type':'application/json'}
    if r.method=='OPTIONS': return route.fulfill(status=204,headers=h)
    if r.headers.get('authorization')!='Bearer T': return route.fulfill(status=401,headers=h,body='{}')
    if '/drive/v3/files?' in u and r.method=='GET': return route.fulfill(status=200,headers=h,body=json.dumps({'files':[{'id':'F1'}] if drive['file'] else []}))
    if 'alt=media' in u: return route.fulfill(status=200 if drive['file'] else 404,headers=h,body=drive['file'] or '{}')
    if r.method=='POST' and 'uploadType=multipart' in u:
        drive['file']=r.post_data.split('\r\n\r\n')[2].split('\r\n--')[0]; drive['n']+=1; return route.fulfill(status=200,headers=h,body='{"id":"F1"}')
    if r.method=='PATCH': drive['file']=r.post_data; drive['n']+=1; return route.fulfill(status=200,headers=h,body='{"id":"F1"}')
    route.fulfill(status=404,headers=h,body='{}')
INIT="window.google={accounts:{oauth2:{initTokenClient:(c)=>({requestAccessToken:()=>setTimeout(()=>c.callback({access_token:'T',expires_in:3600}),30)}),revoke:()=>{}}}};"
def device(b,vw=(1200,820)):
    cx=b.new_context(viewport={'width':vw[0],'height':vw[1]},accept_downloads=True); cx.add_init_script(INIT); pg=cx.new_page(); pg.errs=[]
    pg.on('pageerror',lambda e:pg.errs.append(str(e))); pg.route('**/www.googleapis.com/**',g); pg.route('**/api.cms.itqan.dev/**',lambda r:r.fulfill(status=404,body='{}'))
    pg.goto('http://localhost:8767/#p3'); pg.evaluate("localStorage.clear();localStorage.setItem('iqra-touch','ayah');localStorage.setItem('iqra-gcid','test')"); pg.reload(); pg.wait_for_selector('g.word'); pg.wait_for_timeout(800); return pg
def mine(pg): pg.click('#set-open'); pg.click('#set-tabs button[data-v="mine"]'); pg.wait_for_timeout(300)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    A=device(b)
    A.locator('g.ayah-mark[data-ayah-key="2:7"]').first.click(force=True); A.wait_for_timeout(500); A.click('.bmk[data-k="read"]')
    A.locator('#tabs button',has_text='تعليقاتي').click(); A.fill('.mynote textarea','تدبر: الختم على القلوب عقوبة على الإعراض عن الحق بعد وضوحه، فليحذر العبد من رد الحق أول مرة.'); A.wait_for_timeout(700)
    print('note actions',A.locator('.mynote .acts button:visible').all_inner_texts(), A.inner_text('.mynote .note'))
    A.locator('.mynote .acts button',has_text='مشاركة').click()
    with A.expect_download() as d: A.click('#shr-png')
    d.value.save_as('/home/claude/tools/card.png'); print('card',d.value.suggested_filename)
    A.click('#shr-close'); A.keyboard.press('Escape'); mine(A)
    print('A status:',A.inner_text('#dr-status'),'|',A.inner_text('#mine-count')); print('A list:',[t.replace('\n',' | ') for t in A.locator('#mine-list li').all_inner_texts()])
    A.screenshot(path='/home/claude/tools/mine.png')
    A.click('#dr-link'); A.wait_for_timeout(1200); print('A linked:',A.inner_text('#dr-status'),'uploads',drive['n'],'remote notes',list(json.loads(drive['file'])['notes']))
    B=device(b,(390,760)); mine(B); print('B before:',B.inner_text('#mine-count')); B.click('#dr-link'); B.wait_for_timeout(1500)
    print('B after:',B.inner_text('#dr-status'),'|',B.inner_text('#mine-count'),'badges',B.evaluate("document.querySelectorAll('.art .bm').length"))
    B.screenshot(path='/home/claude/tools/mine-390.png')
    B.locator('#mine-list li',has_text='الآية ٧').last.locator('button',has_text='فتح').click(); B.wait_for_timeout(1200)
    print('B opened:',B.input_value('.mynote textarea')[:25]); B.locator('.mynote .acts button',has_text='حذف').click(); B.wait_for_timeout(300)
    B.locator('#tabs button').first.click(); B.wait_for_timeout(300); B.click('.bmk[data-k="hifz"]'); B.wait_for_timeout(4000)
    rem=json.loads(drive['file']); print('remote after B:',{k:('del' if v.get('del') else 'live') for k,v in rem['notes'].items()},{k:('del' if v.get('del') else v['key']) for k,v in rem['marks'].items()})
    A.click('#dr-sync'); A.wait_for_timeout(1500); print('A after sync:',A.inner_text('#dr-status'),'|',A.inner_text('#mine-count'),[t.split('\n')[1] for t in A.locator('#mine-list li').all_inner_texts()])
    with A.expect_download() as d: A.click('#mine-text')
    print(open(d.value.path(),encoding='utf8').read())
    A.click('#dr-unlink'); A.wait_for_timeout(200); print(A.inner_text('#dr-status'), A.eval_on_selector('#dr-link','e=>!e.hidden'))
    print('errors',A.errs,B.errs); b.close()
