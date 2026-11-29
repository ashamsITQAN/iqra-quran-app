import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for w,h,m in [(1200,820,'2'),(390,760,'1'),(820,1100,'auto')]:
        pg=b.new_page(viewport={'width':w,'height':h}); pg.goto('http://localhost:8767/#p17'); pg.evaluate(f"localStorage.setItem('iqra-mode','{m}')"); pg.reload(); pg.wait_for_selector('g.word'); pg.wait_for_timeout(1200)
        print(w,h,pg.evaluate("(()=>{const s=document.querySelector('.art svg').getBoundingClientRect();return [Math.round(s.width),Math.round(s.height),document.documentElement.scrollWidth<=innerWidth, document.querySelector('#stage,main')?.scrollHeight<=document.querySelector('#stage,main')?.clientHeight+1]})()"))
        if len(sys.argv)>1: pg.screenshot(path=f'/home/claude/tools/size-{w}.png')
        pg.close()
    b.close()
