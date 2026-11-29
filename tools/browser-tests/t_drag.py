from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':390,'height':760},is_mobile=True,has_touch=True); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(e.stack[:300]))
    pg.goto('http://localhost:8767/#p4'); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(500)
    cdp=cx.new_cdp_session(pg)
    def touch(t,x,y): cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':x,'y':y}]})
    def drag(x0,x1,steps=8,hold=0,y=400):
        touch('touchStart',x0,y); pg.wait_for_timeout(hold or 30)
        for i in range(1,steps+1): touch('touchMove',x0+(x1-x0)*i/steps,y); pg.wait_for_timeout(25)
        mid=pg.evaluate("[document.querySelector('#spread').style.transform,document.querySelectorAll('.prs').length]")
        touch('touchEnd',0,0); return mid
    st=lambda: pg.evaluate("[location.hash,document.querySelector('#spread').style.transform,document.querySelector('#sheet').classList.contains('open')]")
    print('drag right 200 (next):',drag(80,280),end=' '); pg.wait_for_timeout(900); print(st())
    print('drag left 200 (prev):',drag(300,100),end=' '); pg.wait_for_timeout(900); print(st())
    print('small drag 50 slow:',drag(150,200,steps=20),end=' '); pg.wait_for_timeout(600); print(st())
    pg.evaluate("location.hash='#p1'"); pg.wait_for_timeout(800)
    print('at first page drag left:',drag(300,100),end=' '); pg.wait_for_timeout(700); print(st())
    # long press still opens
    touch('touchStart',200,300); pg.wait_for_timeout(700); touch('touchEnd',0,0); pg.wait_for_timeout(500); print('long press',st(),errs)
    b.close()
