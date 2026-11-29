import json,sys
from playwright.sync_api import sync_playwright
posts=[]
def api(route):
    r=route.request; u=r.url; h={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*','Content-Type':'application/json'}
    if r.method=='OPTIONS': return route.fulfill(status=204,headers=h)
    if u.endswith('/auth/code/request'): return route.fulfill(status=401,headers=h,body=json.dumps({'status':401,'data':{'flows':[]},'meta':{'is_authenticated':False,'session_token':'PEND'}}))
    if u.endswith('/auth/code/confirm'):
        ok=r.post_data_json.get('code')=='ABC123' and r.headers.get('x-session-token')=='PEND'
        return route.fulfill(status=200 if ok else 400,headers=h,body=json.dumps({'status':200,'data':{},'meta':{'is_authenticated':True,'session_token':'TOK'}} if ok else {'status':400,'errors':[{'message':'رمز خاطئ'}]}))
    if '/portal/issue-reports/' in u:
        posts.append((r.headers.get('x-session-token'),r.post_data_json)); return route.fulfill(status=201 if r.headers.get('x-session-token')=='TOK' else 401,headers=h,body='{}')
    if '/recitations/' in u: return route.fulfill(status=200,headers=h,body=json.dumps({'results':[{'id':11,'name':'مصحف القارئ بدر التركي','reciter':{'name':'بدر التركي'},'riwayah':{'name':'حفص عن عاصم'},'surahs_count':114},{'id':31,'name':'المصحف المرتل برواية حفص عن عاصم بالتوسط','reciter':{'name':'صابر عبدالحكم'},'riwayah':{'name':'حفص عن عاصم'},'surahs_count':114},{'id':32,'name':'المصحف المرتل برواية حفص عن عاصم بقصر المنفصل','reciter':{'name':'صابر عبدالحكم'},'riwayah':{'name':'حفص عن عاصم'},'surahs_count':114}],'count':3}))
    route.fulfill(status=404,headers=h,body='{}')
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for vw in [(1200,800),(390,760)]:
        pg=b.new_page(viewport={'width':vw[0],'height':vw[1]}); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/api.cms.itqan.dev/**',api)
        pg.goto('http://localhost:8767/#p3'); pg.wait_for_selector('g.word .hit, g.word')
        pg.evaluate("localStorage.setItem('iqra-touch','word')"); pg.reload(); pg.wait_for_selector('g.word'); pg.wait_for_timeout(800)
        pg.locator('g.word[data-word-key="2:7:3"]').first.click(force=True); pg.wait_for_timeout(600)
        print('report btn hidden:',pg.eval_on_selector('#sh-report','e=>e.hidden'), pg.inner_text('#tabs'))
        pg.click('#sh-report'); pg.wait_for_timeout(300)
        print(pg.inner_text('#rp-proj'),'|',pg.inner_text('#rp-where'),'| wordbox hidden',pg.eval_on_selector('#rp-word-box','e=>e.hidden'),'| sel',pg.eval_on_selector('#rp-word','e=>e.selectedOptions[0].textContent'),'| login hidden',pg.eval_on_selector('#rp-login','e=>e.hidden'))
        pg.click('#rp-submit'); print(pg.inner_text('#rp-msg'))
        pg.fill('#rp-text','في المعنى خطأ مطبعي'); pg.click('#rp-submit'); print(pg.inner_text('#rp-msg'))
        pg.fill('#rp-email','a@b.com'); pg.click('#rp-send-code'); pg.wait_for_timeout(300); print(pg.inner_text('#rp-msg'))
        pg.fill('#rp-code','bad'); pg.click('#rp-confirm'); pg.wait_for_timeout(300); print(pg.inner_text('#rp-msg'))
        pg.fill('#rp-code','ABC123'); pg.click('#rp-confirm'); pg.wait_for_timeout(300); print(pg.inner_text('#rp-msg'), pg.eval_on_selector('#rp-login','e=>e.hidden'))
        pg.screenshot(path=f'/home/claude/tools/report-{vw[0]}.png')
        pg.click('#rp-submit'); pg.wait_for_timeout(400); print('toast:',pg.inner_text('#toast'),'| open',pg.eval_on_selector('#report','e=>e.classList.contains("open")'),'| sheet open',pg.eval_on_selector('#sheet','e=>e.classList.contains("open")'))
        print(json.dumps(posts[-1],ensure_ascii=False))
        # page level + surah level + recitation
        for sel,lv in [('.page .foot button, .page [data-pagebtn]', 'page')]: pass
        pg.keyboard.press('Escape'); 
        pg.evaluate("localStorage.setItem('iqra-touch','ayah')"); pg.reload(); pg.wait_for_selector('g.word'); pg.wait_for_timeout(800)
        pg.locator('g.word[data-word-key="2:7:3"]').first.click(force=True); pg.wait_for_timeout(500)
        tabs=pg.locator('#tabs button'); names=tabs.all_inner_texts(); print(names)
        for i,n in enumerate(names):
            tabs.nth(i).click(); pg.wait_for_timeout(500)
            if pg.eval_on_selector('#sh-report','e=>e.hidden'): print(n,'-> no report'); continue
            pg.click('#sh-report'); pg.wait_for_timeout(400); print(n,'->',pg.inner_text('#rp-proj'),'|',pg.inner_text('#rp-where'),'| wordbox',not pg.eval_on_selector('#rp-word-box','e=>e.hidden')); pg.click('#rp-close')
        pg.locator('#tabs button',has_text='التلاوة').click(); pg.wait_for_timeout(600)
        print(pg.eval_on_selector('#card-reciter','e=>[...e.options].map(o=>o.textContent)')); pg.locator('#sheet').screenshot(path=f'/home/claude/tools/rec-{vw[0]}.png')
        print('errors',errs); pg.close()
    b.close()
