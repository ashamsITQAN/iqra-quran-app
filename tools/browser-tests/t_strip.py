from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':412,'height':915},device_scale_factor=2,is_mobile=True,has_touch=True,color_scheme='dark'); pg=cx.new_page()
    pg.goto('http://localhost:8767/#p5'); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(500)
    pg.click('#full-open'); pg.wait_for_timeout(900)
    print(pg.evaluate("""[2,6,10,14].map(x=>{const e=document.elementFromPoint(x,400);return [x,e.tagName,e.id,e.className&&e.className.baseVal!==undefined?e.className.baseVal:e.className,getComputedStyle(e).backgroundColor]})"""))
    print(pg.evaluate("""(()=>{const s=document.querySelector('#stage'),p=document.querySelector('.page'),r=p.getBoundingClientRect();return [s.clientWidth,s.offsetWidth,s.scrollWidth,s.scrollHeight,s.clientHeight,r.left,r.right,getComputedStyle(p).boxShadow,getComputedStyle(document.body).backgroundColor,getComputedStyle(s).backgroundColor,document.fullscreenElement&&document.fullscreenElement.tagName]})()"""))
    pg.screenshot(path='/home/claude/tools/strip.png')
    b.close()
