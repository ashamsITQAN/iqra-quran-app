from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1920,'height':950}); pg.goto('http://localhost:8767/#p17'); pg.evaluate("localStorage.setItem('iqra-mode','2')"); pg.reload(); pg.wait_for_selector('g.word'); pg.wait_for_timeout(1000)
    for z,(w,h) in [('100%',(1920,950)),('150%',(1280,633)),('175%',(1097,543)),('200%',(960,475)),('125%',(1536,760)),('250%',(768,380)),('300%',(640,317)),('back 100%',(1920,950)),('narrow',(650,900)),('tablet',(820,1100))]:
        pg.set_viewport_size({'width':w,'height':h}); pg.wait_for_timeout(900)
        print(z,w,h,'pages:',pg.evaluate("document.querySelectorAll('.page:not(.blank)').length"),'text width',pg.evaluate("document.querySelector('.art svg').getBoundingClientRect().width|0"),'cut off:',pg.evaluate("(()=>{const p=document.querySelector('.page').getBoundingClientRect(),s=document.querySelector('#stage');return p.height>s.clientHeight})()"))
    b.close()
