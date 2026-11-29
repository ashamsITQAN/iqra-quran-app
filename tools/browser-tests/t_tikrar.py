from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=b.new_page(viewport={'width':900,'height':900}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300])); pg.on('console',lambda m: errs.append('C '+m.text[:200]) if m.type=='error' else None)
    pg.goto('http://localhost:8768/tikrar/demo/index.html'); pg.wait_for_selector('#plan li'); print('plan',pg.locator('#plan li').count(),'|',pg.inner_text('#left'))
    pg.fill('#units','0 300\n300 700'); pg.select_option('#gap','0.5'); pg.fill('#talqin','1'); pg.fill('#wasl','1'); pg.wait_for_timeout(200)
    pg.click('#start'); seen=[]
    for _ in range(60):
        s=pg.inner_text('#status')
        if not seen or seen[-1]!=s: seen.append(s)
        if 'تمّت' in s: break
        pg.wait_for_timeout(100)
    print(seen); pg.screenshot(path='/home/claude/tools/tikrar-demo.png'); print(errs)
    b.close()
